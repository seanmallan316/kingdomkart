"""Headless Blender character tools: clean quad remesh, robust skin-weight transfer, PBR bake.

Run with a Python that has the `bpy` module (pip install bpy; bpy 5.x = Python 3.13):
  python3 char_tools.py remesh   IN.glb OUT.glb --obj Armor --faces 6000
  python3 char_tools.py transfer IN.glb OUT.glb --source Body --targets Armor,Cords [--dist 0.05 --angle 30]
  python3 char_tools.py bake     IN.glb OUT_DIR  --obj Armor [--size 1024]
  python3 char_tools.py info     IN.glb

Weight transfer follows "Robust Skin Weights Transfer via Weight Inpainting"
(Abdrashitov et al., SIGGRAPH Asia 2023; reference code github.com/rin-23/RobustSkinWeightsTransferCode,
MIT License, Copyright (c) 2024 Rinat Abdrashitov). Rewritten for bpy + scipy + robust_laplacian.
Needs: pip install scipy robust-laplacian
"""
import argparse
import os
import sys

import bpy
import numpy as np


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
    else:
        sys.exit(f"unknown input type {ext}")


def save(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.save_as_mainfile(filepath=path)
    elif ext == ".fbx":
        bpy.ops.export_scene.fbx(filepath=path)
    else:
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB")
    print("saved", path)


def obj(name):
    o = bpy.data.objects.get(name)
    if o is None or o.type != "MESH":
        sys.exit(f"no mesh object named {name!r}; meshes: {[m.name for m in bpy.data.objects if m.type == 'MESH']}")
    return o


def select_only(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def world_tris(o):
    """World-space vertices, triangles and vertex normals of an evaluated mesh (no modifiers applied)."""
    me = o.data
    me.calc_loop_triangles()
    mw = o.matrix_world
    V = np.array([mw @ v.co for v in me.vertices], dtype=np.float64)
    F = np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.int64)
    rot = mw.to_3x3().inverted().transposed()
    N = np.array([(rot @ v.normal).normalized() for v in me.vertices], dtype=np.float64)
    return V, F, N


# ---------------------------------------------------------------- info
def cmd_info(a):
    load(a.input)
    for o in bpy.data.objects:
        extra = ""
        if o.type == "MESH":
            q = sum(1 for p in o.data.polygons if len(p.vertices) == 4)
            extra = f"verts={len(o.data.vertices)} faces={len(o.data.polygons)} quads={q} groups={len(o.vertex_groups)} mats={len(o.data.materials)}"
        elif o.type == "ARMATURE":
            extra = f"bones={len(o.data.bones)}"
        print(f"{o.type:9} {o.name:30} {extra}")


# ---------------------------------------------------------------- remesh
def cmd_remesh(a):
    load(a.input)
    o = obj(a.obj)
    select_only(o)
    before = len(o.data.polygons)
    groups = [g.name for g in o.vertex_groups]
    src = None
    if groups:  # keep a copy so weights can be put back after remeshing
        src = o.copy(); src.data = o.data.copy(); src.name = o.name + "_weights_src"
        bpy.context.collection.objects.link(src)
        src.hide_set(True)
    # QuadriFlow needs a closed, manifold mesh: merge doubles first, fall back to a voxel pass.
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode="OBJECT")
    res = bpy.ops.object.quadriflow_remesh(target_faces=a.faces, use_preserve_sharp=True,
                                           use_preserve_boundary=True, use_mesh_symmetry=a.symmetry, seed=0)
    if "FINISHED" not in res or len(o.data.polygons) == before:
        print("QuadriFlow refused the raw mesh (not manifold); voxel pass then QuadriFlow")
        o.data.remesh_voxel_size = a.voxel or max(o.dimensions) / 200
        bpy.ops.object.voxel_remesh()
        bpy.ops.object.quadriflow_remesh(target_faces=a.faces, use_mesh_symmetry=a.symmetry, seed=0)
    q = sum(1 for p in o.data.polygons if len(p.vertices) == 4)
    print(f"remesh {o.name}: {before} -> {len(o.data.polygons)} faces, {q} quads")
    if src is not None:  # remeshing drops weights: put them back
        transfer_weights(src, o, a.dist, a.angle)
        bpy.data.objects.remove(src)
    save(a.output)


# ---------------------------------------------------------------- weight transfer
def transfer_weights(source, target, dist=None, angle=30.0):
    import robust_laplacian
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    from scipy import sparse
    from scipy.sparse.linalg import spsolve

    names = [g.name for g in source.vertex_groups]
    if not names:
        sys.exit(f"{source.name} has no vertex groups to copy")
    V1, F1, N1 = world_tris(source)
    V2, F2, N2 = world_tris(target)
    W1 = np.zeros((len(V1), len(names)))
    for v in source.data.vertices:
        for g in v.groups:
            W1[v.index, g.group] = g.weight
    if dist is None:
        dist = 0.05 * float(np.linalg.norm(V1.max(0) - V1.min(0)))  # 5% of the body's size

    # 1) closest-point match with distance + normal checks
    bvh = BVHTree.FromPolygons([tuple(v) for v in V1], [tuple(f) for f in F1])
    W2 = np.zeros((len(V2), len(names)))
    matched = np.zeros(len(V2), dtype=bool)
    cos_lim = np.cos(np.radians(angle))
    for i, p in enumerate(V2):
        loc, _n, fi, d = bvh.find_nearest(p)
        if loc is None:
            continue
        tri = F1[fi]
        b = np.array(poly_3d_calc([V1[t] for t in tri], loc))
        W2[i] = b @ W1[tri]
        n = b @ N1[tri]
        n /= (np.linalg.norm(n) + 1e-12)
        # also accept flipped normals (cloth/armour shells often face either way)
        if d <= dist and abs(float(n @ N2[i])) >= cos_lim:
            matched[i] = True

    # 2) inpaint unmatched vertices: minimise the squared Laplacian energy with matched ones fixed
    if (~matched).any() and matched.any():
        L, M = robust_laplacian.mesh_laplacian(V2, F2)
        Minv = sparse.diags(1.0 / np.maximum(M.diagonal(), 1e-12))
        Q = (L + L @ Minv @ L).tocsr()
        u, k = np.where(~matched)[0], np.where(matched)[0]
        Quu = Q[u][:, u].tocsc() + sparse.identity(len(u)) * 1e-10
        rhs = -(Q[u][:, k] @ W2[k])
        W2[u] = np.column_stack([spsolve(Quu, rhs[:, j]) for j in range(len(names))]).reshape(len(u), -1)

    # 3) clean up: clamp, keep the 4 strongest bones per vertex (game engines), normalise
    W2 = np.clip(W2, 0, 1)
    if W2.shape[1] > 4:
        keep = np.argsort(-W2, axis=1)[:, :4]
        mask = np.zeros_like(W2, dtype=bool)
        np.put_along_axis(mask, keep, True, axis=1)
        W2[~mask] = 0
    s = W2.sum(1, keepdims=True)
    W2 = np.where(s > 0, W2 / np.maximum(s, 1e-12), W2)

    target.vertex_groups.clear()
    groups = [target.vertex_groups.new(name=n) for n in names]
    for j, g in enumerate(groups):
        nz = np.where(W2[:, j] > 1e-4)[0]
        for i in nz:
            g.add([int(i)], float(W2[i, j]), "REPLACE")
    # follow the same armature as the source
    arm = next((m.object for m in source.modifiers if m.type == "ARMATURE" and m.object), None) or source.parent
    if arm is not None and arm.type == "ARMATURE":
        if not any(m.type == "ARMATURE" for m in target.modifiers):
            target.modifiers.new("Armature", "ARMATURE").object = arm
        if target.parent is None:
            mw = target.matrix_world.copy(); target.parent = arm; target.matrix_world = mw
    print(f"weights {source.name} -> {target.name}: {matched.sum()}/{len(V2)} verts matched directly, "
          f"{(~matched).sum()} inpainted, {len(names)} bones")


def cmd_transfer(a):
    load(a.input)
    src = obj(a.source)
    for t in a.targets.split(","):
        transfer_weights(src, obj(t.strip()), a.dist, a.angle)
    save(a.output)


# ---------------------------------------------------------------- bake
def cmd_bake(a):
    load(a.input)
    o = obj(a.obj)
    select_only(o)
    os.makedirs(a.output, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.samples
    # Remeshing (QuadriFlow/voxel) destroys UVs, so by default make a fresh unwrap for the bake.
    if a.keep_uv and o.data.uv_layers:
        print("keeping existing UVs")
    else:
        for uv in list(o.data.uv_layers):
            o.data.uv_layers.remove(uv)
        o.data.uv_layers.new(name="UVMap")
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-5)  # glTF splits verts per face; rejoin so UV islands are big
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")
    if not o.data.materials:
        sys.exit("object has no material to bake")
    passes = {"color": ("DIFFUSE", True), "roughness": ("ROUGHNESS", False), "normal": ("NORMAL", False)}
    for label, (kind, is_color) in passes.items():
        img = bpy.data.images.new(f"{o.name}_{label}", a.size, a.size, alpha=False)
        img.colorspace_settings.name = "sRGB" if is_color else "Non-Color"
        for m in o.data.materials:
            if not m or not m.use_nodes:
                continue
            nt = m.node_tree
            n = nt.nodes.get("_bake_target") or nt.nodes.new("ShaderNodeTexImage")
            n.name = "_bake_target"; n.image = img
            nt.nodes.active = n
        kw = {"type": kind, "margin": 8, "use_clear": True}
        if kind == "DIFFUSE":
            sc.render.bake.use_pass_direct = False; sc.render.bake.use_pass_indirect = False
            sc.render.bake.use_pass_color = True
            kw.update(pass_filter={"COLOR"})
        bpy.ops.object.bake(**kw)
        path = os.path.join(a.output, f"{o.name}_{label}.png")
        img.filepath_raw = path; img.file_format = "PNG"; img.save()
        print("baked", path)
    # One game-ready material from the baked maps (procedural node setups don't survive glTF export).
    m = bpy.data.materials.new(o.name + "_baked")
    try:
        m.use_nodes = True
    except AttributeError:
        pass
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    imgs = {k: bpy.data.images.load(os.path.join(a.output, f"{o.name}_{k}.png")) for k in passes}
    for k in ("roughness", "normal"):
        imgs[k].colorspace_settings.name = "Non-Color"
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.image = imgs["color"]
    nt.links.new(tc.outputs["Color"], bsdf.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = imgs["roughness"]
    nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = imgs["normal"]
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tn.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    o.data.materials.clear(); o.data.materials.append(m)
    out = os.path.join(a.output, f"{o.name}_baked.glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB")
    print("saved", out)
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))


def main():
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    i = s.add_parser("info"); i.add_argument("input")
    r = s.add_parser("remesh"); r.add_argument("input"); r.add_argument("output")
    r.add_argument("--obj", required=True); r.add_argument("--faces", type=int, default=5000)
    r.add_argument("--voxel", type=float); r.add_argument("--symmetry", action="store_true")
    r.add_argument("--dist", type=float); r.add_argument("--angle", type=float, default=30.0)
    t = s.add_parser("transfer"); t.add_argument("input"); t.add_argument("output")
    t.add_argument("--source", required=True); t.add_argument("--targets", required=True)
    t.add_argument("--dist", type=float); t.add_argument("--angle", type=float, default=30.0)
    b = s.add_parser("bake"); b.add_argument("input"); b.add_argument("output")
    b.add_argument("--obj", required=True); b.add_argument("--size", type=int, default=1024)
    b.add_argument("--samples", type=int, default=16)
    b.add_argument("--keep-uv", action="store_true", help="bake onto the existing UVs instead of a fresh unwrap")
    b.add_argument("--blend", help="also save a .blend with the baked textures wired into a new material")
    a = p.parse_args()
    {"info": cmd_info, "remesh": cmd_remesh, "transfer": cmd_transfer, "bake": cmd_bake}[a.cmd](a)


if __name__ == "__main__":
    main()

#!/usr/bin/env bash
# Install Motion2MixamoRig (MaxLiu22, Apache-2.0) in the cloud workspace.
# Usage: bash setup_m2mr.sh [install_dir]   (default /tmp/m2mr)
# Tested 2026-11-30 on v0.1.8, Linux, Python 3.11 via uv, CPU only.
set -euo pipefail
DIR="${1:-/tmp/m2mr}"
mkdir -p "$DIR"
if [ ! -d "$DIR/Motion2MixamoRig/.git" ]; then
  git clone --depth 1 -q https://github.com/MaxLiu22/Motion2MixamoRig.git "$DIR/Motion2MixamoRig"
fi
cd "$DIR/Motion2MixamoRig"
# Python 3.11 venv (the system 3.13 is too new for some deps).
[ -d .venv ] || uv venv -q -p 3.11 .venv
source .venv/bin/activate
# chumpy breaks under build isolation; install it first, without isolation.
uv pip install -q pip setuptools wheel "numpy>=1.26"
uv pip install -q --no-build-isolation "chumpy==0.70"
# Plain PyPI only: download.pytorch.org is blocked by the proxy here.
uv pip install -q -e .
mkdir -p assets/body_models/smplx assets/mixamo assets/video assets/image
command -v ffmpeg >/dev/null || echo "WARN: no ffmpeg - output videos will be silent"
m2mr doctor || true
echo "READY: source $DIR/Motion2MixamoRig/.venv/bin/activate && cd $DIR/Motion2MixamoRig"

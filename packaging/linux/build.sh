#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUTPUT_ROOT="${OUTPUT_ROOT:-$ROOT/artifacts/linux}"
BUILD_ROOT="$OUTPUT_ROOT/build"
VENV="$BUILD_ROOT/venv"
PYTHON_BIN="${PYTHON_BIN:-python3}"

mkdir -p "$OUTPUT_ROOT" "$BUILD_ROOT"
"$PYTHON_BIN" -m venv "$VENV"
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install -r "$ROOT/requirements.txt"
"$VENV/bin/python" -m PyInstaller --noconfirm --clean --windowed \
  --name TopazioMicroscope \
  --icon "$ROOT/assets/topazio-microscope.ico" \
  --add-data "$ROOT/assets:assets" \
  --paths "$ROOT" \
  --distpath "$BUILD_ROOT/dist" \
  --workpath "$BUILD_ROOT/work" \
  --specpath "$BUILD_ROOT/spec" \
  "$ROOT/run_app.py"

PACKAGE="$BUILD_ROOT/dist/TopazioMicroscope"
ARCHIVE="$OUTPUT_ROOT/TopazioMicroscope-linux-x86_64.tar.gz"
tar -czf "$ARCHIVE" -C "$BUILD_ROOT/dist" TopazioMicroscope
sha256sum "$ARCHIVE" > "$ARCHIVE.sha256"
printf 'Package: %s\nArchive: %s\n' "$PACKAGE" "$ARCHIVE"

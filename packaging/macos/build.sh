#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUTPUT_ROOT="${OUTPUT_ROOT:-$ROOT/artifacts/macos}"
BUILD_ROOT="$OUTPUT_ROOT/build"
VENV="$BUILD_ROOT/venv"
PYTHON_BIN="${PYTHON_BIN:-python3}"
ARCH="$(uname -m)"

mkdir -p "$OUTPUT_ROOT" "$BUILD_ROOT"
"$PYTHON_BIN" -m venv "$VENV"
"$VENV/bin/python" -m pip install --upgrade pip
"$VENV/bin/python" -m pip install -r "$ROOT/requirements.txt"
"$VENV/bin/python" -m PyInstaller --noconfirm --clean --windowed \
  --name TopazioMicroscope \
  --add-data "$ROOT/assets:assets" \
  --paths "$ROOT" \
  --distpath "$BUILD_ROOT/dist" \
  --workpath "$BUILD_ROOT/work" \
  --specpath "$BUILD_ROOT/spec" \
  "$ROOT/run_app.py"

APP="$BUILD_ROOT/dist/TopazioMicroscope.app"
if [[ ! -d "$APP" ]]; then
  echo "Aplicativo macOS não foi gerado: $APP" >&2
  exit 1
fi

ARCHIVE="$OUTPUT_ROOT/TopazioMicroscope-macos-${ARCH}.tar.gz"
tar -czf "$ARCHIVE" -C "$BUILD_ROOT/dist" TopazioMicroscope.app
shasum -a 256 "$ARCHIVE" > "$ARCHIVE.sha256"
printf 'App: %s\nArchive: %s\n' "$APP" "$ARCHIVE"

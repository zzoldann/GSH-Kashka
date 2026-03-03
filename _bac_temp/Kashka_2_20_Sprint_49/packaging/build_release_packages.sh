#!/usr/bin/env bash
set -euo pipefail

SPRINT_PATH="."
APP_NAME="SuperHronuS_Kashka"
ONEFILE=0
SKIP_GATE=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --sprint) SPRINT_PATH="$2"; shift 2;;
    --name) APP_NAME="$2"; shift 2;;
    --onefile) ONEFILE=1; shift;;
    --skip-gate) SKIP_GATE=1; shift;;
    *) echo "Unknown arg: $1"; exit 2;;
  esac
done

ask_yes_no() {
  local prompt="$1"
  read -r -p "$prompt (y/N) " ans
  [[ "$ans" =~ ^(y|yes)$ ]]
}

SPRINT_PATH="$(cd "$SPRINT_PATH" && pwd)"
ROOT_DIR="$(cd "$SPRINT_PATH/.." && pwd)"

echo "=== Build packages (Linux AppImage) ==="
echo "Sprint: $SPRINT_PATH"
echo "Venv:   $ROOT_DIR/.venv"

if ! ask_yes_no "Build Linux AppImage via PyInstaller + appimagetool?"; then
  echo "[SKIP]"; exit 0
fi

cd "$SPRINT_PATH"

ENTRY=""
if [[ -f "./radio_link_calc.py" ]]; then
  ENTRY="./radio_link_calc.py"
elif ls ./radio_link_calc_Sprint*.py >/dev/null 2>&1; then
  ENTRY="$(ls -1 ./radio_link_calc_Sprint*.py | sort -r | head -n 1)"
fi
if [[ -z "$ENTRY" ]]; then
  echo "[FAIL] Entry script not found: radio_link_calc.py"; exit 3
fi
echo "[INFO] Entry: $ENTRY"

# Ensure shared venv exists (next to sprints)
if [[ -x ./setup_venv.sh ]]; then
  ./setup_venv.sh
fi

PY="$ROOT_DIR/.venv/bin/python"
if [[ ! -x "$PY" ]]; then
  echo "[FAIL] shared venv python not found: $PY"; exit 4
fi

export PYTHONDONTWRITEBYTECODE=1

"$PY" -m pip install --upgrade pip
if [[ -f ./requirements.txt ]]; then
  "$PY" -m pip install -r ./requirements.txt
fi
"$PY" -m pip install 'pyinstaller>=6.0,<7.0'

rm -rf ./dist ./build

PI_ARGS=(--clean --noconfirm --name "$APP_NAME")
if [[ $ONEFILE -eq 1 ]]; then
  PI_ARGS+=(--onefile)
else
  PI_ARGS+=(--onedir)
fi
PI_ARGS+=(--noconsole --collect-all PySide6 --collect-all shiboken6 "$ENTRY")

"$PY" -m PyInstaller "${PI_ARGS[@]}"

echo "[OK] PyInstaller build done"

TOOL="./packaging/tools/appimagetool-x86_64.AppImage"
if [[ ! -x "$TOOL" ]]; then
  echo "[FAIL] appimagetool not found/executable: $TOOL"
  echo "Put appimagetool-x86_64.AppImage into packaging/tools and chmod +x it."
  exit 5
fi

APPDIR="./dist/AppDir"
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/applications" "$APPDIR/usr/share/icons/hicolor/256x256/apps"

if [[ $ONEFILE -eq 1 ]]; then
  cp "./dist/$APP_NAME" "$APPDIR/usr/bin/$APP_NAME"
else
  cp -r "./dist/$APP_NAME" "$APPDIR/usr/bin/$APP_NAME"
fi
chmod +x "$APPDIR/usr/bin/$APP_NAME" || true

if [[ -f ./SuperHronuS_Kashka.desktop ]]; then
  cp ./SuperHronuS_Kashka.desktop "$APPDIR/usr/share/applications/$APP_NAME.desktop"
elif [[ -f ./app.desktop ]]; then
  cp ./app.desktop "$APPDIR/usr/share/applications/$APP_NAME.desktop"
else
  cat > "$APPDIR/usr/share/applications/$APP_NAME.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=$APP_NAME
Exec=$APP_NAME
Icon=$APP_NAME
Categories=Utility;
Terminal=false
DESK
fi

if [[ -f ./icon.png ]]; then
  cp ./icon.png "$APPDIR/usr/share/icons/hicolor/256x256/apps/$APP_NAME.png"
else
  printf '' > "$APPDIR/usr/share/icons/hicolor/256x256/apps/$APP_NAME.png"
fi

cat > "$APPDIR/AppRun" <<APPRUN
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/$APP_NAME" "$@"
APPRUN
chmod +x "$APPDIR/AppRun"

OUT="./dist/${APP_NAME}-x86_64.AppImage"
rm -f "$OUT"
"$TOOL" "$APPDIR" "$OUT"

echo "[OK] AppImage built: $OUT"

if [[ $SKIP_GATE -eq 0 ]]; then
  if [[ -x ./qa_stage_c_3x.sh ]]; then
    if ask_yes_no "Run stable exit-gate now? (recommended)"; then
      ./qa_stage_c_3x.sh
    fi
  fi
fi

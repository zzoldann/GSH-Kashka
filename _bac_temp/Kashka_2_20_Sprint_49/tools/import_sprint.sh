#!/usr/bin/env bash
set -euo pipefail

zip_name="${1:?zip name required}"
sha_name="${2:-}"
root="${3:-$HOME/PROJECTS/Kashka}"

inbox="$root/_inbox"
mkdir -p "$inbox"
search_dirs=(
  "$root"
  "$inbox"
)

zip_path=""
for d in "${search_dirs[@]}"; do
  if [ -f "$d/$zip_name" ]; then zip_path="$d/$zip_name"; break; fi
done

if [ -z "$zip_path" ]; then
  echo "ZIP not found. Checked:"
  for d in "${search_dirs[@]}"; do echo "  $d/$zip_name"; done
  exit 2
fi

echo "ZIP found: $zip_path"
hash="$(sha256sum "$zip_path" | awk '{print tolower($1)}')"
echo "SHA256(zip): $hash"

if [ -n "$sha_name" ]; then
  sha_path=""
  for d in "${search_dirs[@]}"; do
    if [ -f "$d/$sha_name" ]; then sha_path="$d/$sha_name"; break; fi
  done
  if [ -n "$sha_path" ]; then
    expected="$(head -n 1 "$sha_path" | tr -d '\r' | awk '{print tolower($1)}')"
    if [ "${#expected}" -ge 64 ] && [ "$expected" != "$hash" ]; then
      echo "SHA256 mismatch! expected=$expected actual=$hash" >&2
      exit 3
    fi
    echo "SHA256 OK"
  else
    echo "[WARN] SHA file not found; only computed hash is shown."
  fi
fi

mkdir -p "$root"
unzip -o "$zip_path" -d "$root" >/dev/null
echo "Done. Artifacts may be placed into $root (preferred) or $root/_inbox."

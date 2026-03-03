#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PowerShell parser check for packaging/ops scripts.

Goal:
- Fail fast on any ParserError in key .ps1 scripts before a release.
- Does NOT execute scripts; only parses.

Windows-only by design (requires powershell.exe).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def _is_windows() -> bool:
    return os.name == "nt" or sys.platform.startswith("win")


def _repo_root() -> Path:
    # tools/ps_parse_check.py -> tools -> repo
    return Path(__file__).resolve().parents[1]


def _collect_ps1(root: Path) -> list[Path]:
    candidates: list[Path] = []

    # Core ops/packaging scripts (explicit list keeps it stable)
    explicit = [
        root / "pack_src_zip_sha.ps1",
        root / "make_release_src_zip.ps1",
        root / "build_release_packages.ps1",
        root / "export_all_profiles.ps1",
        root / "qa_release.ps1",
        root / "qa_gui_smoke.ps1",
        root / "bootstrap_gatepack_stable.ps1",
    ]

    for p in explicit:
        if p.exists() and p.suffix.lower() == ".ps1":
            candidates.append(p)

    # packaging/*.ps1
    pkg = root / "packaging"
    if pkg.exists():
        candidates.extend(sorted(pkg.rglob("*.ps1")))

    # GatePack_STABLE scripts are inside a zip (not here).

    # De-dup + stable ordering
    uniq = {}
    for p in candidates:
        uniq[str(p.resolve())] = p.resolve()

    return sorted(uniq.values(), key=lambda x: str(x).lower())


def _run_powershell_parse(paths: list[Path]) -> tuple[int, str]:
    # Build a single PowerShell command to parse all files and print errors.
    # Note: this only parses; it doesn't run scripts.
    # Use -NoProfile to avoid user profile side effects.

    # Escape single quotes for PS single-quoted string
    ps_paths = [str(p).replace("'", "''") for p in paths]

    ps = "powershell.exe"

    cmd = [
        ps,
        "-NoProfile",
        "-NonInteractive",
        "-Command",
        "& {\n"
        "  $allOk = $true;\n"
        "  $files = @('" + "','".join(ps_paths) + "');\n"
        "  foreach ($f in $files) {\n"
        "    $t = $null; $e = $null;\n"
        "    [void][System.Management.Automation.Language.Parser]::ParseFile($f, [ref]$t, [ref]$e);\n"
        "    if ($e -and $e.Count -gt 0) {\n"
        "      $allOk = $false;\n"
        "      Write-Host ('[PARSERERROR] ' + $f);\n"
        "      foreach ($err in $e) { Write-Host ('  - ' + $err.ToString()) }\n"
        "    } else {\n"
        "      Write-Host ('[OK] ' + $f);\n"
        "    }\n"
        "  }\n"
        "  if (-not $allOk) { exit 13 }\n"
        "  exit 0\n"
        "}"
    ]

    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout or "") + ("\n" + r.stderr if r.stderr else "")
    return r.returncode, out.strip()


def main() -> int:
    root = _repo_root()

    if not _is_windows():
        # On Linux/macOS, just skip. Packaging scripts are Windows PS.
        print("[INFO] ps_parse_check: non-Windows platform -> SKIP")
        return 0

    paths = _collect_ps1(root)
    if not paths:
        print("[WARN] ps_parse_check: no .ps1 candidates found")
        return 0

    code, out = _run_powershell_parse(paths)
    print(out)

    if code != 0:
        print(f"[FAIL] PowerShell parse-check failed (exit={code}).")
        return 1

    print("[OK] PowerShell parse-check: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

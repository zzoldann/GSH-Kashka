FixPack Sprint2.20.49_fix12

Goal:
  Stop import leakage from Sprint_48 overriding Sprint_49 even when PYTHONPATH/KASHKA_SPRINT_DIR is set.

What it does:
  - Audits venv site-packages for references to Kashka_2_20_Sprint_48 (writes _logs\fixpack_venv_audit_latest.log).
  - Sanitizes *.pth and easy-install.pth: removes Sprint_* lines except Sprint_49.
  - Rewires *.egg-link to Sprint_49 if pointing to Sprint_48.
  - Moves a physical site-packages\kashka directory aside to backups if present.
  - Installs BOTH sitecustomize.py and usercustomize.py to enforce sys.path after .pth processing.
  - Writes kashka_active_sprint.pth -> Sprint_49.
  - Built-in runtime-probe validates import kashka from Sprint_49; if not, APPLY exits 31.

PS5.1:
  - No ConvertTo/From-Json.
  - No Write-Host. Output via [Console]::WriteLine in ps1.

Logs:
  C:\PROJECTS\Kashka\_logs\fixpack_path_enforce_latest.log
  C:\PROJECTS\Kashka\_logs\fixpack_venv_audit_latest.log

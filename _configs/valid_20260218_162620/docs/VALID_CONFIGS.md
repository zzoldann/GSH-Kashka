# VALID CONFIGS (Sprint_02)

Goal: keep a known-good set of configs and key runtime files under the shared root `C:\PROJECTS\Kashka`.

What we store
- User profile JSON (optional): link profile inputs (propagation_model, fresnel, tx/rx, etc.)
- Sample profiles folder (if present)
- Gate scripts + GatePack zip (so Stage C is reproducible)
- Minimal manifest with SHA256 per file

Windows: use `save_valid_configs.ps1` (writes to `C:\PROJECTS\Kashka\_configs\<timestamp>`).
Linux: use `save_valid_configs.sh` (writes to `./_configs/<timestamp>`).

Notes
- Scripts are ASCII-only to satisfy the Stage C ASCII gate.
- No heavy logic, only file copy + manifest.

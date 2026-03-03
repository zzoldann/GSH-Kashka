# Codex task prompt template (GSH-Kashka)

Use this template in a GitHub Issue/PR comment when tagging Codex.

---

@codex

## Goal
<ONE sentence. What must be achieved?>

## Constraints (must-follow)
- Do NOT break release discipline:
  - New entries at top (CHANGELOG/versions/etc) if touched.
  - If you add/modify PowerShell scripts: `param(...)` must be the first executable statement (comments/blank lines allowed before it). `cls` goes AFTER `param`.
  - Keep Windows PowerShell 5.1 compatibility for `.ps1`.
- No wide refactors unless explicitly requested.
- Keep changes minimal, deterministic, and reversible.
- Prefer adding tests/CI gates over runtime hacks.

## Repo context
- Package/app entry: `kashka` (PySide6 UI).
- CI must stay green on:
  - ubuntu-latest (headless UI smoke)
  - windows-latest with `shell: powershell` (PS5.1 behavior gate)

## Definition of Done (DoD)
- A PR is opened with:
  - Clear title: `fix(<area>): <short>` or `chore(ci): <short>`
  - Summary of changes + why
  - Evidence: CI passed (linux + windows), including UI-smoke and param-first gate
- If scripts were modified:
  - Add/adjust CI checks if needed
  - Ensure `param` placement is correct

## Commands to run in the Codex environment
- `python -m compileall -q .`
- `pytest -q` (if tests exist)
- `python .github/ui_smoke.py` (or `xvfb-run -a python .github/ui_smoke.py` on linux)

## What to change (checklist)
- [ ] Identify exact files/lines to modify
- [ ] Make smallest possible patch
- [ ] Add/adjust tests or CI gates that prevent regression
- [ ] Update docs only if required by the change

## Notes / gotchas
- UI smoke should only validate “window creates, shows, event loop runs, closes” — no brittle UI interactions.
- Avoid editing `app.py` for instrumentation unless explicitly required; prefer tests/CI hooks.

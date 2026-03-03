# ENV rules (canonical)

This sprint series uses ONE shared Python venv for all sprints.

Windows (PowerShell):
- Project root: C:\PROJECTS\Kashka
- Shared venv path: C:\PROJECTS\Kashka\.venv
- Sprint folders: C:\PROJECTS\Kashka\Kashka_2_9_Sprint_3, _2, _3, ...

Linux (bash):
- Recommended root: ~/PROJECTS/Kashka
- Shared venv path: ~/PROJECTS/Kashka/.venv
- Sprint folders: ~/PROJECTS/Kashka/Kashka_2_9_Sprint_3, _2, _3, ...

Rule:
- Never create .venv inside a sprint folder.
- All scripts (run/qa/packaging) must reference the shared venv in the project root.

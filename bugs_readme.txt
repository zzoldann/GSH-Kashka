PS C:\PROJECTS\Kashka> $ErrorActionPreference = "Stop"
PS C:\PROJECTS\Kashka>
PS C:\PROJECTS\Kashka> $root = "C:\PROJECTS\Kashka"
PS C:\PROJECTS\Kashka> $src  = Join-Path $root "Kashka_2_12_Sprint_04"
PS C:\PROJECTS\Kashka> $dst  = Join-Path $root "Kashka_2_12_Sprint_05"
PS C:\PROJECTS\Kashka>
PS C:\PROJECTS\Kashka> if (!(Test-Path $src)) { throw "Не найден Sprint_04 — база обязательна." }
PS C:\PROJECTS\Kashka>
PS C:\PROJECTS\Kashka> if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
PS C:\PROJECTS\Kashka>
PS C:\PROJECTS\Kashka> Write-Host "== CLONE 04 -> 05 ==" -ForegroundColor Cyan
== CLONE 04 -> 05 ==
PS C:\PROJECTS\Kashka> Copy-Item $src $dst -Recurse
PS C:\PROJECTS\Kashka>
PS C:\PROJECTS\Kashka> Write-Host "== PATCH BUILD ==" -ForegroundColor Cyan
== PATCH BUILD ==
PS C:\PROJECTS\Kashka> (Get-Content "$dst\kashka\constants.py") `
>>   -replace 'Sprint2\.12\.04','Sprint2.12.05' `
>>   | Set-Content "$dst\kashka\constants.py"
PS C:\PROJECTS\Kashka>
PS C:\PROJECTS\Kashka> Write-Host "== ADD PROPAGATION MODEL SCAFFOLD ==" -ForegroundColor Cyan
== ADD PROPAGATION MODEL SCAFFOLD ==
PS C:\PROJECTS\Kashka>
PS C:\PROJECTS\Kashka> $propFile = "$dst\kashka\core\propagation_models.py"
PS C:\PROJECTS\Kashka> @"
>> from math import log10
>>
>> def fspl(f_mhz, d_km):
>>     if d_km <= 0:
>>         return 0.0
>>     return 32.44 + 20*log10(f_mhz) + 20*log10(d_km)
>>
>> def compute_path_loss(model, f_mhz, d_km, env=None):
>>     if model == "FSPL":
>>         return fspl(f_mhz, d_km)
>>     # scaffold: future models
>>     return fspl(f_mhz, d_km)
>> "@ | Set-Content $propFile -Encoding UTF8
PS C:\PROJECTS\Kashka>
PS C:\PROJECTS\Kashka> Write-Host "== DONE Sprint2.12.05 CREATED ==" -ForegroundColor Green
== DONE Sprint2.12.05 CREATED ==
PS C:\PROJECTS\Kashka> cd C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05
PS C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05> .\GatePack_STABLE\qa_stage_c_3x.ps1
[2026-02-14 19:19:59] === Stage C exit-gate: 3x runs (start) ===
[2026-02-14 19:19:59] Working dir: C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\GatePack_STABLE
[2026-02-14 19:19:59] Stage C script: C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\GatePack_STABLE\qa_stage_c.ps1
[2026-02-14 19:19:59] Log file: C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\stage_c_3x_20260214_191959.log
[2026-02-14 19:19:59] === Stage C run 1/3 ===
[INFO] Repo root: C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05
[INFO] Shared root: C:\PROJECTS\Kashka
[INFO] Stage C log: C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\stage_c_20260214_192000.log
[INFO] Python selected: C:\PROJECTS\Kashka\.venv\Scripts\python.exe
[OK] Preflight: MainWindow._update_los present.
=== Stage C: Clean-tree scrub (pycache) ===
[OK] clean_tree_scrub: OK
=== Stage C: Repo preflight ===
[OK] preflight_repo: OK
[OK] Repo preflight: OK
=== Stage C: ASCII-only scripts ===
[OK] ascii_only: OK
[OK] ASCII-only scripts: OK
=== Stage C: Syntax check ===
[FAIL] syntax_check: exit=2
[INFO] syntax_check: stdout log: C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\syntax_check.out.log
[INFO] syntax_check: stderr log: C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\syntax_check.err.log
--- STDERR ---
[FAIL] SyntaxError at C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\kashka\core\propagation_models.py:1:1: invalid non-printable character U+FEFF
[FAIL] Syntax check failed: 1 file(s).

[FAIL] Syntax check failed (exit=2).
[2026-02-14 19:20:02] [FAIL] Stage C run 1/3 failed with exit code 1
[2026-02-14 19:20:02] === FAIL DIAG: Stage C transcript tail ===
[2026-02-14 19:20:02] [INFO] Tail(240): C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\stage_c_20260214_192000.log
**********************
Начало записи сценария Windows PowerShell
Время начала: 20260214192000
Имя пользователя: SOLTINOSTHP\Smila
Запуск от имени пользователя: SOLTINOSTHP\Smila
Имя конфигурации:
Компьютер: SOLTINOSTHP (Microsoft Windows NT 10.0.26200.0)
Ведущее приложение: C:\WINDOWS\System32\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\GatePack_STABLE\qa_stage_c.ps1
ИД процесса: 11888
PSVersion: 5.1.26100.7462
PSEdition: Desktop
PSCompatibleVersions: 1.0, 2.0, 3.0, 4.0, 5.0, 5.1.26100.7462
BuildVersion: 10.0.26100.7462
CLRVersion: 4.0.30319.42000
WSManStackVersion: 3.0
PSRemotingProtocolVersion: 2.3
SerializationVersion: 1.1.0.1
**********************
[INFO] Stage C log: C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\stage_c_20260214_192000.log
[INFO] Python selected: C:\PROJECTS\Kashka\.venv\Scripts\python.exe
[OK] Preflight: MainWindow._update_los present.
=== Stage C: Clean-tree scrub (pycache) ===
[OK] clean_tree_scrub: OK
=== Stage C: Repo preflight ===
[OK] preflight_repo: OK
[OK] Repo preflight: OK
=== Stage C: ASCII-only scripts ===
[OK] ascii_only: OK
[OK] ASCII-only scripts: OK
=== Stage C: Syntax check ===
[FAIL] syntax_check: exit=2
[INFO] syntax_check: stdout log: C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\syntax_check.out.log
[INFO] syntax_check: stderr log: C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\syntax_check.err.log
--- STDERR ---
[FAIL] SyntaxError at C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\kashka\core\propagation_models.py:1:1: invalid non-printable character U+FEFF
[FAIL] Syntax check failed: 1 file(s).
[FAIL] Syntax check failed (exit=2).
**********************
Конец записи протокола Windows PowerShell
Время окончания: 20260214192002
**********************
[2026-02-14 19:20:02] === FAIL DIAG: stderr tail: syntax_check.err.log ===
[2026-02-14 19:20:02] [INFO] Tail(120): C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\syntax_check.err.log
[FAIL] SyntaxError at C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\kashka\core\propagation_models.py:1:1: invalid non-printable character U+FEFF
[FAIL] Syntax check failed: 1 file(s).
[2026-02-14 19:20:02] === FAIL DIAG: stderr tail: ascii_only.err.log ===
[2026-02-14 19:20:02] [INFO] Tail(120): C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\ascii_only.err.log
[2026-02-14 19:20:02] === FAIL DIAG: stderr tail: preflight_repo.err.log ===
[2026-02-14 19:20:02] [INFO] Tail(120): C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\preflight_repo.err.log
[2026-02-14 19:20:02] [FAIL] Stage C failed. See log: C:\Users\Smila\AppData\Local\Temp\Kashka_StageC_logs\stage_c_3x_20260214_191959.log
PS C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05> C:\PROJECTS\Kashka\.venv\Scripts\python.exe -m kashka.app
Traceback (most recent call last):
  File "<frozen runpy>", line 198, in _run_module_as_main
  File "<frozen runpy>", line 88, in _run_code
  File "C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\kashka\app.py", line 382, in <module>
    raise SystemExit(main())
                     ^^^^^^
  File "C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\kashka\app.py", line 376, in main
    w = MainWindow()
        ^^^^^^^^^^^^
  File "C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\kashka\ui\main_window.py", line 130, in __init__
    self._build_compare_dock()
  File "C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\kashka\ui\main_window.py", line 702, in _build_compare_dock
    self._compare_ctl.build()
  File "C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05\kashka\ui\compare_dock.py", line 328, in build
    self._btn_run.clicked.connect(self.run_compare)
                                  ^^^^^^^^^^^^^^^^
AttributeError: 'CompareDockController' object has no attribute 'run_compare'
PS C:\PROJECTS\Kashka\Kashka_2_12_Sprint_05>
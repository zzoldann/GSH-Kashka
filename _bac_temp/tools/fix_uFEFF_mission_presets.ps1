param(
  [string]$SprintDir = "C:\PROJECTS\Kashka\Kashka_2_20_Sprint_49"
)

$ErrorActionPreference = "Stop"

$Target = Join-Path $SprintDir "kashka\core\mission_presets.py"
if (!(Test-Path $Target)) { throw "Not found: $Target" }

$bak = "$Target.bak_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
Copy-Item -Force $Target $bak

$text = Get-Content -Raw -Encoding UTF8 $Target
$clean = $text -replace ([char]0xFEFF), ''

if ($clean -ne $text) {
  # write UTF-8 (Windows PowerShell writes with BOM sometimes; ok for Python if FEFF removed from content)
  Set-Content -Encoding UTF8 -Value $clean -Path $Target
  Write-Host "[OK] Removed U+FEFF: $Target"
  Write-Host "[OK] Backup: $bak"
} else {
  Write-Host "[INFO] No U+FEFF found; nothing changed."
  Write-Host "[INFO] Backup kept: $bak"
}

Get-Content -TotalCount 3 -Encoding UTF8 $Target | ForEach-Object { "[HEAD] $_" }

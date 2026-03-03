param(
  [string]$Target = "C:\PROJECTS\Kashka\Kashka_2_20_Sprint_49\kashka\core\mission_presets.py"
)

$ErrorActionPreference = "Stop"
if (!(Test-Path $Target)) { throw "Not found: $Target" }

$bak = "$Target.bak_hdr_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
Copy-Item -Force $Target $bak

# Read as text, normalize
$text = [System.IO.File]::ReadAllText($Target)

# 1) remove ALL U+FEFF anywhere
$text = $text.Replace([char]0xFEFF, [string]::Empty)

# 2) remove any encoding-cookie line (coding: ...)
$text = [regex]::Replace($text, '(?m)^\s*#.*coding[:=].*\r?\n', '')

# 3) remove existing future import (we'll re-insert correctly)
$text = [regex]::Replace($text, '(?m)^\s*from __future__ import annotations\s*\r?\n', '')

# 4) extract first triple-quoted block as docstring (earliest """...""" or '''...''')
$pat = "(?s)(\"\"\".*?\"\"\"|'''.*?''')"
$m = [regex]::Match($text, $pat)

$doc = ""
$rest = $text
if ($m.Success) {
  $doc  = $m.Value.Trim()
  $rest = $text.Remove($m.Index, $m.Length)
}

$rest = $rest.TrimStart()

# 5) rebuild header
if ($doc -ne "") {
  $new = $doc + "`r`n`r`nfrom __future__ import annotations`r`n`r`n" + $rest
} else {
  $new = "from __future__ import annotations`r`n`r`n" + $rest
}

# 6) write UTF-8 WITHOUT BOM
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($Target, $new, $utf8NoBom)

Write-Host "[OK] patched: $Target"
Write-Host "[OK] backup:  $bak"

# show first 12 lines for sanity
(Get-Content -TotalCount 12 -Encoding UTF8 $Target) | ForEach-Object { "[HEAD] $_" }

# clean_sprint_tree.ps1 - remove runtime junk from sprint tree (clean-tree must be clean)
# ASCII-only. PowerShell 5.1+

param(
    [Parameter(Mandatory=$true)][string]$SprintRoot
)

$ErrorActionPreference = 'SilentlyContinue'

function Remove-Pyc {
    param([string]$Root)
    Get-ChildItem -Path $Root -File -Recurse -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -like '*.pyc' -or $_.Name -like '*.pyo' } |
        ForEach-Object { try { Remove-Item -Force $_.FullName -ErrorAction SilentlyContinue } catch {} }
}

function Remove-Pycache {
    param([string]$Root)
    Get-ChildItem -Path $Root -Directory -Recurse -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -eq '__pycache__' } |
        ForEach-Object { try { Remove-Item -Recurse -Force $_.FullName -ErrorAction SilentlyContinue } catch {} }
}

# 1) bytecode caches
Remove-Pycache -Root $SprintRoot
Remove-Pyc -Root $SprintRoot

# 2) sprint-local logs folder (should not exist in release tree)
$localLogs = Join-Path $SprintRoot '_logs'
if (Test-Path $localLogs) {
    try { Remove-Item -Recurse -Force $localLogs -ErrorAction SilentlyContinue } catch {}
}

exit 0

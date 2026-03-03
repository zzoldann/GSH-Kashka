param(
  [string]$Root = "C:\PROJECTS\Kashka",
  [string]$Sprint = "48"
)
# ASCII-only. PS5.1.
Set-StrictMode -Version Latest
$ErrorActionPreference="Stop"
function I([string]$s){ [Console]::WriteLine($s) }
function E([string]$s){ [Console]::Error.WriteLine($s) }
$Root=(Resolve-Path $Root).Path
$srcDir=Join-Path $Root ("Kashka_2_20_Sprint_" + $Sprint)
if(-not (Test-Path $srcDir)){ E ("[FAIL] Sprint folder not found: " + $srcDir); exit 1 }

$outZip=Join-Path $Root ("SuperHronuS_Kashka_v2_20_Sprint_" + $Sprint + "_src.zip")
$outSha=Join-Path $Root ("SHA256_SuperHronuS_Kashka_v2_20_Sprint_" + $Sprint + "_src.txt")
if(Test-Path $outZip){ Remove-Item -Force $outZip }

Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($srcDir, $outZip, [System.IO.Compression.CompressionLevel]::Optimal, $true)

$fs=[System.IO.File]::OpenRead($outZip)
$sha=[System.Security.Cryptography.SHA256]::Create()
$hb=$sha.ComputeHash($fs); $fs.Close()
$hex=-join ($hb | ForEach-Object { $_.ToString("x2") })
[System.IO.File]::WriteAllText($outSha, ($hex + "  " + [System.IO.Path]::GetFileName($outZip) + "`r`n"), [System.Text.Encoding]::UTF8)

I ("[OK] ZIP: " + $outZip)
I ("[OK] SHA: " + $outSha)
exit 0

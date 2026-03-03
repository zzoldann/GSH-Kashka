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
$target=Join-Path $Root ("Kashka_2_20_Sprint_" + $Sprint)
if(-not (Test-Path $target)){ E ("[FAIL] Sprint folder not found: " + $target); exit 1 }

$k=Join-Path $target "kashka"
if(-not (Test-Path $k)){ E ("[WARN] No kashka\\ in sprint. Baseline not applied."); }

$reportDir=Join-Path $Root "_logs"
if(-not (Test-Path $reportDir)){ $null=New-Item -ItemType Directory -Force -Path $reportDir }
$rep=Join-Path $reportDir ("diag_sources_sprint" + $Sprint + ".txt")
$sw=New-Object System.IO.StreamWriter($rep,$false,[System.Text.Encoding]::UTF8)
function W([string]$s){ $sw.WriteLine($s); $sw.Flush(); I $s }

W ("[TARGET] " + $target)
W ("[DOCS]   " + (Join-Path $target "docs"))
W ("[SEEDS]  " + (Join-Path $target "docs\seeds"))
W ("[PROF]   " + (Join-Path $target "docs\device_profiles"))
W ("")

# scan for config-like files
$patterns=@("preset","mission","compare","freq","modul","profile","selector")
$hits=0

foreach($f in Get-ChildItem -Path $target -Recurse -File -ErrorAction SilentlyContinue){
  $n=$f.Name.ToLower()
  if($n.EndsWith(".json") -or $n.EndsWith(".yml") -or $n.EndsWith(".yaml") -or $n.EndsWith(".py")){
    foreach($p in $patterns){
      if($n.Contains($p)){
        W ("[HIT] " + $f.FullName)
        $hits += 1
        break
      }
    }
  }
  if($hits -ge 300){ break }
}

W ("")
W ("[DONE] hits=" + $hits)
$sw.Close()
I ("[REPORT] " + $rep)
exit 0

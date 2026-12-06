[CmdletBinding()]
param([Parameter(Mandatory)][string]$Python,[string]$MapsRoot=(Join-Path $env:USERPROFILE 'Documents/Warcraft III/Maps'),[switch]$Install)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$reference=Join-Path $MapsRoot 'Tests/799X/799X Hero Balance Set 5.w3x'
$list=@()
foreach($k in 'solo','ffa'){
 $family=if($k -eq 'solo'){'Solo Foots'}else{'FFA Foots'}
 $prev="$family Hero Balance Set 5.w3x"
 $src=Join-Path $MapsRoot "Tests/$family/$prev"
 $name="$family Hero Balance Parity.w3x"
 $out=Join-Path $root "build/hero-balance-parity/$k/$name"
 if(!$Install){& $Python (Join-Path $PSScriptRoot port.py) $k $reference $src; if($LASTEXITCODE){throw "Build failed for $k"}}
 & $Python (Join-Path $PSScriptRoot port.py) $k $reference $src --verify
 if($LASTEXITCODE){throw "Packed verification failed for $k"}
 $report=Get-Content -Raw -LiteralPath ([IO.Path]::ChangeExtension($out,'verification.json')) | ConvertFrom-Json
 foreach($dir in "Tests/$family",$family){
  $active=@(Get-ChildItem -File -LiteralPath (Join-Path $MapsRoot $dir) | Where-Object Extension -in '.w3x','.w3m')
  if($active.Count -ne 1 -or $active[0].Name -ne $prev -or (Get-FileHash -LiteralPath $active[0].FullName).Hash -ne $report.previous_sha256){throw "Unexpected baseline in $dir"}
 }
 $list+=@{family=$family;out=$out;r=$report}
}
if(!$Install){return}
foreach($map in $list){
 $f=$map.family;$v=$map.r
 & (Join-Path $root 'tools/Install-Wc3Map.ps1') -Source $map.out -Channel Tests -MapType $f -MapsRoot $MapsRoot
 foreach($dir in "Tests/$f",$f){
  $active=@(Get-ChildItem -File -LiteralPath (Join-Path $MapsRoot $dir) | Where-Object Extension -in '.w3x','.w3m')
  if($active.Count -ne 1 -or $active[0].Name -ne $v.map -or (Get-FileHash -LiteralPath $active[0].FullName).Hash -ne $v.sha256){throw "$dir install mismatch"}
  $history=if($dir -eq $f){"Archive/$f"}else{"Tests/$f/Test Archives"}
  $saved=@(Get-ChildItem -LiteralPath (Join-Path $MapsRoot $history) -Recurse -File -Filter $v.previous | Where-Object {(Get-FileHash -LiteralPath $_.FullName).Hash -eq $v.previous_sha256})
  if(!$saved.Count){throw "$history predecessor missing"}
  Write-Output "$dir verified, previous map preserved."
 }
}

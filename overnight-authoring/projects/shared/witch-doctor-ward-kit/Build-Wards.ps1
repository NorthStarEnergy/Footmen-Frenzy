[CmdletBinding()]
param([Parameter(Mandatory)][string]$Python,[Parameter(Mandatory)][string]$Donor,[switch]$Install)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$maps=Join-Path $env:USERPROFILE 'Documents/Warcraft III/Maps'
$ready=@()
foreach($k in '799x','solo','ffa'){
 $family=@{'799x'='799X';solo='Solo Foots';ffa='FFA Foots'}[$k]
 $prev=if($k -eq '799x'){'799X Hero Balance Set 5.w3x'}else{"$family Hero Balance Parity.w3x"}
 $parent=Join-Path $maps "Tests/$family/$prev"
 $out=Join-Path $root "build/witch-doctor-ward-kit/$k/$family Witch Doctor Ward Kit.w3x"
 if(!$Install){& $Python (Join-Path $PSScriptRoot 'ward.py') $k $parent $Donor; if($LASTEXITCODE){throw "Build failed for $k"}}
 & $Python (Join-Path $PSScriptRoot 'ward.py') $k $parent $Donor --verify
 if($LASTEXITCODE){throw "Packed check failed for $k"}
 $r=Get-Content -LiteralPath ([IO.Path]::ChangeExtension($out,'verification.json')) -Raw | ConvertFrom-Json
 foreach($dir in "Tests/$family",$family){
  $files=@(Get-ChildItem -File -LiteralPath (Join-Path $maps $dir) | Where-Object Extension -in '.w3x','.w3m')
  if($files.Count -ne 1 -or $files[0].Name -ne $prev -or (Get-FileHash -LiteralPath $files[0].FullName).Hash -ne $r.previous_sha256){throw "Unexpected current map in $dir"}
 }
 if(!$r.compiled){throw 'Compile check missing'}
 $ready+=@{family=$family;output=$out;report=$r}
}
if(!$Install){return}
foreach($row in $ready){
 $f=$row.family;$r=$row.report
 & (Join-Path $root 'tools/Install-Wc3Map.ps1') -Source $row.output -Channel Tests -MapType $f -MapsRoot $maps
 foreach($dir in "Tests/$f",$f){
  $files=@(Get-ChildItem -File -LiteralPath (Join-Path $maps $dir) | Where-Object Extension -in '.w3x','.w3m')
  if($files.Count -ne 1 -or $files[0].Name -ne $r.map -or (Get-FileHash -LiteralPath $files[0].FullName).Hash -ne $r.sha256){throw "$dir hash mismatch"}
  $history=if($dir -eq $f){"Archive/$f"}else{"Tests/$f/Test Archives"}
  $saved=@(Get-ChildItem -LiteralPath (Join-Path $maps $history) -Recurse -File -Filter $r.previous | Where-Object {(Get-FileHash -LiteralPath $_.FullName).Hash -eq $r.previous_sha256})
  if(!$saved.Count){throw "Missing predecessor in $history"}
  Write-Output "$dir verified, previous build preserved."
 }
}

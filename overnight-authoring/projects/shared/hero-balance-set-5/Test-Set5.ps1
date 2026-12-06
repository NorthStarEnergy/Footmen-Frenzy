[CmdletBinding()]
param([Parameter(Mandatory)][string]$Python,[switch]$Install)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$maps=Join-Path $env:USERPROFILE 'Documents/Warcraft III/Maps'
$inputs=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'inputs.json') -Raw | ConvertFrom-Json
$families=[ordered]@{'799x'='799X';solo='Solo Foots';ffa='FFA Foots'}
$ready=@()
foreach($key in $families.Keys) {
    $inputMap=$inputs.$key
    $family=$families[$key]
    foreach($dir in @("Tests/$family",$family)){
        $old=@(Get-ChildItem -LiteralPath (Join-Path $maps $dir) -File | Where-Object Extension -in '.w3x','.w3m')
        if($old.Count -ne 1 -or $old[0].Name -ne $inputMap.input -or (Get-FileHash -LiteralPath $old[0].FullName).Hash -ne $inputMap.sha256){throw "Unexpected current map in $dir. No delivery started."}
    }
    $previous=Join-Path $maps "Tests/$family/$($inputMap.input)"
    if(!$Install){
        & $Python (Join-Path $PSScriptRoot 'build.py') $key $previous
        if($LASTEXITCODE){throw "Build failed for $key"}
    }
    & $Python (Join-Path $PSScriptRoot 'verify.py') $key $previous
    if($LASTEXITCODE){throw "Packed gameplay checks failed for $key"}
    $source=Join-Path $root "build/hero-balance-set-5/$key/$($inputMap.title).w3x"
    $report=Get-Content -LiteralPath ([IO.Path]::ChangeExtension($source,'verification.json')) -Raw | ConvertFrom-Json
    if(!$report.compiled -or !$report.roundtrip -or $report.previous_sha256 -ne $inputMap.sha256 -or $report.sha256 -ne (Get-FileHash -LiteralPath $source).Hash){throw "Invalid validation report for $key"}
    $ready+=@{family=$family; source=$source; report=$report}
}
if(!$Install){return}
foreach($row in $ready){
    $family=$row.family; $report=$row.report
    & (Join-Path $root 'tools/Install-Wc3Map.ps1') -Source $row.source -Channel Tests -MapType $family -MapsRoot $maps
    foreach($dir in @("Tests/$family",$family)){
        $active=@(Get-ChildItem -LiteralPath (Join-Path $maps $dir) -File | Where-Object Extension -in '.w3x','.w3m')
        if($active.Count -ne 1 -or $active[0].Name -ne $report.map -or (Get-FileHash -LiteralPath $active[0].FullName).Hash -ne $report.sha256){throw "Installed map mismatch in $dir"}
        $history=if($dir -eq $family){"Archive/$family"}else{"Tests/$family/Test Archives"}
        $saved=@(Get-ChildItem -LiteralPath (Join-Path $maps $history) -Recurse -File -Filter $report.previous | Where-Object {(Get-FileHash -LiteralPath $_.FullName).Hash -eq $report.previous_sha256})
        if(!$saved.Count){throw "Previous map archive mismatch in $history"}
        Write-Output "$dir verified. Archived $($report.previous) with its original checksum."
    }
}

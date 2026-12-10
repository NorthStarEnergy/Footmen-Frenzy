[CmdletBinding(SupportsShouldProcess,DefaultParameterSetName='Install')]
param(
 [Parameter(Mandatory,ParameterSetName='Install')][ValidateScript({Test-Path -LiteralPath $_ -PathType Leaf})][string]$Source,
 [Parameter(Mandatory,ParameterSetName='Install')][ValidateSet('Foots','Tests','Main')][string]$Channel,
 [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9 _-]*$')][string]$MapType,
 [Parameter(Mandatory,ParameterSetName='Resolve')][switch]$ResolveSlots,
 [ValidateSet('Shared Balance','League')][string]$TestTrack,
 [string]$MapsRoot=(Join-Path $env:USERPROFILE 'Documents\Warcraft III\Maps')
)
$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath($MapsRoot)
# Default to the project's own map if a family also has a league test slot.
function Get-Wc3MapSlots {
 param([string]$MapsRoot,[string]$MapType,[string]$TestTrack)
 $familyTests=Join-Path $MapsRoot "Tests\$MapType"
 $main=Join-Path $MapsRoot $MapType
 $archive=Join-Path $MapsRoot "Archive\$MapType"
 if($TestTrack -and ($MapType -notin @('799X','Solo Foots') -or $TestTrack -notin @('Shared Balance','League'))){throw 'Unknown map family or test track'}
 if(-not $TestTrack -and $MapType -in @('799X','Solo Foots') -and (Test-Path -LiteralPath (Join-Path $familyTests 'Shared Balance') -PathType Container)){$TestTrack='Shared Balance'}
 $tests=if($TestTrack){Join-Path $familyTests $TestTrack}else{$familyTests}
 if($TestTrack -eq 'League'){$main=Join-Path $main 'League';$archive=Join-Path $archive 'League'}
 [pscustomobject]@{Tests=$tests;Main=$main;MainArchive=$archive;Track=$TestTrack}
}
if($Channel -eq 'Foots' -and $TestTrack){throw 'Test tracks do not apply to live deployments'}
$slots=Get-Wc3MapSlots $root $MapType $TestTrack
if($ResolveSlots){return $slots}
$sourcePath=(Resolve-Path -LiteralPath $Source).Path
if([IO.Path]::GetExtension($sourcePath) -notin @('.w3x','.w3m')){throw 'Source must be a Warcraft map'}
$destination=switch($Channel){'Tests'{$slots.Tests};'Main'{$slots.Main};'Foots'{Join-Path $root "Foots\$MapType"}}
$archive=if($Channel -eq 'Tests'){
 Join-Path $destination 'Test Archives'
}elseif($Channel -eq 'Main' -and $MapType -eq 'WC3 Poker'){
 Join-Path $destination 'Archive'
}elseif($Channel -eq 'Main'){
 $slots.MainArchive
}else{
 Join-Path $root "Archive\Foots\$MapType"
}
$installerPath=$PSCommandPath
function Sync-MainMap {
 if($Channel -eq 'Main'){return}
 $mainDirectory=$slots.Main
 $newest=Get-ChildItem -LiteralPath $mainDirectory -File -ErrorAction SilentlyContinue|Where-Object Extension -in @('.w3x','.w3m')|Sort-Object LastWriteTimeUtc -Descending|Select-Object -First 1
 if($Channel -eq 'Tests' -or -not $newest -or (Get-Item -LiteralPath $sourcePath).LastWriteTimeUtc -ge $newest.LastWriteTimeUtc){
  $trackArgs=@{}; if($slots.Track -and $Channel -eq 'Tests'){$trackArgs.TestTrack=$slots.Track}
  & $installerPath @trackArgs -Source $sourcePath -Channel Main -MapType $MapType -MapsRoot $root -WhatIf:$WhatIfPreference
 }
}
foreach($p in @($destination,$archive)){if(-not ([IO.Path]::GetFullPath($p)).StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Invalid destination'}}
$target=Join-Path $destination ([IO.Path]::GetFileName($sourcePath))
$sourceHash=(Get-FileHash -LiteralPath $sourcePath -Algorithm SHA256).Hash
if((Test-Path -LiteralPath $target) -and (Get-FileHash -LiteralPath $target).Hash -eq $sourceHash){
 $extras=@(Get-ChildItem -LiteralPath $destination -File|Where-Object { $_.Extension -in @('.w3x','.w3m') -and $_.FullName -ne $target })
 if($extras.Count -and $PSCmdlet.ShouldProcess($destination,'Archive extra active maps; keep the selected current map')){
  $history=Join-Path $archive ((Get-Date -Format 'yyyy-MM-dd_HHmmss')+'_'+[guid]::NewGuid().ToString('N').Substring(0,8))
  New-Item -ItemType Directory -Force -Path $history|Out-Null
  foreach($file in $extras){Move-Item -LiteralPath $file.FullName -Destination (Join-Path $history $file.Name)}
 }
 Write-Output "Already installed: $target";Sync-MainMap;return
}
if(-not $PSCmdlet.ShouldProcess($target,'Install map and archive previous active versions')){return}
New-Item -ItemType Directory -Force -Path $destination|Out-Null
New-Item -ItemType Directory -Force -Path $archive|Out-Null
# Stage outside Maps so an incomplete copy cannot be scanned by Warcraft.
$stageDir=Join-Path (Split-Path -Parent $root) 'Map Install Staging'
New-Item -ItemType Directory -Force -Path $stageDir|Out-Null
$stage=Join-Path $stageDir ([guid]::NewGuid().ToString()+'.pending')
Copy-Item -LiteralPath $sourcePath -Destination $stage
if((Get-FileHash -LiteralPath $stage).Hash -ne $sourceHash){throw 'Staging checksum mismatch; existing maps untouched'}
$existing=@(Get-ChildItem -LiteralPath $destination -File|Where-Object Extension -in @('.w3x','.w3m'))
$history=Join-Path $archive ((Get-Date -Format 'yyyy-MM-dd_HHmmss')+'_'+[guid]::NewGuid().ToString('N').Substring(0,8))
if($existing.Count){New-Item -ItemType Directory -Force -Path $history|Out-Null}
foreach($file in $existing){
 $resolved=[IO.Path]::GetFullPath($file.FullName)
 if(-not $resolved.StartsWith($destination+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Archive source outside selected map type'}
 Move-Item -LiteralPath $resolved -Destination (Join-Path $history $file.Name)
}
Move-Item -LiteralPath $stage -Destination $target
if((Get-FileHash -LiteralPath $target).Hash -ne $sourceHash){throw 'Installed checksum mismatch'}
[pscustomobject]@{Installed=$target;SHA256=$sourceHash;PreviousVersionsArchived=$existing.Count;Archive=$history}
Sync-MainMap

[CmdletBinding()]
param(
 [Parameter(Mandatory)][ValidateSet('799x','solo','ffa','poker')][string]$Project,
 [Parameter(Mandatory)][string]$Name,
 [string]$Python='python',
 [string]$MapsRoot=(Join-Path $env:USERPROFILE 'Documents\Warcraft III\Maps'),
 [string]$ChangeNote
)
$ErrorActionPreference='Stop'
& $Python (Join-Path $PSScriptRoot 'tools\build_map.py') $Project --name $Name
if($LASTEXITCODE -ne 0){throw 'Map build or verification failed; nothing installed'}
$meta=Get-Content -LiteralPath (Join-Path $PSScriptRoot "projects\$Project\project.json") -Raw|ConvertFrom-Json
$source=Join-Path $PSScriptRoot "build\$Project\$Name"
& (Join-Path $PSScriptRoot 'tools\Install-Wc3Map.ps1') -Source $source -Channel Tests -MapType $meta.map_type -MapsRoot $MapsRoot
$hash=(Get-FileHash -LiteralPath $source).Hash
$slots=& (Join-Path $PSScriptRoot 'tools/Install-Wc3Map.ps1') -ResolveSlots -MapsRoot $MapsRoot -MapType $meta.map_type
foreach($directory in @($slots.Tests,$slots.Main)){
 $maps=@(Get-ChildItem -LiteralPath $directory -File|Where-Object Extension -in @('.w3x','.w3m'))
 if($maps.Count -ne 1 -or $maps[0].Name -ne $Name -or (Get-FileHash -LiteralPath $maps[0].FullName).Hash -ne $hash){throw "Delivery verification failed: $directory"}
}
if($Project -in @('799x','solo','ffa')){
 $arguments=@('--project',$Project,'--name',$Name)
 if($ChangeNote){$arguments+=@('--note',$ChangeNote)}
 & $Python (Join-Path $PSScriptRoot 'tools/iteration_backup.py') @arguments
 if($LASTEXITCODE -ne 0){throw 'Map installed. Iteration backup incomplete. Check the error and run tools/iteration_backup.py --retry for queued transfers.'}
}
"Built, verified, and installed $Name for $($meta.map_type)."

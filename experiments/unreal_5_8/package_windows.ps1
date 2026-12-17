param([string]$EngineRoot='C:\Program Files\Epic Games\UE_5.8')
$ErrorActionPreference='Stop'
$labProject=Join-Path $PSScriptRoot 'Unreal\SoffumbergoLab.uproject'
$labArchive=Join-Path $PSScriptRoot 'private\windows_build'
$labUat=Join-Path $EngineRoot 'Engine\Build\BatchFiles\RunUAT.bat'
$labVersion=Get-Content -LiteralPath (Join-Path $EngineRoot 'Engine\Build\Build.version') -Raw | ConvertFrom-Json
if($labVersion.MajorVersion -ne 5 -or $labVersion.MinorVersion -ne 8){throw 'Expected Unreal 5.8.'}
New-Item -ItemType Directory -Path $labArchive -Force | Out-Null
$labArguments=@('BuildCookRun',"-project=$labProject",'-noP4','-platform=Win64',
 '-target=SoffumbergoLab','-clientconfig=Development','-build','-cook','-stage','-pak',
 '-archive',"-archivedirectory=$labArchive",'-unattended','-utf8output','-nocompileeditor','-nodebuginfo','-map=/Game/Maps/Lab')
$labTimer=[Diagnostics.Stopwatch]::StartNew()
& $labUat @labArguments
$labExit=$LASTEXITCODE
$labTimer.Stop()
$labExecutables=@(Get-ChildItem -LiteralPath $labArchive -Recurse -Filter 'SoffumbergoLab.exe' -File | ForEach-Object {$_.FullName})
$labResult=@{exit_code=$labExit;process_wall_s=$labTimer.Elapsed.TotalSeconds;
 command=@($labUat)+$labArguments;executables=$labExecutables;local_only=$true;
 scope='Windows Development package; executable presence is not a successful runtime test'}
$labResult | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'results\windows_packaging.json') -Encoding utf8
if($labExit -ne 0 -or $labExecutables.Count -eq 0){throw "Windows packaging did not complete ($labExit)"}
$labWindowsRoot=Split-Path -Parent ($labExecutables | Sort-Object Length | Select-Object -First 1)
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'parameters') -Destination $labWindowsRoot -Recurse -Force
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'profiles.json') -Destination (Join-Path $labWindowsRoot 'profiles.json') -Force
Write-Output "Windows package created locally: $labWindowsRoot"

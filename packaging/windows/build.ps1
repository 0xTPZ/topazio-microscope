[CmdletBinding()]
param(
    [string]$Python = 'python',
    [string]$OutputRoot = '',
    [string]$PayloadDir = ''
)

$ErrorActionPreference = 'Stop'
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if (-not $OutputRoot) { $OutputRoot = Join-Path $RepoRoot 'artifacts\windows' }
$OutputRoot = [IO.Path]::GetFullPath($OutputRoot)
$BuildRoot = Join-Path $OutputRoot 'build'
$PackageRoot = Join-Path $OutputRoot 'TopazioMicroscope'
$AppName = 'TopazioMicroscopeUIPolishWindowed'
$InstallerName = 'TopazioMicroscopeSetupShortcutSafe'

function Invoke-Python([string[]]$Arguments) {
    & $Python @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Python/PyInstaller falhou com código $LASTEXITCODE" }
}

New-Item -ItemType Directory -Force -Path $OutputRoot, $BuildRoot | Out-Null
if (Test-Path -LiteralPath $PackageRoot) { Remove-Item -LiteralPath $PackageRoot -Recurse -Force }
New-Item -ItemType Directory -Force -Path (Join-Path $PackageRoot 'payload'), (Join-Path $PackageRoot 'notices') | Out-Null

if ($PayloadDir) {
    $AppPayload = (Resolve-Path $PayloadDir).Path
    if (-not (Test-Path -LiteralPath (Join-Path $AppPayload "$AppName.exe"))) {
        throw "Payload informado não contém $AppName.exe"
    }
} else {
    $AppDist = Join-Path $BuildRoot 'app-dist'
    Invoke-Python @(
        '-m', 'PyInstaller', '--noconfirm', '--clean', '--windowed',
        '--name', $AppName, '--icon', (Join-Path $RepoRoot 'assets\topazio-microscope.ico'),
        '--add-data', ((Join-Path $RepoRoot 'assets') + ';assets'),
        '--paths', $RepoRoot, '--distpath', $AppDist,
        '--workpath', (Join-Path $BuildRoot 'app-work'),
        '--specpath', (Join-Path $BuildRoot 'app-spec'),
        (Join-Path $RepoRoot 'run_app.py')
    )
    $AppPayload = Join-Path $AppDist $AppName
}

Copy-Item -LiteralPath $AppPayload -Destination (Join-Path $PackageRoot 'payload') -Recurse
Copy-Item -LiteralPath (Join-Path $RepoRoot 'LICENSE') -Destination $PackageRoot
Copy-Item -LiteralPath (Join-Path $RepoRoot 'README.md') -Destination $PackageRoot
Copy-Item -LiteralPath (Join-Path $RepoRoot 'docs\distribution-licenses.md') -Destination (Join-Path $PackageRoot 'DISTRIBUTION-LICENSES.md')
Get-ChildItem -LiteralPath (Join-Path $RepoRoot 'packaging\windows\notices') -File | Copy-Item -Destination (Join-Path $PackageRoot 'notices')

$InstallerDist = Join-Path $BuildRoot 'installer-dist'
$InstallerAssets = Join-Path $RepoRoot 'packaging\windows\assets'
Invoke-Python @(
    '-m', 'PyInstaller', '--noconfirm', '--clean', '--windowed',
    '--name', $InstallerName, '--icon', (Join-Path $InstallerAssets 'topazio-microscope.ico'),
    '--add-data', ($InstallerAssets + ';assets'),
    '--paths', (Join-Path $RepoRoot 'packaging\windows'),
    '--distpath', $InstallerDist, '--workpath', (Join-Path $BuildRoot 'installer-work'),
    '--specpath', (Join-Path $BuildRoot 'installer-spec'),
    (Join-Path $RepoRoot 'packaging\windows\installer_app.py')
)
$BuiltInstaller = Join-Path $InstallerDist $InstallerName
Copy-Item -LiteralPath (Join-Path $BuiltInstaller "$InstallerName.exe") -Destination $PackageRoot
Copy-Item -LiteralPath (Join-Path $BuiltInstaller '_internal') -Destination $PackageRoot -Recurse

$SetupHash = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $PackageRoot "$InstallerName.exe")).Hash
$PayloadHash = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $PackageRoot "payload\$AppName\$AppName.exe")).Hash
"$SetupHash  $InstallerName.exe`n$PayloadHash  payload\$AppName\$AppName.exe" | Set-Content -LiteralPath (Join-Path $PackageRoot 'SHA256SUMS.txt') -Encoding UTF8
$Commit = (& git -C $RepoRoot rev-parse --short HEAD).Trim()
$Zip = Join-Path $OutputRoot "TopazioMicroscopeSetup-$Commit.zip"
if (Test-Path -LiteralPath $Zip) { Remove-Item -LiteralPath $Zip -Force }
Compress-Archive -Path (Join-Path $PackageRoot '*') -DestinationPath $Zip -CompressionLevel Optimal
Write-Output "Package: $PackageRoot"
Write-Output "ZIP: $Zip"
Write-Output "Installer SHA-256: $SetupHash"
Write-Output "Payload SHA-256: $PayloadHash"

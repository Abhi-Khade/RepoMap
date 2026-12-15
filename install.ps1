# RepoMap user-level installer for Windows PowerShell
$ErrorActionPreference = 'Stop'
$source = Split-Path -Parent $MyInvocation.MyCommand.Path
$destination = Join-Path $env:LOCALAPPDATA 'RepoMap'
$bin = Join-Path $destination 'bin'
New-Item -ItemType Directory -Force -Path $destination, $bin | Out-Null
foreach ($file in @('repomap.py', 'universal.py', 'index.html')) {
    Copy-Item -LiteralPath (Join-Path $source $file) -Destination $destination -Force
}
$cmd = @'
@echo off
where py >nul 2>&1
if not errorlevel 1 (
  py -3 "%LOCALAPPDATA%\RepoMap\repomap.py" %*
) else (
  python "%LOCALAPPDATA%\RepoMap\repomap.py" %*
)
'@
Set-Content -LiteralPath (Join-Path $bin 'repomap.cmd') -Value $cmd -Encoding Ascii
$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
$paths = @($userPath -split ';' | Where-Object { $_ })
if ($paths -notcontains $bin) {
    [Environment]::SetEnvironmentVariable('Path', (($paths + $bin) -join ';'), 'User')
}
Write-Host 'RepoMap installed for the current user.'
Write-Host 'Reopen your terminal and run: repomap'

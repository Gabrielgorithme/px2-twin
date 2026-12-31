# Start a run: SolidWorks up, the Winder FE runner, then the orchestrator. Coordinator tool (Run 3, 12-08); see README.md.
# Start it detached so it outlives the terminal:
#   Start-Process powershell -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\PX2work\main\run2\coord\start_run.ps1','-Workers','3','-Log','run3.log' -WindowStyle Minimized
# Then, separately: the dashboard, the twin server, and the coordinator's run watch (README.md).
param([int]$Workers = 3, [string]$Log = 'run3.log')
$ErrorActionPreference = 'Continue'
. (Join-Path $PSScriptRoot 'hold_parent.ps1')
$held = Hold-Parent       # first of all: the shell that started this one may end any moment
Remove-Item Env:GIT_CONFIG_PARAMETERS -ErrorAction SilentlyContinue
$py = 'C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe'
$own = Join-Path $env:USERPROFILE '.local\bin'       # where Anthropic's installer puts claude (not on every PC's PATH)
if (-not (Get-Command claude -ErrorAction SilentlyContinue) -and (Test-Path "$own\claude.exe")) { $env:Path = "$own;$env:Path" }
$swExe = 'C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS (2)\SLDWORKS.exe'      # 2027, beside 2025 (Gabriel, 12-31)
if (-not (Test-Path $swExe)) {      # a PC that never had 2025: its own path, as run2/machine.py solidworks_exe
    try { $swExe = (Get-Content 'C:\PX2work\local.json' -Raw | ConvertFrom-Json).solidworks_exe } catch {}
}
$log = Join-Path 'C:\PX2work\run2_state' $Log
function Write-Log($m) { $line = (Get-Date -Format 's') + ' ' + $m; Add-Content -Path $log -Value $line -Encoding UTF8 }

# Only a python process actually running `run2.py run` counts: a shell whose command line merely contains that
# text (the coordinator's own Bash call, a grep) must not block the start.
if (Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^python' -and $_.CommandLine -match 'run2\.py"?\s+run\b' -and
        $_.CommandLine -notmatch 'run2_selftest_' }) {      # the selftest's toy runs in Temp are not the run (12-30)
    Write-Log 'a run is already alive: nothing started'
    exit 1
}
Remove-Item 'C:\PX2work\run2_state\STOP_NOW' -ErrorAction SilentlyContinue

if (-not (Get-Process SLDWORKS -ErrorAction SilentlyContinue)) {
    Write-Log 'starting SolidWorks'
    Start-Process $swExe
    Start-Sleep -Seconds 180
}

# Winder runner: serializes the FE solves of every worker (one ccx job at a time on Winder). Its queue files are
# also what tells the run that a session waiting on a solve is busy, not stalled (busy_globs).
$alive = 'C:\PX2work\fe_cache\_winder_queue\runner_alive.json'
$fresh = $false
if (Test-Path $alive) {
    try { $fresh = (([DateTimeOffset]::UtcNow.ToUnixTimeSeconds()) - [double]((Get-Content $alive -Raw | ConvertFrom-Json).t)) -lt 20 } catch {}
}
if (-not $fresh) {
    Write-Log 'starting the Winder FE runner'
    Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\PX2work\main\run2\coord\keep_runner.ps1'
    Start-Sleep -Seconds 8
}

Set-Location 'C:\PX2work\main'
Write-Log $held
Write-Log "starting the run: --cad --workers $Workers --skip-preflight --stay"
& $py 'run2\run2.py' run --cad --workers $Workers --skip-preflight --stay *>> $log
Write-Log ('run exited with code ' + $LASTEXITCODE)

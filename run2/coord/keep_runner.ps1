# Keeps the FE solve runner (winder_runner.py) alive: starts it, logs its exit code and last error lines, starts it again.
# Why: it died twice on 12-12 (16:30 and 22:30) with nothing in its log. Coordinator tool; see README.md.
# Start it detached and hidden, so that closing a console window cannot end it:
#   Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\PX2work\main\run2\coord\keep_runner.ps1'
# To stop it for good: create run2_state\STOP_RUNNER, then stop the runner's own pid (runner_alive.json).
$ErrorActionPreference = 'Continue'
$py = 'C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe'
$script = 'C:\PX2work\main\run2\coord\winder_runner.py'
$state = 'C:\PX2work\run2_state'
$log = Join-Path $state 'winder_keeper.log'
$err = Join-Path $state 'winder_runner.err.log'
$stop = Join-Path $state 'STOP_RUNNER'
function Write-Log($m) { Add-Content -Path $log -Value ((Get-Date -Format 's') + ' ' + $m) -Encoding UTF8 }
$mutex = New-Object System.Threading.Mutex($false, 'px2_keep_runner')
if (-not $mutex.WaitOne(0)) { Write-Log 'a keeper is already running: nothing started'; exit 0 }
Write-Log "keeper started (pid $PID)"
while (-not (Test-Path $stop)) {
    $t0 = Get-Date
    $p = Start-Process $py -ArgumentList '-I', $script -WindowStyle Hidden -RedirectStandardError $err -PassThru
    $null = $p.Handle   # keeps the exit code readable after the process ends
    Write-Log "runner started (pid $($p.Id))"
    $p.WaitForExit()
    $tail = (Get-Content $err -Tail 5 -ErrorAction SilentlyContinue) -join ' | '
    Write-Log ("runner ended: exit code {0} after {1:n0} min; stderr: {2}" -f $p.ExitCode, ((Get-Date) - $t0).TotalMinutes, $tail)
    Start-Sleep -Seconds 25   # longer than the 20 s in which a new runner takes the old heartbeat for a live one
}
Write-Log 'STOP_RUNNER found: keeper ends'

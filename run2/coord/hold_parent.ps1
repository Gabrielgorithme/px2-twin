# Keeps the number (pid) of the program that started this one from being given to another program, for as long as this
# one runs. Dot-sourced by start_run.ps1.
# Why: Git Bash ends a command (`kill`, `timeout N` running out, a stopped task) by killing its whole tree, found by
# parent number alone. The shell that starts a run ends at once; when Windows gave its number to a process below such a
# command, the run and all its sessions counted as that command's children (very likely the 12-23 08:48 death: exit code
# 143 everywhere, a second after an auditor's `timeout 290` had ended). Windows gives no number out again while
# somebody holds a handle on the ended process.
function Hold-Parent {
    try {
        $ppid = (Get-CimInstance Win32_Process -Filter "ProcessId=$PID" -ErrorAction Stop).ParentProcessId
        $script:HeldParent = Get-Process -Id $ppid -ErrorAction Stop
        [void]$script:HeldParent.Handle        # opened here, kept open by the variable
        "parent $ppid held: its number is not given out again while this runs"
    } catch {
        "parent $ppid not held ($($_.Exception.Message)): a Git Bash kill could reach this run through a reused number"
    }
}

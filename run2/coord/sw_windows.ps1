# Lists the visible windows of SolidWorks (to tell a dialog from a hang before force-restarting it; CLAUDE.md 9a).
# Default output (text) is read by run2.py ensure_solidworks (it looks for "[#32770]"): keep its format.
# -Json: one JSON object for sw_watchdog.py: SLDWORKS and SLDEXITAPP processes with pid, responding, CPU seconds,
# main window title (a trailing " *" in the title means an unsaved document) and visible windows (title, class).
# Window titles are read with GetWindowText, which does not send a message to the target process, so it does not block
# on a hung SolidWorks.
param([switch]$Json)
Add-Type @"
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class SwWin {
  delegate bool P(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(P f, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  public static List<string[]> Pairs(uint pid) {
    var r = new List<string[]>();
    EnumWindows((h, l) => { uint o; GetWindowThreadProcessId(h, out o);
      if (o == pid && IsWindowVisible(h)) { var t = new StringBuilder(256); var c = new StringBuilder(256);
        GetWindowText(h, t, 256); GetClassName(h, c, 256); r.Add(new string[] { t.ToString(), c.ToString() }); } return true; }, IntPtr.Zero);
    return r; }
  public static List<string> For(uint pid) {
    var r = new List<string>();
    foreach (var p in Pairs(pid)) { r.Add("'" + p[0] + "' [" + p[1] + "]"); }
    return r; } }
"@
if ($Json) {
  $out = @()
  foreach ($p in @(Get-Process SLDWORKS, SLDEXITAPP -ErrorAction SilentlyContinue)) {
    $cpu = 0.0
    try { $cpu = $p.TotalProcessorTime.TotalSeconds } catch {}
    $wins = @([SwWin]::Pairs([uint32]$p.Id) | ForEach-Object { @{ title = $_[0]; class = $_[1] } })
    $out += @{ name = $p.ProcessName; pid = $p.Id; responding = [bool]$p.Responding; cpu_s = [double]$cpu;
               title = [string]$p.MainWindowTitle; windows = $wins }
  }
  ConvertTo-Json -InputObject @($out) -Compress -Depth 4
  exit 0
}
foreach ($p in Get-Process SLDWORKS -ErrorAction SilentlyContinue) {
  "SLDWORKS {0}: responding {1}" -f $p.Id, $p.Responding
  [SwWin]::For([uint32]$p.Id) | ForEach-Object { "  window: $_" }
}
# A dialog shows as class #32770 (e.g. 'What's Wrong', 'SOLIDWORKS' message box); a hang shows only the main window.

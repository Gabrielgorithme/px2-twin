# Lists the visible windows of SolidWorks (to tell a dialog from a hang before force-restarting it; CLAUDE.md 9a).
Add-Type @"
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class SwWin {
  delegate bool P(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(P f, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  public static List<string> For(uint pid) {
    var r = new List<string>();
    EnumWindows((h, l) => { uint o; GetWindowThreadProcessId(h, out o);
      if (o == pid && IsWindowVisible(h)) { var t = new StringBuilder(256); var c = new StringBuilder(256);
        GetWindowText(h, t, 256); GetClassName(h, c, 256); r.Add("'" + t + "' [" + c + "]"); } return true; }, IntPtr.Zero);
    return r; } }
"@
foreach ($p in Get-Process SLDWORKS -ErrorAction SilentlyContinue) {
  "SLDWORKS {0}: responding {1}" -f $p.Id, $p.Responding
  [SwWin]::For([uint32]$p.Id) | ForEach-Object { "  window: $_" }
}
# A dialog shows as class #32770 (e.g. 'What's Wrong', 'SOLIDWORKS' message box); a hang shows only the main window.

# Drives one running Bleed window by posting messages to it: never moves the real cursor or takes focus.
# drive.ps1 -ProcId 123 -Do "shot:out.png","click:100,200","key:27","text:news","wheel:300,300,-240","size:900,600","wait:500"
param([int]$ProcId, [string[]]$Do)
Add-Type -ReferencedAssemblies System.Drawing @'
using System; using System.Drawing; using System.Runtime.InteropServices; using System.Text;
public static class W {
  delegate bool Cb(IntPtr h, IntPtr l);
  [DllImport("user32")] static extern bool EnumWindows(Cb c, IntPtr l);
  [DllImport("user32")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [DllImport("user32")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32")] static extern bool GetWindowRect(IntPtr h, out R r);
  [DllImport("user32")] static extern bool GetClientRect(IntPtr h, out R r);
  [DllImport("user32")] public static extern bool ClientToScreen(IntPtr h, ref P p);
  [DllImport("user32")] static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
  [DllImport("user32")] public static extern bool PostMessageW(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f);
  [DllImport("user32")] public static extern bool SetProcessDpiAwarenessContext(IntPtr v);
  [DllImport("user32")] public static extern uint GetDpiForWindow(IntPtr h);
  [DllImport("user32")] public static extern bool GetCursorPos(out P p);
  public struct R { public int l, t, r, b; } public struct P { public int x, y; }
  public static IntPtr Find(int pid) { IntPtr f = IntPtr.Zero; long best = 0; EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); R r; if (p == pid && IsWindowVisible(h) && GetWindowRect(h, out r)) { long a = (long)(r.r - r.l) * (r.b - r.t); if (a > best) { best = a; f = h; } } return true; }, IntPtr.Zero); return f; }
  public static string Shot(IntPtr h, string path) { R r; GetWindowRect(h, out r); int w = r.r - r.l, t = r.b - r.t; using (var b = new Bitmap(w, t)) { using (var g = Graphics.FromImage(b)) { var dc = g.GetHdc(); PrintWindow(h, dc, 2); g.ReleaseHdc(dc); } b.Save(path); } return w + "x" + t; }
}
'@
[void][W]::SetProcessDpiAwarenessContext([IntPtr](-4))
$h = [W]::Find($ProcId); if ($h -eq [IntPtr]::Zero) { Write-Output "no window"; exit 1 }
$s = [W]::GetDpiForWindow($h) / 96.0
function Pt($x, $y) { [IntPtr]((([int]([double]$y * $s)) -shl 16) -bor (([int]([double]$x * $s)) -band 0xffff)) }
if ($Do.Count -eq 1) { $Do = $Do[0] -split ";" }
foreach ($a in $Do) {
  $k, $v = $a -split ':', 2; $p = "$v" -split ','
  switch ($k) {
    'shot' { Write-Output ("{0} {1} scale {2}" -f $v, [W]::Shot($h, $v), $s) }
    'wait' { Start-Sleep -Milliseconds ([int]$v) }
    'move' { [void][W]::PostMessageW($h, 0x200, [IntPtr]0, (Pt $p[0] $p[1])) }
    'click' { $l = Pt $p[0] $p[1]; [void][W]::PostMessageW($h, 0x200, [IntPtr]0, $l); Start-Sleep -Milliseconds 30; [void][W]::PostMessageW($h, 0x201, [IntPtr]1, $l); Start-Sleep -Milliseconds 40; [void][W]::PostMessageW($h, 0x202, [IntPtr]0, $l) }
    'rclick' { $l = Pt $p[0] $p[1]; [void][W]::PostMessageW($h, 0x200, [IntPtr]0, $l); [void][W]::PostMessageW($h, 0x204, [IntPtr]2, $l); Start-Sleep -Milliseconds 40; [void][W]::PostMessageW($h, 0x205, [IntPtr]0, $l) }
    'drag' { $l = Pt $p[0] $p[1]; [void][W]::PostMessageW($h, 0x200, [IntPtr]0, $l); [void][W]::PostMessageW($h, 0x201, [IntPtr]1, $l); 1..12 | % { $f = $_ / 12.0; Start-Sleep -Milliseconds 16; [void][W]::PostMessageW($h, 0x200, [IntPtr]1, (Pt ([double]$p[0] + ([double]$p[2] - [double]$p[0]) * $f) ([double]$p[1] + ([double]$p[3] - [double]$p[1]) * $f))) }; [void][W]::PostMessageW($h, 0x202, [IntPtr]0, (Pt $p[2] $p[3])) }
    'wheel' { $q = New-Object W+P; $q.x = [int]([double]$p[0] * $s); $q.y = [int]([double]$p[1] * $s); [void][W]::ClientToScreen($h, [ref]$q); [void][W]::PostMessageW($h, 0x20A, [IntPtr]([int]$p[2] -shl 16), [IntPtr](($q.y -shl 16) -bor ($q.x -band 0xffff))) }
    'key' { [void][W]::PostMessageW($h, 0x100, [IntPtr][int]$v, [IntPtr]1); [void][W]::PostMessageW($h, 0x101, [IntPtr][int]$v, [IntPtr]0xC0000001L) }
    'text' { foreach ($c in $v.ToCharArray()) { [void][W]::PostMessageW($h, 0x102, [IntPtr][int]$c, [IntPtr]1); Start-Sleep -Milliseconds 15 } }
    'size' { [void][W]::SetWindowPos($h, [IntPtr]0, 0, 0, [int]([double]$p[0] * $s), [int]([double]$p[1] * $s), 0x16) }
    # Slides the window under the resting cursor; otherwise Windows reports the pointer as gone at once.
    'under' { if (-not $v) { $p = 640, 400 }; $q = New-Object W+P; [void][W]::GetCursorPos([ref]$q); [void][W]::SetWindowPos($h, [IntPtr]0, ($q.x - [int]([double]$p[0] * $s)), ($q.y - [int]([double]$p[1] * $s)), 0, 0, 0x15) }
    'close' { [void][W]::PostMessageW($h, 0x10, [IntPtr]0, [IntPtr]0) }
  }
}

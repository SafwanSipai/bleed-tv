"""Plays a file with several mpv settings and reports how many frames arrive and arrive on time.
python tools/quality.py <file> [seconds]"""
import ctypes as C, os, sys, time
here = os.path.dirname(os.path.abspath(__file__)); os.add_dll_directory(os.path.join(here, "..", "vendor", "bin"))
m = C.CDLL("libmpv-2.dll"); m.mpv_create.restype = C.c_void_p
for f in ("mpv_set_option_string", "mpv_get_property", "mpv_get_property_string", "mpv_initialize", "mpv_command", "mpv_terminate_destroy"): getattr(m, f).argtypes = None
m.mpv_get_property_string.restype = C.c_void_p
BASE = dict(config="no", osc="no", vo="gpu-next", hwdec="auto-safe", ao="null", geometry="1920x1080+0+0", border="no", input_default_bindings="no", **{"gpu-context": "d3d11", "focus-on": "never", "load-scripts": "no", "osd-level": "0", "loop-file": "inf"})
TRY = {
    "plain": {},
    "sharp": {"scale": "ewa_lanczossharp", "hdr-peak-percentile": "99.995", "hdr-contrast-recovery": "0.30"},
    "sharp+fields": {"scale": "ewa_lanczossharp", "hdr-peak-percentile": "99.995", "hdr-contrast-recovery": "0.30", "deinterlace": "auto"},
    "resample": {"video-sync": "display-resample"},
}
def run(path, extra, secs):
    h = C.c_void_p(m.mpv_create())
    for k, v in {**BASE, **extra}.items():
        if m.mpv_set_option_string(h, k.replace("_", "-").encode(), v.encode()) < 0: print("  refused", k, v)
    m.mpv_initialize(h); a = (C.c_char_p * 3)(b"loadfile", path.encode(), None); m.mpv_command(h, a)
    def s(n):
        p = m.mpv_get_property_string(h, n.encode()); return C.cast(p, C.c_char_p).value.decode() if p else "-"
    time.sleep(2.5); names = ["frame-drop-count", "decoder-frame-drop-count", "mistimed-frame-count", "vo-delayed-frame-count"]
    before = [s(n) for n in names]; time.sleep(secs)
    d = [int(y) - int(x) if x != "-" and y != "-" else "-" for x, y in zip(before, [s(n) for n in names])]
    r = f"{s('width')}x{s('height')} shown {s('osd-width')}x{s('osd-height')} fps {float(s('estimated-vf-fps') if s('estimated-vf-fps') != '-' else 0):.1f} screen {s('estimated-display-fps')[:6]} {s('hwdec-current')} | dropped {d[0]} decoder {d[1]} mistimed {d[2]} late {d[3]} jitter {s('vsync-jitter')[:6]}"
    m.mpv_terminate_destroy(h); return r
if __name__ == "__main__":
    for name, o in TRY.items(): print(f"{name:24}", run(sys.argv[1], o, float(sys.argv[2]) if len(sys.argv) > 2 else 5), flush=True)

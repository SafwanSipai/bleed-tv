"""A pretend IPTV provider on 127.0.0.1 for testing Bleed: playlist, Xtream panel, guide, streams, artwork.
python tools/mock.py [port] [channels]    media comes from build/media (a.ts, b.ts, v.mkv, live/)"""
import gzip, io, json, os, sys, time, random, re, colorsys
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from PIL import Image, ImageDraw, ImageFont
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
BIG = int(sys.argv[2]) if len(sys.argv) > 2 else 50000
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "media")
B = f"http://127.0.0.1:{PORT}"
GROUPS = {
 "News": ["Harbour News", "Meridian 24", "Civic One", "The Bulletin", "Northline", "World Desk", "City Report", "Ledger Business"],
 "Sport": ["Touchline 1", "Touchline 2", "Paddock", "Grandstand", "Baseline", "Summit Sport", "Velo TV", "Ringside"],
 "Film": ["Reel One", "Reel Noir", "Matinee", "Late Picture", "Frame House", "Silver Screen Classics"],
 "Documentary": ["Field Notes", "Deep Water", "Longitude", "Archive", "Terra", "Workshop"],
 "Children": ["Puddle", "Tin Robot", "Hedgerow", "Moonboat"],
 "Music": ["Vinyl", "Loud", "Night Bus", "Chorale"],
}
CH = [(g, n, i) for i, (g, n) in enumerate((g, n) for g, ns in GROUPS.items() for n in ns)]
SHOWS = ["Morning Edition", "The Long Table", "Coastline", "Midday Report", "A House in Porto", "Second Half", "The Repair Shop on Mill Lane", "Quiz Hour", "Field Recordings", "Night Ferry", "The Understudy", "Open Country", "Late Review", "Weather and Tides"]
MOVIES = ["Night Ferry", "The Understudy", "Salt Road", "Paper Lanterns", "A Winter Loan", "Copperhead Lane", "The Cartographer", "Blue Hour", "Second Harvest", "Glasshouse", "The Last Tram", "Low Tide", "Marrow", "Sunday Drivers", "Kestrel", "An Honest Ghost", "The Orchard Keeper", "Signal Hill", "Tin Roof", "Halfway House", "Loose Change", "The Quiet Mile", "Ember", "Small Hours"]
SERIES = ["Harbour Lights", "The Annex", "Fault Lines", "Mill Lane", "North by Night", "Understory", "The Ledger", "Wren"]
hits = {}
def playlist(n):
    out = [f'#EXTM3U x-tvg-url="{B}/guide.xml.gz"']
    for g, name, i in CH:
        url = f"{B}/hls/{i}/index.m3u8" if i % 2 == 0 else f"{B}/ts/{i}.ts"
        if name == "Ringside": url = f"{B}/dead/x.ts"
        if name == "Velo TV": url = f"{B}/flaky/{i}.ts"
        out.append(f'#EXTINF:-1 tvg-id="c{i}" tvg-chno="{i+1}" tvg-logo="{B}/logo/{i}.png" group-title="{g}" catchup="default" catchup-days="3" catchup-source="{B}/replay/{i}/{{utc}}/{{utcend}}.mkv",{name}\n{url}')
    r = random.Random(4)
    for k in range(len(CH), n):
        g = f"Region {k % 180:03d}"; i = k
        out.append(f'#EXTINF:-1 tvg-id="x{i % 4000}" tvg-logo="{B}/logo/{i}.png" group-title="{g}",{r.choice(SHOWS)} {i}\n{B}/ts/{i}.ts')
    for i, m in enumerate(MOVIES): out.append(f'#EXTINF:-1 tvg-logo="{B}/poster/{i}.png" group-title="Films",{m} ({1990 + i})\n{B}/movie/demo/demo/{i}.mkv')
    for i, m in enumerate(SERIES):
        for e in range(1, 7): out.append(f'#EXTINF:-1 tvg-logo="{B}/poster/{i+40}.png" group-title="Drama",{m} S01E{e:02d}\n{B}/series/demo/demo/{i*10+e}.mkv')
    return "\n".join(out).encode()
def guide(ids):
    now = int(time.time()); base = now - now % 86400 - 86400
    f = lambda t: time.strftime("%Y%m%d%H%M%S +0000", time.gmtime(t))
    out = ['<?xml version="1.0"?><tv>']
    for c, n in ids: out.append(f'<channel id="{c}"><display-name>{n}</display-name></channel>')
    for k, (c, n) in enumerate(ids):
        r = random.Random(k); t = base
        while t < base + 3 * 86400:
            d = r.choice([30, 30, 45, 60, 60, 90, 120]) * 60; s = r.choice(SHOWS)
            out.append(f'<programme start="{f(t)}" stop="{f(t+d)}" channel="{c}"><title>{s}</title><desc>Tonight on {n}: {s.lower()}, with guests and a look at what changed since last week.</desc></programme>'); t += d
    out.append("</tv>"); return "".join(out).encode()
def art(i, w, h, text):
    r = random.Random(i); hue = r.random()
    c = lambda l, s=.5: tuple(int(255 * x) for x in colorsys.hls_to_rgb(hue, l, s))
    im = Image.new("RGBA", (w, h), c(.2)); d = ImageDraw.Draw(im)
    for k in range(5):
        x, y, q = r.randrange(w), r.randrange(h), r.randrange(w // 4, w); d.ellipse((x - q, y - q, x + q, y + q), fill=c(.22 + .09 * k, .45))
    d.text((w * .08, h * .72 if h > w else h * .3), text, font=ImageFont.truetype("segoeuib.ttf", w // 8 if h > w else h // 3), fill="white")
    b = io.BytesIO(); im.convert("RGB").save(b, "PNG"); return b.getvalue()
XT = {
 "get_live_categories": [{"category_id": str(i + 1), "category_name": g} for i, g in enumerate(GROUPS)],
 "get_live_streams": [{"num": i + 1, "name": n, "stream_id": i, "stream_icon": f"{B}/logo/{i}.png", "epg_channel_id": f"c{i}", "category_id": str(list(GROUPS).index(g) + 1), "tv_archive": 1, "tv_archive_duration": "3"} for g, n, i in CH],
 "get_vod_categories": [{"category_id": "50", "category_name": "Films"}],
 "get_vod_streams": [{"num": i, "name": m, "stream_id": i, "stream_icon": f"{B}/poster/{i}.png", "rating": f"{5 + i % 5}.{i % 10}", "added": "1700000000", "category_id": "50", "container_extension": "mkv"} for i, m in enumerate(MOVIES)],
 "get_series_categories": [{"category_id": "70", "category_name": "Drama"}],
 "get_series": [{"num": i, "name": m, "series_id": i, "cover": f"{B}/poster/{i+40}.png", "plot": "A harbour town keeps its secrets badly.", "genre": "Drama", "rating": "8.1", "category_id": "70", "releaseDate": "2021-03-04"} for i, m in enumerate(SERIES)],
}
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def send(self, body, kind="application/octet-stream", code=200):
        self.send_response(code); self.send_header("Content-Type", kind); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def file(self, path):
        size = os.path.getsize(path); a, z = 0, size - 1; m = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if m: a = int(m[1]); z = int(m[2]) if m[2] else z
        self.send_response(206 if m else 200); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(z - a + 1))
        if m: self.send_header("Content-Range", f"bytes {a}-{z}/{size}")
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(a); left = z - a + 1
            while left > 0:
                b = f.read(min(1 << 18, left)); left -= len(b); self.wfile.write(b)
    def live(self, path):
        self.send_response(200); self.send_header("Content-Type", "video/mp2t"); self.send_header("Connection", "close"); self.end_headers(); self.close_connection = True
        t0 = time.time(); sent = 0; rate = os.path.getsize(path) / 240
        with open(path, "rb") as f:
            while (b := f.read(188 * 200)):
                self.wfile.write(b); sent += len(b)
                ahead = sent / rate - 4 - (time.time() - t0)
                if ahead > 0: time.sleep(ahead)
    def do_GET(self):
        try: self.go()
        except (ConnectionError, OSError): self.close_connection = True
    def go(self):
        p, _, q = self.path.partition("?"); s = p.strip("/").split("/"); hits[s[0]] = hits.get(s[0], 0) + 1
        if s[0] == "hits": return self.send(json.dumps(hits).encode(), "application/json")
        if s[0] == "small.m3u": return self.send(playlist(0))
        if s[0] == "quality.m3u": return self.send(("#EXTM3U\n" + "".join(f'#EXTINF:-1 group-title="Quality",{n}\n{B}/quality/{u}\n' for n, u in [("Ultra HD 60", "uhd.ts"), ("Interlaced 1080", "tv50i.ts"), ("Many sizes", "master.m3u8")])).encode())
        if s[0] == "quality" and s[1] == "master.m3u8": return self.send(f"#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=4000000,RESOLUTION=1280x720\n{B}/quality/low.m3u8\n#EXT-X-STREAM-INF:BANDWIDTH=46000000,RESOLUTION=3840x2160,FRAME-RATE=60\n{B}/quality/uhd.m3u8\n#EXT-X-STREAM-INF:BANDWIDTH=8000000,RESOLUTION=1920x1080\n{B}/quality/tv50i.m3u8\n".encode(), "application/vnd.apple.mpegurl")
        if s[0] == "quality" and s[1].endswith(".m3u8"): return self.send(f"#EXTM3U\n#EXT-X-TARGETDURATION:20\n#EXTINF:20,\n{B}/quality/{'a' if s[1] == 'low.m3u8' else s[1][:-5]}.ts\n#EXT-X-ENDLIST\n".encode(), "application/vnd.apple.mpegurl")
        if s[0] == "quality": return self.file(os.path.join(HERE, os.path.basename(s[1])))
        if s[0] == "big.m3u": return self.send(BIGLIST)
        if s[0] == "guide.xml.gz": return self.send(GUIDE)
        if s[0] == "xmltv.php": return self.send(gzip.decompress(GUIDE), "text/xml")
        if s[0] == "logo": i = int(s[1][:-4]); return self.send(art(i, 200, 120, CH[i][1] if i < len(CH) else str(i)), "image/png")
        if s[0] == "poster": i = int(s[1][:-4]); return self.send(art(i + 900, 400, 600, (MOVIES + [""] * 16 + SERIES)[i].replace(" ", "\n", 1)), "image/png")
        if s[0] == "player_api.php":
            if "password=demo" not in q: return self.send(b'{"user_info":{"auth":0}}', "application/json")
            m = re.search(r"action=(\w+)", q); a = m[1] if m else ""
            if not a: return self.send(json.dumps({"user_info": {"auth": 1, "status": "Active", "username": "demo", "exp_date": str(int(time.time()) + 86400 * 200), "max_connections": "2", "active_cons": "0"}, "server_info": {"timezone": "UTC", "timestamp_now": int(time.time()), "time_now": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())}}).encode(), "application/json")
            if a == "get_vod_info": return self.send(json.dumps({"info": {"plot": "A night crossing, a missing passenger, and a crew with one more name than it should have.", "genre": "Thriller", "releasedate": "2019-10-02", "duration_secs": 120, "director": "I. Marsh", "cast": "R. Vale, T. Okoro", "rating": "7.4"}, "movie_data": {"stream_id": 1, "container_extension": "mkv"}}).encode(), "application/json")
            if a == "get_series_info":
                sid = int(re.search(r"series_id=(\d+)", q)[1])
                return self.send(json.dumps({"info": {"name": SERIES[sid], "plot": "A harbour town keeps its secrets badly.", "genre": "Drama"}, "episodes": {str(n): [{"id": str(sid * 100 + n * 10 + e), "episode_num": e, "title": f"Chapter {e}", "container_extension": "mkv", "season": n, "info": {"duration_secs": 120, "plot": "Someone comes home early."}} for e in range(1, 7)] for n in (1, 2)}}).encode(), "application/json")
            return self.send(json.dumps(XT.get(a, [])).encode(), "application/json")
        if s[0] == "hls":
            if s[-1].endswith(".ts"): return self.file(os.path.join(HERE, "live", s[-1]))
            n = int(time.time() / 4); out = ["#EXTM3U", "#EXT-X-VERSION:3", "#EXT-X-TARGETDURATION:4", f"#EXT-X-MEDIA-SEQUENCE:{n}", f"#EXT-X-DISCONTINUITY-SEQUENCE:{n // 10}"]
            for k in range(n, n + 5):
                if k % 10 == 0 and k > n: out.append("#EXT-X-DISCONTINUITY")
                out += ["#EXTINF:4.0,", f"index{k % 10}.ts"]
            return self.send("\n".join(out).encode(), "application/vnd.apple.mpegurl")
        if s[0] == "flaky" and hits["flaky"] < 3: return self.send(b"", code=503)
        if s[0] in ("ts", "live", "flaky"): i = int(re.sub(r"\D", "", s[-1]) or 0); return self.live(os.path.join(HERE, "ab"[i // 2 % 2] + ".ts"))
        if s[0] in ("movie", "series", "timeshift", "replay"): return self.file(os.path.join(HERE, "v.mkv"))
        self.send(b"not found", code=404)
BIGLIST = playlist(BIG)
GUIDE = gzip.compress(guide([(f"c{i}", n) for _, n, i in CH] + [(f"x{i}", f"x{i}") for i in range(0, 4000 if BIG else 0, 4)]), 1)
print("ready", len(BIGLIST), len(GUIDE), flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()

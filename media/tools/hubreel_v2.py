#!/usr/bin/env python3
"""Hub screen-recording reel: 2.2s hook intro (blurred first frame, hook + burst) -> real screen recording of gearworldhub.com
inside a phone frame with step captions and tap ripples -> 2s end card. Colours: navy / gold / orange / blue only.
Optional: "rec_speed" (>1 plays the recording faster; caption times stay in recording time) and "pick" (a product card
between the recording and the end card: label, photo, name, price_line, small1, small2, seconds).
Optional character intro (Dave & Sophie Gift SOS): "intro_clip" (video) replaces the blurred first frame and shows only
a yellow question box ("hook") with small #ad / AI-generated tags, no banner, no price; "rec_bg" (image) sits behind the
phone during the recording.
Usage: python3 hubreel.py spec.json"""
import json, os, subprocess, sys, tempfile, math
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
import importlib.util
import os as _os
_HERE = _os.path.dirname(_os.path.abspath(__file__))
_r = importlib.util.spec_from_file_location("r", _os.path.join(_HERE, "reel.py")); r = importlib.util.module_from_spec(_r); _r.loader.exec_module(r)
m = r.m; W, H, FPS = m.W, m.H, m.FPS
NAVY, INK, MUTED, GOLD, ORANGE, BLUE = m.NAVY, m.INK, m.MUTED, m.GOLD, m.ORANGE, m.BLUE


def main():
    s = json.load(open(sys.argv[1])); brand = m.banner_layer(s["brand"])
    meta = json.load(open(s["meta"])); fr = meta["frames"]; taps = meta["taps"]; base = os.path.dirname(s["meta"])
    rec_dur = fr[-1]["t"] + 0.4
    sc = float(s.get("scale", 0.72)); pw, ph = int(1080 * sc), int(1920 * sc); px, py = (W - pw) // 2, int(s.get("phone_y", 430))
    mask = Image.new("L", (pw, ph), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw, ph], radius=46, fill=255)
    shadow = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0)); ImageDraw.Draw(shadow).rounded_rectangle([40, 40, pw + 40, ph + 40], radius=50, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    bgbase = Image.new("RGBA", (W, H), NAVY + (255,))
    if s.get("rec_bg"):
        rb = ImageOps.fit(Image.open(s["rec_bg"]).convert("RGB"), (W, H))
        bgbase = ImageEnhance.Brightness(rb).enhance(float(s.get("rec_bg_dim", 0.8))).convert("RGBA")
    clipproc = None
    if s.get("rec_bg_clip"):   # speaking Sophie behind the phone (lip-synced video), streamed frame by frame
        clipproc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-stream_loop", "-1", "-i", s["rec_bg_clip"],
            "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdout=subprocess.PIPE)
        dim = float(s.get("rec_bg_dim", 0.8))
    def bg_next():
        if not clipproc: return bgbase.copy()
        raw = clipproc.stdout.read(W * H * 3)
        return ImageEnhance.Brightness(Image.frombytes("RGB", (W, H), raw)).enhance(dim).convert("RGBA")
    cache = {}
    def frame_at(t):
        i = 0
        while i + 1 < len(fr) and fr[i + 1]["t"] <= t: i += 1
        f = os.path.join(base, os.path.basename(fr[i]["f"]))
        if f not in cache:
            if len(cache) > 6: cache.clear()
            cache[f] = Image.open(f).convert("RGB").resize((pw, ph), Image.LANCZOS)
        return cache[f]
    tmp = tempfile.mkdtemp(); silent = os.path.join(tmp, "v.mp4")
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    k = 0; foot2 = s["foot2"]
    # ---- intro: blurred first frame + hook + burst
    first = Image.open(os.path.join(base, os.path.basename(fr[0]["f"]))).convert("RGB")
    blur = ImageEnhance.Brightness(first.filter(ImageFilter.GaussianBlur(28))).enhance(0.45).convert("RGBA")
    lay, centre = r.hook_layer(s["hook"], s.get("sub"), int(s.get("hook_y", 470)))
    n_in = int(round(float(s.get("intro", 2.2)) * FPS))
    if s.get("intro_clip"):
        cf = r.frames(s["intro_clip"], float(s.get("intro_start", 0)), n_in / FPS)
        qf = m.font(78); dq = ImageDraw.Draw(Image.new("RGBA", (W, H)))
        qlines = m.wrap(dq, s["hook"], qf, W - 200); qh = len(qlines) * int(78 * 1.15) + 56
        tagf = m.font(28)
        for j in range(n_in):
            t = j / FPS; img = cf[j].convert("RGBA"); d = ImageDraw.Draw(img, "RGBA")
            a = int(255 * min(1, t / 0.15)); y0 = int(s.get("hook_y", 300))
            d.rounded_rectangle([60, y0 - 28, W - 60, y0 - 28 + qh], radius=30, fill=(255, 214, 10, int(a * 0.96)))
            yq = y0
            for ln in qlines:
                d.text(((W - d.textlength(ln, font=qf)) / 2, yq), ln, font=qf, fill=NAVY + (a,)); yq += int(78 * 1.15)
            for k2, tg in enumerate(["#ad", "AI-generated"]):
                tw = d.textlength(tg, font=tagf); yy2 = 60 + k2 * 52
                d.rounded_rectangle([W - 60 - tw - 28, yy2, W - 60, yy2 + 44], radius=22, fill=(255, 255, 255, 220))
                d.text((W - 60 - tw - 14, yy2 + 6), tg, font=tagf, fill=NAVY)
            enc.stdin.write(img.convert("RGB").tobytes()); k += 1
        n_in = 0
    for j in range(n_in):
        t = j / FPS; z = 1 + 0.05 * t; bw, bh = int(W * z), int(H * z)
        img = blur.resize((bw, bh)).crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
        r.chrome(img, brand)
        r.paste_scaled(img, lay, centre, 1.28 - 0.28 * m.ease_out(t / 0.35), int(255 * min(1, t / 0.12)))
        tb = t - float(s.get("burst_at", 0.7)); by = int(s.get("burst_y", 1450))
        if tb >= 0:
            if tb < 1.2: r.burst(img, W / 2, by, tb, ORANGE, BLUE, s["burst"])
            else: m.pill(ImageDraw.Draw(img, "RGBA"), W / 2, by - 92, s["burst"], 118, GOLD, NAVY)
        r.footer(img, s["footer1"], foot2)
        enc.stdin.write(img.convert("RGB").tobytes()); k += 1
    # ---- recording
    spd = float(s.get("rec_speed", 1.0))
    n_rec = int(round(rec_dur / spd * FPS)); caps = s["captions"]
    for j in range(n_rec):
        t = j / FPS * spd; img = bg_next(); r.chrome(img, brand)
        a_in = min(1.0, t / 0.25); yy = int(py + 60 * (1 - m.ease_out(a_in)))
        img.alpha_composite(shadow, (px - 40, yy - 30))
        img.paste(frame_at(t), (px, yy), mask)
        d = ImageDraw.Draw(img, "RGBA")
        for tp in taps:                      # tap ripple
            dt = (t - tp["t"]) / spd
            if 0 <= dt < 0.6:
                sy = sum(sc_["dy"] for sc_ in s.get("scrolls", []) if tp["t"] < sc_["t"] <= t)  # ripple follows a page scroll
                cx = px + tp["x"] * sc; cy = yy + (tp["y"] - sy) * sc; rr = 18 + 70 * m.ease_out(dt / 0.6); al = int(230 * (1 - dt / 0.6))
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=ORANGE + (al,), width=8)
                d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=ORANGE + (int(al * 0.8),))
        cap = None
        for c in caps:
            if t >= c["t"]: cap = c["text"]
        if cap:
            f = m.font(46); tw = d.textlength(cap, font=f)
            d.rounded_rectangle([(W - tw) / 2 - 30, 330, (W + tw) / 2 + 30, 402], radius=36, fill=GOLD + (245,))
            d.text(((W - tw) / 2, 340), cap, font=f, fill=NAVY)
        r.footer(img, s["footer1"], foot2)
        enc.stdin.write(img.convert("RGB").tobytes()); k += 1
    # ---- optional product card (Gift SOS): the pick, its price on our site, date checked
    pk = s.get("pick")
    if pk:
        n_pk = int(round(float(pk.get("seconds", 2.4)) * FPS))
        photo = Image.open(pk["photo"]).convert("RGB")
        for j in range(n_pk):
            t = j / FPS; a = int(255 * m.ease_out(t / 0.25)); grow = 0.92 + 0.08 * m.ease_out(t / 0.6)
            bg = Image.new("RGBA", (W, H), NAVY + (255,)); bg.alpha_composite(brand, (0, 0)); d = ImageDraw.Draw(bg, "RGBA")
            f = m.font(38); lab = pk.get("label", "OUR PICK"); tw = d.textlength(lab, font=f)
            d.rounded_rectangle([(W - tw) / 2 - 28, 330, (W + tw) / 2 + 28, 396], radius=33, fill=ORANGE + (a,))
            d.text(((W - tw) / 2, 341), lab, font=f, fill=NAVY + (a,))
            qw, qh = int((W - 220) * grow), int(680 * grow)
            panel = Image.new("RGB", (qw, qh), (255, 255, 255))
            p2 = ImageOps.contain(photo, (qw - 60, qh - 60)); panel.paste(p2, ((qw - p2.width) // 2, (qh - p2.height) // 2))
            mk = Image.new("L", panel.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, qw, qh], radius=34, fill=a)
            bg.paste(panel, ((W - qw) // 2, 430 + (680 - qh) // 2), mk)
            y = m.text_block(d, pk["name"], 1150, 50, INK, alpha=a)
            pulse = 1 + 0.05 * math.sin(2 * math.pi * t / 0.8)
            y = m.pill(d, W / 2, y + 20, pk["price_line"], int(56 * pulse), GOLD, NAVY, alpha=a) + 26
            m.text_block(d, pk["small1"], y, 32, MUTED, bold=False, alpha=a)
            r.footer(bg, s["footer1"], pk.get("small2", foot2))
            enc.stdin.write(bg.convert("RGB").tobytes()); k += 1
    # ---- end card
    last = frame_at(rec_dur)
    endsrc = [ImageEnhance.Brightness(Image.new("RGB", (W, H), NAVY)).enhance(1.0)]
    n_end = int(round(float(s.get("end_seconds", 2.0)) * FPS))
    for j in range(n_end):
        t = j / FPS; a = int(255 * m.ease_out(t / 0.25))
        bg = Image.new("RGBA", (W, H), NAVY + (255,)); bg.alpha_composite(brand, (0, 0)); d = ImageDraw.Draw(bg, "RGBA")
        y = m.text_block(d, s["end_title"], 520, 72, INK, alpha=a)
        y = m.text_block(d, s["end_sub"], y + 30, 44, GOLD, alpha=a)
        pulse = 1 + 0.05 * math.sin(2 * math.pi * t / 0.8)
        y = m.pill(d, W / 2, y + 60, "gearworldhub.com", int(64 * pulse), GOLD, NAVY, alpha=a)
        m.text_block(d, s["end_line"], y + 50, 40, INK, alpha=a)
        d.text((70, H - 205), "Link in bio · gearworldhub.com", font=m.font(44), fill=INK + (a,))
        d.text((70, H - 140), s["end_small1"], font=m.font(26, False), fill=MUTED + (a,))
        d.text((70, H - 98), s["end_small2"], font=m.font(25, False), fill=MUTED + (a,))
        enc.stdin.write(bg.convert("RGB").tobytes()); k += 1
    enc.stdin.close(); enc.wait()
    if clipproc: clipproc.kill()
    total = k / FPS; mu = s["music"]; fo = max(0.0, total - 1.0)
    vo = s.get("voice"); extra = []
    if vo:   # spoken line on top of the music (music lowered)
        extra = ["-i", vo["mp3"]]; ms = int(float(vo["at"]) * 1000)
        fc = (f"[1:a]afade=t=in:d=0.15,afade=t=out:st={fo:.2f}:d=1.0,volume='if(between(t,{float(vo["at"]):.2f},{float(vo["at"]) + float(vo.get("dur", 2.5)):.2f}),{vo.get('duck', 0.22)},{vo.get('music_vol', 0.7)})':eval=frame[mu];"
              f"[2:a]adelay={ms}|{ms},volume={vo.get('vol', 1.0)},apad[vv];[mu][vv]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    else:
        fc = f"[1:a]afade=t=in:d=0.15,afade=t=out:st={fo:.2f}:d=1.0,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-ss", str(mu["start"]), "-t", f"{total:.2f}", "-i", mu["mp3"]] + extra + [
        "-filter_complex", fc,
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", s["out"]], check=True)
    print(json.dumps({"out": s["out"], "seconds": round(total, 2)}))


if __name__ == "__main__":
    main()

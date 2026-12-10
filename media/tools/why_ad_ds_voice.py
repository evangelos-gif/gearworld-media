# "Why Gear World" with Dave & Sophie SPEAKING (v2), UK, 1080x1920, 30 fps.
# Voices: ElevenLabs eleven-v3 (Dave = George, Sophie = Lily); lip sync: Kling LipSync on the on-camera lines.
import json, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw
import compose_why_ds as b

W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1] if len(sys.argv) > 1 else 'why_ds_v2.mp4'
CL = {c: (f'{c}2' if os.path.isdir(f'fr{c}2') else c) for c in 'ABC'}     # lip-synced frames when present
DUR = 30.8
VO = [('d1', 0.10), ('s1', 3.70), ('s2', 6.90), ('s3', 9.30), ('s4', 12.10), ('s5', 13.90), ('s6', 16.70), ('s7', 20.00), ('d2', 23.90), ('s8', 27.30)]
PH = [  # out start, out end, rec scene, src start, src end, caption, rings (src times)
    (6.8, 9.2, 'gift', 0.4, 5.68, [('Who’s it for? How much?', 64, 'ExtraBold')], []),
    (9.2, 12.0, 'search', 0.3, 5.78, [('800,000+ products', 70, 'ExtraBold'), ('across 13 Gear Worlds', 50, 'Bold'), ('Type it, say it or snap a photo.', 40, 'SemiBold')],
     [(0.3, 1.6, b.mk('search', 'mic')), (0.3, 1.6, b.mk('search', 'cam')), (5.0, 9.0, b.mk('search', 'checked'))]),
    (12.0, 13.8, 'lang', 0.4, 3.6, [('In your language:', 58, 'ExtraBold'), ('12 to choose from.', 58, 'ExtraBold')], []),
    (13.8, 16.6, 'product', 0.6, 3.4, [('Every price shows', 58, 'ExtraBold'), ('the day we checked it.', 58, 'ExtraBold')],
     [(1.85, 9.0, b.union(b.mk('product', 'checked'), b.mk('product', 'checkedDate')))]),
    (19.9, 23.8, 'product', 3.0, 5.4, [('No sign-up.', 60, 'ExtraBold'), ('You buy from the retailer,', 46, 'Bold'), ('at their price.', 46, 'Bold')],
     [(3.0, 3.85, b.mk('product', 'sold')), (3.85, 9.0, b.union(b.mk('product', 'buyon'), [87, 1108, 912, 1200])), (3.85, 9.0, b.mk('product', 'viewat'))]),
]

def subtitle(base, who, text, y=1330):
    d = ImageDraw.Draw(base, 'RGBA'); f1 = b.font(36, 'SemiBold'); f2 = b.font(50, 'ExtraBold')
    lines = b.wrap(d, text, f2, 900); hh = 46 + len(lines) * 60 + 30
    d.rounded_rectangle([60, y, W - 60, y + hh], radius=28, fill=b.NAVY + (215,))
    d.text((W / 2, y + 22), who, font=f1, fill=b.GOLD, anchor='ma'); yy = y + 66
    for ln in lines: d.text((W / 2, yy), ln, font=f2, fill=b.WHITE, anchor='ma'); yy += 60

def render(t):
    if t < 3.6:                                   # Dave lost in tabs, speaking (lip-synced)
        base = b.clip_at(CL['A'], t).copy(); b.chip(base)
        b.box(base, 200, [('Searching here, there', 70, 'ExtraBold'), ('and everywhere?', 70, 'ExtraBold')])
        if t > 0.1: subtitle(base, 'Dave', '“Ten tabs open… and still no present for Mum!”')
        return base
    if t < 6.8:                                   # Sophie: "Love, stop. Try Gear World."
        lt = t - 3.6; base = b.clip_at(CL['B'], 1.6 + lt).copy(); b.chip(base)
        b.box(base, 200, [('Sophie:', 40, 'SemiBold'), ('“Love, stop. Try Gear World.”', 52, 'ExtraBold')], min(1, lt / 0.2))
        return base
    for a, e, s, s0, s1, cap, rings in PH:        # the real Hub in her phone, Sophie explains
        if a <= t < e:
            lt = t - a; sp = (s1 - s0) / (e - a); st = s0 + lt * sp
            base = b.BG.copy(); b.chip(base, '#ad · real screen recording of gearworldhub.com' if s != 'product' else '#ad · real screen recording of technologygearworld.com')
            b.phone(base, b.rec_at(s, st)); d = ImageDraw.Draw(base, 'RGBA')
            for tp in b.M[s]['taps']:
                dt = (st - tp['t']) / sp
                if 0 <= dt <= 0.35: b.ripple(d, b.PX + tp['x'] * b.PS, b.PY + tp['y'] * b.PS, dt / 0.35)
            for r0, r1, bx in rings:
                if r0 <= st < r1: b.ring(d, bx, b.PX, b.PY, b.PS, (st - r0) / sp)
            b.box(base, 205, cap, min(1, lt / 0.2))
            return base
    if 16.6 <= t < 19.9:                          # codes: the two real cut-outs
        return b.render(15.6 + min(1.99, (t - 16.6) * (2.0 / 3.3)))
    if t < 27.2:                                  # both happy, Dave: "Christmas gifts... sorted!" (lip-synced)
        lt = t - 23.8; base = b.clip_at(CL['C'], lt).copy(); b.chip(base)
        b.box(base, 1430, [('Dave:', 40, 'SemiBold'), ('“Christmas gifts… sorted!”', 66, 'ExtraBold')], min(1, lt / 0.25), anchor='bottom')
        return base
    return b.render(22.0 + (t - 27.2))            # end card (Sophie: "Gear World. One hub, every Gear World.")

def voice_track(path):
    SR = 44100; out = np.zeros(int((DUR + 0.5) * SR), np.float32)
    for k, at in VO:
        with wave.open(f'vo/{k}_t.wav') as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
        i = int(at * SR); out[i:i + len(a)] += a[:len(out) - i]
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(out, -32768, 32767).astype(np.int16).tobytes())

if __name__ == '__main__':
    print('clips', CL)
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        for t in [0.5, 2.5, 4.5, 8.0, 11.0, 13.0, 15.5, 18.0, 21.0, 23.0, 25.0, 29.0]:
            render(t).save(f's2_{t:05.2f}.jpg', quality=88)
        sys.exit()
    voice_track('vo/voice_mix.wav')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', 'brand.mp3', '-i', 'vo/voice_mix.wav',
           '-filter_complex', f'[1:a]volume=0.26,afade=t=in:st=0:d=0.3,afade=t=out:st=28.6:d=1.4,apad[m];[2:a]volume=1.0,apad[v];'
                              f'[m][v]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR},loudnorm=I=-15:TP=-1.5:LRA=11[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-t', str(DUR), '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): pr.stdin.write(render(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('done', OUT, pr.returncode)

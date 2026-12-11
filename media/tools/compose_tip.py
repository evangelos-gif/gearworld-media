# Dave & Sophie "kitchen tip" reel, UK, 1080x1920, 30 fps.
# Timeline: A (hook, lip-synced) -> B1/B2 (steps, lip-synced) -> C (close + product card, lip-synced) -> end card (no voice).
# The character's mouth moves whenever her/his voice plays (rule 10 Dec 2026): every voiced second is a lip-sync clip.
# usage: python3 compose_tip.py <scripts.json> <info.json> <KEY> <out.mp4> [stills]
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
NAVY = (11, 21, 48); WHITE = (255, 255, 255); GOLD = (255, 199, 44); ORANGE = (255, 138, 0); MUTED = (196, 206, 228)
FD = '/usr/share/fonts/opentype/inter/'
LOGO = '/home/claude/gearworld-media/media/brand/gear-world-logo-round-app.png'
MUSIC = '/home/claude/whyds/brand.mp3'
BANNED = ['shop', 'cart', 'buy now', 'uk retailers', 'save ', 'was £', 'official', 'partner', 'sale', 'lowest price', '% off', 'deal']
END = 2.6


def font(size, w='ExtraBold'): return ImageFont.truetype(f'{FD}Inter-{w}.otf', size)


def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w_ in text.split(' '):
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=f) <= maxw or not cur: cur = t
        else: out.append(cur); cur = w_
    if cur: out.append(cur)
    return out


def box(base, y, lines, p=1.0, anchor='top', fill=GOLD, ink=NAVY):
    d = ImageDraw.Draw(base, 'RGBA'); maxw = 880; blocks = []
    for text, size, w8 in lines:
        f = font(size, w8); blocks.append((wrap(d, text, f, maxw), f, int(size * 1.18)))
    th = sum(len(b[0]) * b[2] for b in blocks) + 10 * (len(blocks) - 1)
    bw = max(d.textlength(l, font=b[1]) for b in blocks for l in b[0]) + 90; bh = th + 56
    x0 = (W - bw) / 2; y0 = (y if anchor == 'top' else y - bh) + int((1 - p) * 26)
    pa = min(1.0, p * 2.5); a = int(255 * pa); ta = int(255 * pa ** 3)
    d.rounded_rectangle([x0 + 6, y0 + 8, x0 + bw + 6, y0 + bh + 8], radius=30, fill=(0, 0, 0, int(70 * pa)))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=30, fill=fill + (a,))
    yy = y0 + 28
    for ls, f, lh in blocks:
        for ln in ls:
            d.text((W / 2, yy), ln, font=f, fill=ink + (ta,), anchor='ma'); yy += lh
        yy += 10


def chip(base, text='#ad · AI-generated scenes and AI voice'):
    d = ImageDraw.Draw(base, 'RGBA'); f = font(28, 'SemiBold'); tw = d.textlength(text, font=f)
    d.rounded_rectangle([60, 70, 60 + tw + 36, 70 + 46], radius=23, fill=NAVY + (200,))
    d.text((60 + 18, 70 + 23), text, font=f, fill=WHITE, anchor='lm')


def card(base, s, photo, p=1.0):
    """White product card in the lower part of the frame (the face stays visible above it)."""
    d = ImageDraw.Draw(base, 'RGBA'); x0, x1 = 60, W - 60; y0 = 1250 + int((1 - min(1, p * 2)) * 60); y1 = y0 + 470
    a = int(255 * min(1, p * 2.5))
    d.rounded_rectangle([x0 + 6, y0 + 10, x1 + 6, y1 + 10], radius=34, fill=(0, 0, 0, int(80 * a / 255)))
    d.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=WHITE + (a,))
    if a < 200: return
    if photo is not None:
        ph = photo.resize((330, 330), Image.LANCZOS); base.paste(ph, (x0 + 34, y0 + 34)); tx = x0 + 400
    else:
        tx = x0 + 44
    mw = x1 - tx - 34
    yy = y0 + 40
    for ln in wrap(d, s['pshort'], font(40, 'ExtraBold'), mw)[:3]:
        d.text((tx, yy), ln, font=font(40, 'ExtraBold'), fill=NAVY); yy += 50
    yy += 12
    d.text((tx, yy), s['price'], font=font(62, 'ExtraBold'), fill=NAVY); yy += 78
    d.text((tx, yy), f"at {s['retailer']}", font=font(34, 'SemiBold'), fill=NAVY); yy += 46
    d.text((tx, yy), f"Price checked {s['pc']}", font=font(28, 'Medium'), fill=(90, 98, 120))
    by = y1 - 96
    d.rounded_rectangle([x0 + 34, by, x1 - 34, by + 66], radius=33, fill=NAVY)
    d.text((W / 2, by + 33), f"On {s['site']} · link in bio", font=font(34, 'ExtraBold'), fill=GOLD, anchor='mm')
    note = 'We may earn a commission if you buy through our links.'; fn = font(26, 'Medium'); nw = d.textlength(note, font=fn)
    d.rounded_rectangle([W / 2 - nw / 2 - 18, y1 + 14, W / 2 + nw / 2 + 18, y1 + 56], radius=21, fill=NAVY + (215,))
    d.text((W / 2, y1 + 35), note, font=fn, fill=WHITE, anchor='mm')


def end_card(bg, s, logo, lt):
    base = Image.blend(bg, Image.new('RGB', (W, H), NAVY), 0.72); d = ImageDraw.Draw(base, 'RGBA')
    p = min(1.0, lt / 0.3); lg = logo.resize((300, 300), Image.LANCZOS)
    base.paste(lg, ((W - 300) // 2, 520 + int((1 - p) * 30)), lg)
    d.text((W / 2, 900), 'Gear World', font=font(84, 'ExtraBold'), fill=WHITE, anchor='ma')
    d.text((W / 2, 1010), 'gearworldhub.com', font=font(52, 'SemiBold'), fill=GOLD, anchor='ma')
    box(base, 1150, [(f"Search “{s['what']}” · link in bio", 46, 'ExtraBold')], 1.0)
    d.text((W / 2, 1420), f"Price checked {s['pc']}. Prices can change.", font=font(30, 'Medium'), fill=MUTED, anchor='ma')
    d.text((W / 2, 1466), 'We may earn a commission if you buy through our links.', font=font(30, 'Medium'), fill=MUTED, anchor='ma')
    chip(base)
    return base


def frames(src, out):
    if not os.path.isdir(out):
        os.makedirs(out)
        subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={FPS},scale={W}:{H}:flags=lanczos', '-q:v', '3', f'{out}/%04d.jpg'], check=True)
    return [f'{out}/{f}' for f in sorted(os.listdir(out))]


def main():
    S = {x['k']: x for x in json.load(open(sys.argv[1]))}; I = json.load(open(sys.argv[2])); K = sys.argv[3]; OUT = sys.argv[4]
    s = S[K]
    texts = [s['box'], s['close']] + [st[1] for st in s['steps']] + [s['pshort'], s['retailer'], s['site']]
    bad = [w for w in BANNED for t in texts if w in t.lower()]
    if bad: raise SystemExit(f'banned words: {bad}')
    segs = ['A'] + [f'B{i + 1}' for i in range(len(I[K + 'B']['chunks']))] + ['C']
    T, t0 = [], 0.0
    for g in segs:
        fr = frames(f'ls_out/{K}{g}.mp4', f'fr/{K}{g}')
        T.append((g, t0, t0 + len(fr) / FPS, fr)); t0 += len(fr) / FPS
    VOICE_END = t0; DUR = round(VOICE_END + END, 2)
    # steps on the global clock: B chunk k starts at the start of segment Bk
    bstart = {g: a for g, a, _, _ in T}; steps = []
    for j, st in enumerate(I[K + 'B']['steps']):
        for ci, (c0, c1) in enumerate(I[K + 'B']['chunks']):
            if c0 - 0.01 <= st < c1: steps.append(bstart[f'B{ci + 1}'] + st - c0)
    nb = len(segs) - 2; b_end = T[nb][2]
    photo = Image.open(f'photos/{K}.jpg').convert('RGB'); logo = Image.open(LOGO).convert('RGBA')
    bg_end = Image.open(T[-1][3][-1]).convert('RGB').filter(ImageFilter.GaussianBlur(16))

    def render(t):
        if t >= VOICE_END: return end_card(bg_end, s, logo, t - VOICE_END)
        for g, a, e, fr in T:
            if a <= t < e or g == 'C':
                base = Image.open(fr[max(0, min(len(fr) - 1, int((t - a) * FPS)))]).convert('RGB'); lt = t - a
                if a <= t < e: break
        chip(base)
        if g == 'A':
            box(base, 1500, [(s['box'], 62, 'ExtraBold')], min(1, lt / 0.2))
        elif g.startswith('B'):
            k = max(i for i, st in enumerate(steps) if t >= st - 0.05) if t >= steps[0] - 0.05 else 0
            p = min(1, (t - steps[k]) / 0.2) if t >= steps[k] else 1
            box(base, 1500, [(f'Step {k + 1} of {len(steps)}', 36, 'SemiBold'), (s['steps'][k][1], 56, 'ExtraBold')], p)
        else:
            box(base, 170, [(s['close'], 46, 'ExtraBold')], min(1, lt / 0.2))
            card(base, s, photo, min(1, lt / 0.35))
        return base

    if len(sys.argv) > 5 and sys.argv[5] == 'stills':
        for t in [1.5, steps[0] + 1, steps[1] + 1, steps[-1] + 1, VOICE_END - 1.5, VOICE_END + 1.5]:
            render(t).save(f'st_{K}_{t:05.2f}.jpg', quality=85)
        print('stills', DUR); return
    # voice = the lip-sync clips' own audio, in order (exact sync); music under it
    lst = f'fr/{K}_alist.txt'
    with open(lst, 'w') as f:
        for g in segs: f.write(f"file '{os.path.abspath(f'ls_out/{K}{g}.mp4')}'\n")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-vn', '-ac', '1', '-ar', '44100', f'fr/{K}_voice.wav'], check=True)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', MUSIC, '-i', f'fr/{K}_voice.wav',
           '-filter_complex', f'[1:a]volume=0.22,afade=t=in:st=0:d=0.3,afade=t=out:st={DUR - 1.4}:d=1.4,apad[m];[2:a]volume=1.0,apad[v];'
                              f'[m][v]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR},loudnorm=I=-15:TP=-1.5:LRA=11[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-t', str(DUR), '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): pr.stdin.write(render(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('done', OUT, DUR, pr.returncode)


if __name__ == '__main__':
    main()

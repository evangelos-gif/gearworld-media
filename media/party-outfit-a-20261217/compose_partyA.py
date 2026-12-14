# "Party outfit A · Christmas Eve" with Dave & Sophie, UK, 1080x1920, 30 fps. Post: Thu 17/12/2026 12:30.
# On-camera lines: Kling AI Avatar vertical clips (mouth moves). Product parts: real screen recordings of our pages (rec_partyA.js).
import json, subprocess, sys, os, math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
NAVY = (11, 21, 48); WHITE = (255, 255, 255); GOLD = (255, 199, 44); ORANGE = (255, 138, 0); BLUE = (61, 123, 255); MUTED = (196, 206, 228)
FD = '/usr/share/fonts/opentype/inter/'
@lru_cache(maxsize=64)
def font(size, w='ExtraBold'): return ImageFont.truetype(f'{FD}Inter-{w}.otf', size)
B = '/home/claude/partyA/'
OUT = sys.argv[1] if len(sys.argv) > 1 else B + 'partyA_v1.mp4'
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())
@lru_cache(maxsize=256)
def img(path): return Image.open(path).convert('RGB')
M = {s: json.load(open(f'{B}rec/{s}/meta.json')) for s in ['blazer', 'dress']}
def rec_at(s, t):
    fr = M[s]['frames']; best = fr[0]['f']
    for x in fr:
        if x['t'] <= t: best = x['f']
        else: break
    return img(B + best)
def mk(s, k): return M[s]['marks'][k]['box']
def union(*bs): return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]
NFR = {k: len(os.listdir(f'{B}fr/{k}')) for k in ['S1', 'D1']}
def talk_at(k, t): return img(f'{B}fr/{k}/{max(1, min(NFR[k], int(t * 30) + 1)):04d}.jpg')

SEG = []; t = 0.0
def add(name, aud, gap, d=None):
    global t
    d = d if d is not None else dur(aud); SEG.append((name, t, t + d, aud)); t += d + gap
add('S1', f'{B}talk/S1.wav', 0.15)
add('PB', f'{B}tts/VO1s.wav', 0.12)
add('PD', f'{B}tts/VO2s.wav', 0.15)
add('D1', f'{B}talk/D1.wav', 0.05)
add('END', None, 0.0, 3.4)
DUR = round(t, 3)

def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w_ in text.split(' '):
        tt = (cur + ' ' + w_).strip()
        if d.textlength(tt, font=f) <= maxw or not cur: cur = tt
        else: out.append(cur); cur = w_
    if cur: out.append(cur)
    return out
def box(base, y, lines, p=1.0, anchor='top'):
    d = ImageDraw.Draw(base, 'RGBA'); maxw = 880; blocks = []
    for text, size, w8 in lines:
        f = font(size, w8); ls = wrap(d, text, f, maxw); blocks.append((ls, f, int(size * 1.18)))
    th = sum(len(b[0]) * b[2] for b in blocks) + 10 * (len(blocks) - 1)
    bw = max(d.textlength(l, font=b[1]) for b in blocks for l in b[0]) + 90; bh = th + 56
    x0 = (W - bw) / 2; y0 = (y if anchor == 'top' else y - bh) + int((1 - p) * 26)
    pa = min(1.0, p * 2.5); a = int(255 * pa); ta = int(255 * pa ** 3)
    d.rounded_rectangle([x0 + 6, y0 + 8, x0 + bw + 6, y0 + bh + 8], radius=30, fill=(0, 0, 0, int(70 * pa)))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=30, fill=GOLD + (a,))
    yy = y0 + 28
    for ls, f, lh in blocks:
        for ln in ls:
            d.text((W / 2, yy), ln, font=f, fill=NAVY + (ta,), anchor='ma'); yy += lh
        yy += 10
    return y0 + bh
def chip(base, text):
    d = ImageDraw.Draw(base, 'RGBA'); f = font(28, 'SemiBold'); tw = d.textlength(text, font=f)
    d.rounded_rectangle([60, 118, 60 + tw + 36, 118 + 46], radius=23, fill=NAVY + (210,))
    d.text((60 + 18, 118 + 23), text, font=f, fill=WHITE, anchor='lm')
def pill(base, y, text, size=40, p=1.0, fill=NAVY):
    d = ImageDraw.Draw(base, 'RGBA'); f = font(size, 'Bold'); tw = d.textlength(text, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 28, y, (W + tw) / 2 + 28, y + size + 30], radius=(size + 30) // 2, fill=fill + (int(225 * p),))
    d.text((W / 2, y + (size + 30) / 2), text, font=f, fill=WHITE + (int(255 * p),), anchor='mm')
def ring(d, b, ox, oy, sc, p):
    pad = 10 + int((1 - min(1, p * 4)) * 8); al = int(255 * min(1, p * 5))
    d.rounded_rectangle([b[0] * sc + ox - pad, b[1] * sc + oy - pad, b[2] * sc + ox + pad, b[3] * sc + oy + pad], radius=18, outline=ORANGE + (al,), width=6)
def full(im):
    sc = max(W / im.width, H / im.height); im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
def blur_bg(path, k=0.55): return Image.blend(full(img(path)).filter(ImageFilter.GaussianBlur(20)), Image.new('RGB', (W, H), NAVY), k)
PBG = {'PB': blur_bg(f'{B}img/D.jpg'), 'PD': blur_bg(f'{B}img/S.jpg')}
BOTH = img(f'{B}img/B.jpg')
PS = 0.80; PW, PH = int(1000 * PS), int(1400 * PS); PX, PY = (W - PW) // 2, 600
PMASK = Image.new('L', (PW, PH), 0); ImageDraw.Draw(PMASK).rounded_rectangle([0, 0, PW - 1, PH - 1], radius=34, fill=255)
def phone(base, fr):
    d = ImageDraw.Draw(base, 'RGBA')
    d.rounded_rectangle([PX - 22, PY - 22, PX + PW + 22, PY + PH + 22], radius=56, fill=(14, 16, 22, 255), outline=(70, 78, 96, 255), width=3)
    base.paste(fr.resize((PW, PH), Image.LANCZOS), (PX, PY), PMASK)
    d.rounded_rectangle([PX + PW // 2 - 60, PY - 14, PX + PW // 2 + 60, PY - 6], radius=4, fill=(40, 44, 56, 255))
AI = '#ad · AI-generated scenes and AI voice'

def render(tt):
    name, a, b, _ = seg_at(tt); lt = max(0.0, tt - a); dseg = b - a; pin = min(1, lt / 0.25)
    if name in ('S1', 'D1'):
        base = full(talk_at(name, min(lt, dseg - 0.01))); chip(base, AI)
        if name == 'S1':
            if lt <= 3.4: pill(base, 1660, 'Party outfit · Christmas Eve', 48, pin * min(1, (3.4 - lt) / 0.2))
            if lt > 3.4: box(base, 1820, [('Sophie:', 40, 'SemiBold'), ('“Velvet! Black for me, navy for him.”', 56, 'ExtraBold')], min(1, (lt - 3.4) / 0.25), anchor='bottom')
        else:
            box(base, 1820, [('Dave:', 40, 'SemiBold'), ('“Cheers! It’s orange juice. I’m driving.”', 56, 'ExtraBold')], pin, anchor='bottom')
        return base
    if name in ('PB', 'PD'):
        s = 'blazer' if name == 'PB' else 'dress'
        base = PBG[name].copy(); chip(base, '#ad · real screen recording of ' + ('mensgearworld.com' if s == 'blazer' else 'womensgearworld.com'))
        st = min(M[s]['frames'][-1]['t'], 0.3 + lt * 0.9); phone(base, rec_at(s, st)); d = ImageDraw.Draw(base, 'RGBA')
        t0 = M[s]['marks']['price']['t']
        if st >= t0: ring(d, mk(s, 'price'), PX, PY, PS, (st - t0))
        if st >= t0 + 1.2: ring(d, union(mk(s, 'checked'), mk(s, 'delivers')), PX, PY, PS, (st - t0 - 1.2))
        if st >= t0 + 2.4: ring(d, mk(s, 'sold'), PX, PY, PS, (st - t0 - 2.4))
        if s == 'blazer': L = [('His: Cavani Rosa navy velvet blazer', 50, 'ExtraBold'), ('£149.99 · sold by Santoro Milan', 42, 'SemiBold')]
        else: L = [('Hers: Part Two Eyvora velvet dress', 50, 'ExtraBold'), ('£109.95 · sold by Coes', 42, 'SemiBold')]
        box(base, 200, L, pin)
        dd = ImageDraw.Draw(base, 'RGBA'); dd.text((W // 2, 1800), 'Price checked 7 Dec 2026, may change · delivers to the UK', font=font(30, 'SemiBold'), fill=WHITE, anchor='mm')
        return base
    if name == 'END':
        z = 1.0 + 0.05 * (lt / dseg); im = full(BOTH); im = im.resize((int(W * z), int(H * z)), Image.LANCZOS)
        base = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
        p = min(1, lt / 0.35); al = int(255 * p); d = ImageDraw.Draw(base, 'RGBA')
        d.rectangle([0, 1380, W, H], fill=NAVY + (int(215 * p),))
        d.text((W // 2, 1460), 'Find both on Gear World', font=font(64), fill=WHITE + (al,), anchor='mm')
        f = font(40, 'Bold'); txt = 'Men’s Gear World · Women’s Gear World'; tw = d.textlength(txt, font=f)
        d.rounded_rectangle([W // 2 - tw / 2 - 34, 1530, W // 2 + tw / 2 + 34, 1606], radius=38, fill=BLUE + (al,))
        d.text((W // 2, 1568), txt, font=f, fill=WHITE + (al,), anchor='mm')
        d.text((W // 2, 1668), 'You buy from the retailer, at their price.', font=font(34, 'SemiBold'), fill=WHITE + (al,), anchor='mm')
        d.text((W // 2, 1726), 'Prices checked 7 Dec 2026, may change. Juice, not alcohol.', font=font(28, 'Medium'), fill=MUTED + (al,), anchor='mm')
        d.text((W // 2, 1772), '#ad · Dave & Sophie and their voices are AI-generated', font=font(28, 'Medium'), fill=MUTED + (al,), anchor='mm')
        chip(base, '#ad · AI-generated scene')
        return base
    raise ValueError(name)
def seg_at(tt):
    cur = SEG[0]
    for s in SEG:
        if tt >= s[1]: cur = s
    return cur
if __name__ == '__main__':
    print('segments:', [(s[0], round(s[1], 2), round(s[2], 2)) for s in SEG], 'DUR', DUR)
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        os.makedirs(B + 'st', exist_ok=True)
        for s in SEG:
            for q in (0.15, 0.6, 0.95):
                tt = s[1] + q * (s[2] - s[1]); render(tt).save(f'{B}st/{s[0]}_{q:.2f}.jpg', quality=85)
        sys.exit()
    inputs, filt = [], []
    for i, s in enumerate([s for s in SEG if s[3]]):
        inputs += ['-i', s[3]]; filt.append(f'[{i}:a]aresample=44100,aformat=channel_layouts=mono,adelay={int(s[1] * 1000)}|{int(s[1] * 1000)}[v{i}]')
    n = len(inputs) // 2
    inputs += ['-ss', '2.0', '-t', str(DUR), '-i', '/home/claude/whyds/brand.mp3']
    filt.append(''.join(f'[v{i}]' for i in range(n)) + f'amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={DUR}[vo]')
    filt.append(f'[{n}:a]aformat=channel_layouts=mono,volume=0.16,afade=t=in:st=0:d=0.3,afade=t=out:st={DUR - 1.6}:d=1.6[mu]')
    filt.append(f'[vo][mu]amix=inputs=2:normalize=0:duration=first,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11[a]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(filt), '-map', '[a]', '-ar', '44100', '-ac', '2', f'{B}mix.wav'], check=True)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', f'{B}mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): pr.stdin.write(render(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('done', OUT, pr.returncode)

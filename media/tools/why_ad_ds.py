# "Why Gear World" with Dave & Sophie, UK, 25 s, 1080x1920, 30 fps.
# AI scenes (fal: nano-banana-pro + Kling, labelled) + real screen recording of gearworldhub.com (../whyad/rec).
import json, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 25.0
NAVY = (11, 21, 48); NAVY2 = (27, 42, 85); WHITE = (255, 255, 255); GOLD = (255, 199, 44)
ORANGE = (255, 138, 0); BLUE = (61, 123, 255); MUTED = (196, 206, 228)
FD = '/usr/share/fonts/opentype/inter/'
def font(size, w='ExtraBold'): return ImageFont.truetype(f'{FD}Inter-{w}.otf', size)
REC = '/home/claude/whyad/'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'why_ds_v1.mp4'

M = {s: json.load(open(f'{REC}rec/{s}/meta.json')) for s in ['gift', 'search', 'lang', 'product', 'codes']}
@lru_cache(maxsize=96)
def img(path): return Image.open(path).convert('RGB')
def rec_at(s, t):
    fr = M[s]['frames']; best = fr[0]['f']
    for x in fr:
        if x['t'] <= t: best = x['f']
        else: break
    return img(REC + best)
def clip_at(c, t):
    n = max(1, min(151, int(round(t * 30)) + 1)); return img(f'fr{c}/{n:04d}.jpg')
def mk(s, k): return M[s]['marks'][k]['box']
def union(*bs): return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]

# phone over a blurred, dimmed still of Sophie & Dave looking at the phone (last frame of clip B)
PS = 0.80; PW, PH = int(1000 * PS), int(1400 * PS); PX, PY = (W - PW) // 2, 560
BG = clip_at('B', 5.0).filter(ImageFilter.GaussianBlur(18))
BG = Image.blend(BG, Image.new('RGB', (W, H), NAVY), 0.55)
PMASK = Image.new('L', (PW, PH), 0); ImageDraw.Draw(PMASK).rounded_rectangle([0, 0, PW - 1, PH - 1], radius=34, fill=255)
def phone(base, fr):
    d = ImageDraw.Draw(base, 'RGBA')
    d.rounded_rectangle([PX - 22, PY - 22, PX + PW + 22, PY + PH + 22], radius=56, fill=(14, 16, 22, 255), outline=(70, 78, 96, 255), width=3)
    base.paste(fr.resize((PW, PH), Image.LANCZOS), (PX, PY), PMASK)
    d.rounded_rectangle([PX + PW // 2 - 60, PY - 14, PX + PW // 2 + 60, PY - 6], radius=4, fill=(40, 44, 56, 255))

def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w_ in text.split(' '):
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=f) <= maxw or not cur: cur = t
        else: out.append(cur); cur = w_
    if cur: out.append(cur)
    return out

def box(base, y, lines, p=1.0, anchor='top'):
    """Yellow rounded box with navy text. lines: (text, size, weight). y = top (or bottom if anchor='bottom')."""
    d = ImageDraw.Draw(base, 'RGBA'); maxw = 860; blocks = []
    for text, size, w8 in lines:
        f = font(size, w8); ls = wrap(d, text, f, maxw); blocks.append((ls, f, int(size * 1.18)))
    th = sum(len(b[0]) * b[2] for b in blocks) + 10 * (len(blocks) - 1)
    bw = max(d.textlength(l, font=b[1]) for b in blocks for l in b[0]) + 90
    bh = th + 56
    x0 = (W - bw) / 2; y0 = (y if anchor == 'top' else y - bh) + int((1 - p) * 26)
    pa = min(1.0, p * 2.5); a = int(255 * pa); ta = int(255 * pa ** 3)   # box first, text right after it
    d.rounded_rectangle([x0 + 6, y0 + 8, x0 + bw + 6, y0 + bh + 8], radius=30, fill=(0, 0, 0, int(70 * pa)))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], radius=30, fill=GOLD + (a,))
    yy = y0 + 28
    for ls, f, lh in blocks:
        for ln in ls:
            d.text((W / 2, yy), ln, font=f, fill=NAVY + (ta,), anchor='ma'); yy += lh
        yy += 10
    return y0 + bh

def chip(base, text='#ad · AI-generated scenes'):
    d = ImageDraw.Draw(base, 'RGBA'); f = font(28, 'SemiBold'); tw = d.textlength(text, font=f)
    d.rounded_rectangle([60, 118, 60 + tw + 36, 118 + 46], radius=23, fill=NAVY + (200,))
    d.text((60 + 18, 118 + 23), text, font=f, fill=WHITE, anchor='lm')

def ring(d, b, ox, oy, sc, p):
    pad = 10 + int((1 - min(1, p * 4)) * 8); al = int(255 * min(1, p * 5))
    d.rounded_rectangle([b[0] * sc + ox - pad, b[1] * sc + oy - pad, b[2] * sc + ox + pad, b[3] * sc + oy + pad], radius=18, outline=ORANGE + (al,), width=6)
def ripple(d, x, y, p):
    r = 20 + 55 * p
    d.ellipse([x - r, y - r, x + r, y + r], outline=ORANGE + (int(230 * (1 - p)),), width=7)
    d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=ORANGE + (int(110 * (1 - p)),))

# codes: two real cut-outs of the Ecovacs ROBOT5 card (code | end date + button), without the discount line
CF = img(REC + M['codes']['frames'][-1]['f'])
h_, c_, w_, v_, b_ = (mk('codes', k) for k in ['head', 'code', 'what', 'valid', 'view'])
A_BOX = (0, max(0, h_[1] - 30), 1000, w_[1] - 12); B_BOX = (0, w_[3] + 12, 1000, b_[3] + 34)
CS = 0.86
SNA = CF.crop(A_BOX); SNA = SNA.resize((int(SNA.width * CS), int(SNA.height * CS)), Image.LANCZOS)
SNB = CF.crop(B_BOX); SNB = SNB.resize((int(SNB.width * CS), int(SNB.height * CS)), Image.LANCZOS)
def rmask(im):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=26, fill=255); return m
MA, MB = rmask(SNA), rmask(SNB)
SX = (W - SNA.width) // 2; SAY = 760; SBY = SAY + SNA.height + 50

LOGO = Image.open('/home/claude/gearworld-media/media/brand/gear-world-logo-round-app.png').convert('RGBA').resize((400, 400), Image.LANCZOS)
ENDBG = Image.blend(clip_at('C', 4.9).filter(ImageFilter.GaussianBlur(16)), Image.new('RGB', (W, H), NAVY), 0.8)

# phone segments: (out start, out end, rec scene, src start, src end, caption lines, rings)
PH_SEG = [
    (5.6, 8.6, 'gift', 0.5, 5.68, [('Who’s it for? How much?', 64, 'ExtraBold')], []),
    (8.6, 11.6, 'search', 0.3, 5.78, [('800,000+ products', 70, 'ExtraBold'), ('across 13 Gear Worlds', 50, 'Bold'), ('Type it, say it or snap a photo.', 40, 'SemiBold')],
     [(0.3, 1.5, mk('search', 'mic')), (0.3, 1.5, mk('search', 'cam')), (5.0, 9.0, mk('search', 'checked'))]),
    (11.6, 13.6, 'lang', 0.4, 3.6, [('In your language:', 58, 'ExtraBold'), ('12 to choose from.', 58, 'ExtraBold')], []),
    (13.6, 15.6, 'product', 0.6, 2.6, [('Every price shows', 58, 'ExtraBold'), ('the day we checked it.', 58, 'ExtraBold')],
     [(1.85, 9.0, union(mk('product', 'checked'), mk('product', 'checkedDate')))]),
]

def render(t):
    if t < 3.0:                                   # 1 hook: Dave lost in tabs
        base = clip_at('A', t).copy(); chip(base)
        box(base, 200, [('Searching here, there', 70, 'ExtraBold'), ('and everywhere?', 70, 'ExtraBold')])
        return base
    if t < 5.6:                                   # 2 Sophie shows her phone
        lt = t - 3.0; base = clip_at('B', 2.4 + lt).copy(); chip(base)
        box(base, 200, [('Sophie:', 40, 'SemiBold'), ('“One place. Try this.”', 64, 'ExtraBold')], min(1, lt / 0.25))
        return base
    for a, b, s, s0, s1, cap, rings in PH_SEG:     # 3 the real Hub in her phone
        if a <= t < b:
            lt = t - a; sp = (s1 - s0) / (b - a); st = s0 + lt * sp
            base = BG.copy(); chip(base, '#ad · real screen recording of gearworldhub.com')
            phone(base, rec_at(s, st)); d = ImageDraw.Draw(base, 'RGBA')
            for tp in M[s]['taps']:
                dt = (st - tp['t']) / sp
                if 0 <= dt <= 0.35: ripple(d, PX + tp['x'] * PS, PY + tp['y'] * PS, dt / 0.35)
            for r0, r1, bx in rings:
                if r0 <= st < r1: ring(d, bx, PX, PY, PS, (st - r0) / sp)
            box(base, 205, cap, min(1, lt / 0.2))
            return base
    if t < 17.6:                                  # 3e codes: two cut-outs of the real card
        lt = t - 15.6; base = BG.copy(); chip(base, '#ad · real screen recording of homegearworld.com')
        pa = min(1, lt / 0.2); pb = min(1, max(0, lt - 0.25) / 0.2)
        base.paste(SNA, (SX, SAY + int((1 - pa) * 24)), MA.point(lambda v: int(v * pa)))
        base.paste(SNB, (SX, SBY + int((1 - pb) * 24)), MB.point(lambda v: int(v * pb)))
        d = ImageDraw.Draw(base, 'RGBA')
        d.rounded_rectangle([SX - 3, SAY - 3, SX + SNA.width + 2, SAY + SNA.height + 2], radius=28, outline=GOLD + (int(255 * pa),), width=4)
        d.rounded_rectangle([SX - 3, SBY - 3, SX + SNB.width + 2, SBY + SNB.height + 2], radius=28, outline=GOLD + (int(255 * pb),), width=4)
        if lt > 0.45: ring(d, c_, SX, SAY - A_BOX[1] * CS, CS, lt - 0.45)
        if lt > 0.95: ring(d, v_, SX, SBY - B_BOX[1] * CS, CS, lt - 0.95)
        box(base, 205, [('Codes only from the retailer,', 52, 'ExtraBold'), ('with an end date.', 52, 'ExtraBold')], pa)
        return base
    if t < 22.0:                                  # 4 payoff: happy together
        lt = t - 17.6; base = clip_at('C', 0.4 + lt).copy(); chip(base)
        p1 = min(1, lt / 0.3)
        y = box(base, 1420, [('Christmas gifts, sorted.', 66, 'ExtraBold')], p1, anchor='bottom')
        if lt > 1.0:
            p2 = min(1, (lt - 1.0) / 0.3)
            box(base, 1250, [('Dave:', 38, 'SemiBold'), ('“Finally. One place to look.”', 52, 'ExtraBold')], p2, anchor='bottom')
        if lt > 2.2:
            p3 = min(1, (lt - 2.2) / 0.3); d = ImageDraw.Draw(base, 'RGBA'); f = font(40, 'Bold')
            txt = 'No sign-up. You buy at the retailer, at its price.'; tw = d.textlength(txt, font=f)
            d.rounded_rectangle([(W - tw) / 2 - 26, 1444, (W + tw) / 2 + 26, 1510], radius=33, fill=NAVY + (int(225 * p3),))
            d.text((W / 2, 1477), txt, font=f, fill=WHITE + (int(255 * p3),), anchor='mm')
        return base
    lt = t - 22.0; p = min(1, lt / 0.35); a = int(255 * p)   # 5 end card
    base = ENDBG.copy(); d = ImageDraw.Draw(base, 'RGBA')
    lg = LOGO.copy(); lg.putalpha(lg.getchannel('A').point(lambda v: int(v * p)))
    base.paste(lg, ((W - 400) // 2, 300 + int((1 - p) * 26)), lg)
    d.text((W // 2, 840), 'Gear World.', font=font(104), fill=WHITE + (a,), anchor='mm')
    d.text((W // 2, 960), 'One hub. Every Gear World.', font=font(66), fill=GOLD + (a,), anchor='mm')
    f = font(50, 'Bold'); tw = d.textlength('gearworldhub.com', font=f)
    d.rounded_rectangle([W // 2 - tw / 2 - 40, 1050, W // 2 + tw / 2 + 40, 1136], radius=43, fill=BLUE + (a,))
    d.text((W // 2, 1093), 'gearworldhub.com', font=f, fill=WHITE + (a,), anchor='mm')
    d.text((W // 2, 1230), '#ad · We may earn a commission from qualifying purchases.', font=font(30, 'Medium'), fill=MUTED + (a,), anchor='mm')
    d.text((W // 2, 1276), 'AI-generated scenes · real screen recording of gearworldhub.com', font=font(28, 'Medium'), fill=MUTED + (a,), anchor='mm')
    return base

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        for t in [0.0, 2.5, 4.8, 7.0, 10.9, 12.6, 15.0, 17.2, 18.4, 20.0, 21.6, 23.5]:
            render(t).save(f'st_{t:05.2f}.jpg', quality=88)
        sys.exit()
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-ss', '3.5', '-t', str(DUR), '-i', 'brand.mp3',
           '-filter_complex', f'[1:a]volume=0.9,afade=t=in:st=0:d=0.2,afade=t=out:st={DUR - 1.5}:d=1.5[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): pr.stdin.write(render(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('done', OUT, pr.returncode)

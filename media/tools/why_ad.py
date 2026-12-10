# "Why Gear World" ad, UK, 25 s, 1080x1920, 30 fps. Real screen recording only (rec/*), no AI scenes, Mixkit music.
import json, subprocess, sys, math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 25.0
NAVY = (11, 21, 48); NAVY2 = (27, 42, 85); WHITE = (255, 255, 255); GOLD = (255, 199, 44)
ORANGE = (255, 138, 0); BLUE = (61, 123, 255); MUTED = (176, 188, 214)
FD = '/usr/share/fonts/opentype/inter/'
def font(size, w='ExtraBold'): return ImageFont.truetype(f'{FD}Inter-{w}.otf', size)
CX, CY, CW, CH = 40, 600, 1000, 1400          # recording card (frames are 1000x1400)
OUT = sys.argv[1] if len(sys.argv) > 1 else 'why_v1.mp4'
MUSIC, MUSIC_AT = 'mk1076.mp3', 30.0

def meta(s): return json.load(open(f'rec/{s}/meta.json'))
M = {s: meta(s) for s in ['hook', 'gift', 'search', 'lang', 'product', 'codes']}

@lru_cache(maxsize=64)
def img(path): return Image.open(path).convert('RGB')
def frame_at(s, t):
    fr = M[s]['frames']; best = fr[0]['f']
    for x in fr:
        if x['t'] <= t: best = x['f']
        else: break
    return img(best)

LANGS = 'English · Ελληνικά · Deutsch · Français · Italiano · Español · Português · Nederlands · Shqip · Română · Русский · Polski'
# scene: name, out start, out end, source scene, source start, speed, text lines
SC = [
    dict(k='hook', a=0.0, b=3.0, src='hook', s0=0.0, sp=2.66 / 3.0,
         txt=[('Too many choices.', 78, WHITE), ('No idea what to get?', 78, GOLD)]),
    dict(k='gift', a=3.0, b=7.0, src='gift', s0=0.0, sp=5.68 / 4.0,
         txt=[('Start with the person:', 64, WHITE), ('who is it for, and how much?', 64, GOLD)]),
    dict(k='search', a=7.0, b=11.0, src='search', s0=0.0, sp=5.78 / 4.0,
         txt=[('800,000+ products', 88, GOLD), ('across 13 Gear Worlds.', 64, WHITE), ('Type it, say it or snap a photo.', 52, WHITE)]),
    dict(k='lang', a=11.0, b=14.0, src='lang', s0=0.0, sp=4.13 / 3.0,
         txt=[('In your language:', 74, WHITE), ('12 to choose from.', 74, GOLD), (LANGS, 30, MUTED)]),
    dict(k='price', a=14.0, b=16.0, src='product', s0=0.6, sp=1.0,
         txt=[('Every price shows', 74, WHITE), ('the day we checked it.', 74, GOLD)]),
    dict(k='codes', a=16.0, b=18.0, src='codes', s0=1.0, sp=0.0,
         txt=[('Codes only from the retailer,', 66, WHITE), ('with an end date.', 66, GOLD)]),
    dict(k='buy', a=18.0, b=22.0, src='product', s0=2.4, sp=0.5,
         txt=[('No sign-up.', 78, GOLD), ('You buy at the retailer, at its price.', 54, WHITE)]),
    dict(k='end', a=22.0, b=25.0),
]
def mk(s, k): return M[s]['marks'][k]['box']
def union(*bs): return [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]
# highlight rings, in output time, box in frame pixels (of that scene's source frame)
RINGS = {
    'search': [(7.25, 8.05, mk('search', 'mic')), (7.25, 8.05, mk('search', 'cam')),
               (7.0 + (5.05 / (5.78 / 4.0)), 11.0, mk('search', 'checked'))],
    'price': [(15.05, 16.0, union(mk('product', 'checked'), mk('product', 'checkedDate')))],
    'buy': [(18.25, 20.0, mk('product', 'sold')),
            (20.0, 22.0, union(mk('product', 'buyon'), [87, 1108, 912, 1200]))],
}

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(' '), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def draw_text_panel(base, lines, p):
    # p: 0..1 entrance progress (slide up + fade)
    d = ImageDraw.Draw(base, 'RGBA')
    blocks = []
    for text, size, col in lines:
        w8 = 'ExtraBold' if size >= 50 else 'Medium'
        f = font(size, w8); ls = wrap(d, text, f, 940)
        blocks.append((ls, f, col, int(size * 1.16)))
    total = sum(len(b[0]) * b[3] for b in blocks) + 18 * (len(blocks) - 1)
    top, bottom = 205, 575
    y = top + max(0, (bottom - top - total) // 2) + int((1 - p) * 30)
    a = int(255 * p)
    for ls, f, col, lh in blocks:
        for ln in ls:
            d.text((70, y), ln, font=f, fill=col + (a,)); y += lh
        y += 18

def chip(base):
    d = ImageDraw.Draw(base, 'RGBA'); f = font(30, 'Bold')
    d.rounded_rectangle([70, 132, 70 + 92, 132 + 48], radius=24, fill=NAVY2 + (255,), outline=GOLD + (255,), width=2)
    d.text((70 + 46, 132 + 24), '#ad', font=f, fill=GOLD, anchor='mm')

CARD_MASK = Image.new('L', (CW, CH), 0)
ImageDraw.Draw(CARD_MASK).rounded_rectangle([0, 0, CW - 1, CH + 60], radius=34, fill=255)

def paste_card(base, fr, alpha=1.0):
    m = CARD_MASK if alpha >= 1 else CARD_MASK.point(lambda v: int(v * alpha))
    base.paste(fr, (CX, CY), m)
    d = ImageDraw.Draw(base, 'RGBA')
    d.rounded_rectangle([CX - 3, CY - 3, CX + CW + 2, CY + CH + 80], radius=37, outline=GOLD + (int(255 * alpha),), width=4)

def ring(d, box, ox, oy, p, a=1.0):
    pad = 14 + int((1 - min(1, p * 4)) * 10)
    x0, y0, x1, y1 = box[0] + ox - pad, box[1] + oy - pad, box[2] + ox + pad, box[3] + oy + pad
    al = int(255 * min(1, p * 5) * a)
    d.rounded_rectangle([x0, y0, x1, y1], radius=22, outline=ORANGE + (al,), width=7)

def ripple(d, x, y, p):
    r = 26 + 70 * p; al = int(230 * (1 - p))
    d.ellipse([x - r, y - r, x + r, y + r], outline=ORANGE + (al,), width=8)
    d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=ORANGE + (int(110 * (1 - p)),))

# codes scene: two real cut-outs of the same card (heading + code / end date + button), without the discount line
CF = img(M['codes']['frames'][-1]['f'])
h_, c_, w_, v_, b_ = (mk('codes', k) for k in ['head', 'code', 'what', 'valid', 'view'])
A_BOX = (0, max(0, h_[1] - 30), 1000, w_[1] - 12)
B_BOX = (0, w_[3] + 12, 1000, b_[3] + 34)
SNIP_A, SNIP_B = CF.crop(A_BOX), CF.crop(B_BOX)
SA_Y = CY + 70; SB_Y = SA_Y + SNIP_A.height + 60
def snip_mask(im):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=28, fill=255); return m
MA, MB = snip_mask(SNIP_A), snip_mask(SNIP_B)

LOGO = Image.open('/home/claude/gearworld-media/media/brand/gear-world-logo-round-app.png').convert('RGBA').resize((440, 440), Image.LANCZOS)

def render(t):
    base = Image.new('RGB', (W, H), NAVY)
    sc = next(s for s in SC if s['a'] <= t < s['b'] or (s is SC[-1] and t >= s['a']))
    lt = t - sc['a']
    if sc['k'] == 'end':
        p = min(1, lt / 0.35)
        d = ImageDraw.Draw(base, 'RGBA')
        lg = LOGO.copy(); lg.putalpha(lg.getchannel('A').point(lambda v: int(v * p)))
        base.paste(lg, ((W - 440) // 2, 300 + int((1 - p) * 30)), lg)
        a = int(255 * p)
        d.text((W // 2, 900), 'Gear World.', font=font(104), fill=WHITE + (a,), anchor='mm')
        d.text((W // 2, 1020), 'One hub. Every Gear World.', font=font(66), fill=GOLD + (a,), anchor='mm')
        f = font(50, 'Bold'); tw = d.textlength('gearworldhub.com', font=f)
        d.rounded_rectangle([W // 2 - tw / 2 - 40, 1110, W // 2 + tw / 2 + 40, 1196], radius=43, fill=BLUE + (a,))
        d.text((W // 2, 1153), 'gearworldhub.com', font=f, fill=WHITE + (a,), anchor='mm')
        d.text((W // 2, 1290), '#ad · We may earn a commission from qualifying purchases.', font=font(30, 'Medium'), fill=MUTED + (a,), anchor='mm')
        return base
    chip(base)
    p_in = 1.0 if sc['k'] == 'hook' else min(1, lt / 0.28)
    draw_text_panel(base, sc['txt'], p_in)
    d = ImageDraw.Draw(base, 'RGBA')
    if sc['k'] == 'codes':
        pa = min(1, lt / 0.22); pb = min(1, max(0, lt - 0.25) / 0.22)
        d.text((70, CY + 8), 'Home Gear World · discount codes page', font=font(30, 'Medium'), fill=MUTED + (int(255 * pa),))
        base.paste(SNIP_A, (CX, SA_Y + int((1 - pa) * 30)), MA.point(lambda v: int(v * pa)))
        base.paste(SNIP_B, (CX, SB_Y + int((1 - pb) * 30)), MB.point(lambda v: int(v * pb)))
        d = ImageDraw.Draw(base, 'RGBA')
        d.rounded_rectangle([CX - 3, SA_Y - 3, CX + 1002, SA_Y + SNIP_A.height + 2], radius=30, outline=GOLD + (int(255 * pa),), width=4)
        d.rounded_rectangle([CX - 3, SB_Y - 3, CX + 1002, SB_Y + SNIP_B.height + 2], radius=30, outline=GOLD + (int(255 * pb),), width=4)
        if lt > 0.45: ring(d, c_, CX, SA_Y - A_BOX[1], (lt - 0.45))
        if lt > 0.95: ring(d, v_, CX, SB_Y - B_BOX[1], (lt - 0.95))
        return base
    src_t = sc['s0'] + lt * sc['sp']
    fr = frame_at(sc['src'], src_t)
    # short cross-fade from the previous recording at scene start
    prev = [s for s in SC if s['b'] == sc['a'] and s['k'] not in ('codes', 'end')]
    if prev and lt < 0.15:
        pv = prev[0]; pf = frame_at(pv['src'], pv['s0'] + (pv['b'] - pv['a']) * pv['sp'])
        fr = Image.blend(pf, fr, lt / 0.15)
    paste_card(base, fr)
    d = ImageDraw.Draw(base, 'RGBA')
    for tp in M[sc['src']]['taps']:
        dt = (src_t - tp['t']) / max(sc['sp'], 0.01) if sc['sp'] else -1
        if 0 <= dt <= 0.4: ripple(d, CX + tp['x'], CY + tp['y'], dt / 0.4)
    for r0, r1, box in RINGS.get(sc['k'], []):
        if r0 <= t < r1: ring(d, box, CX, CY, t - r0)
    return base

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        for t in [1.5, 5.5, 7.6, 10.7, 12.5, 15.6, 17.5, 19.0, 21.0, 23.5]:
            render(t).save(f'still_{t:05.2f}.jpg', quality=88)
        sys.exit()
    n = int(DUR * FPS)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-ss', str(MUSIC_AT), '-t', str(DUR), '-i', MUSIC,
           '-filter_complex', f'[1:a]volume=0.85,afade=t=in:st=0:d=0.3,afade=t=out:st={DUR - 1.4}:d=1.4[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        pr.stdin.write(render(i / FPS).tobytes())
    pr.stdin.close(); pr.wait()
    print('done', OUT, pr.returncode)

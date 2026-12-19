import json, sys
sys.path.insert(0, '/home/claude/bike26')
import compose_tip as T
from PIL import Image, ImageDraw
W, H = 1000, 1500
NAVY, WHITE, GOLD, ORANGE, MUTED = T.NAVY, T.WHITE, T.GOLD, T.ORANGE, T.MUTED
BLUE = (40, 110, 220); INK2 = (70, 85, 120)
LAB = {'low': 'Under £25', 'mid': '£35–£60', 'exp': 'Over £60'}
f = T.font
def wrap(d, t, fo, mw, n=2):
    out, cur = [], ''
    for w in t.split():
        x = (cur + ' ' + w).strip()
        if d.textlength(x, font=fo) > mw and cur: out.append(cur); cur = w
        else: cur = x
    out.append(cur)
    return out[:n]
def render(key, s, out):
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    lg = Image.open(T.LOGO).convert('RGBA').resize((86, 86), Image.LANCZOS); im.paste(lg, (50, 40), lg)
    d.text((150, 58), 'Gear World', font=f(40, 'ExtraBold'), fill=WHITE)
    d.rounded_rectangle([W - 140, 52, W - 50, 104], radius=26, fill=GOLD); d.text((W - 95, 78), '#ad', font=f(30, 'ExtraBold'), fill=NAVY, anchor='mm')
    yy = 160
    for l in wrap(d, s['title'], f(78, 'ExtraBold'), 900, 2):
        d.text((50, yy), l, font=f(78, 'ExtraBold'), fill=WHITE); yy += 92
    d.text((50, yy + 4), '3 picks, 3 budgets', font=f(44, 'ExtraBold'), fill=GOLD)
    y = yy + 80; ch = 300; gap = 26
    for it in s['items']:
        mid = it['band'] == 'mid'
        d.rounded_rectangle([40, y, W - 40, y + ch], radius=28, fill=WHITE, outline=ORANGE if mid else None, width=8 if mid else 0)
        ph = Image.open(it['photo']).convert('RGB').resize((250, 250), Image.LANCZOS); im.paste(ph, (66, y + 25))
        tx = 340; mw = W - 40 - 30 - tx
        lab = LAB[it['band']]; lw = d.textlength(lab, font=f(26, 'ExtraBold'))
        d.rounded_rectangle([tx, y + 24, tx + lw + 28, y + 62], radius=19, fill=ORANGE if mid else BLUE)
        d.text((tx + 14, y + 43), lab, font=f(26, 'ExtraBold'), fill=NAVY if mid else WHITE, anchor='lm')
        if mid:
            d.text((tx + lw + 44, y + 43), 'the pin opens this one', font=f(24, 'SemiBold'), fill=INK2, anchor='lm')
        ny = y + 76
        for l in wrap(d, it['n'], f(36, 'ExtraBold'), mw, 2):
            d.text((tx, ny), l, font=f(36, 'ExtraBold'), fill=NAVY); ny += 44
        py = y + ch - 118
        d.text((tx, py), it['p'], font=f(58, 'ExtraBold'), fill=NAVY)
        d.text((tx, py + 66), f"at {it['r']} · price checked {it['pc']}", font=f(23, 'SemiBold'), fill=INK2)
        y += ch + gap
    d.text((W / 2, H - 92), 'All three on Gear World · gearworldhub.com', font=f(34, 'ExtraBold'), fill=WHITE, anchor='mm')
    d.text((W / 2, H - 46), 'Prices can change. Sold by the retailers named, not by Gear World.', font=f(24, 'SemiBold'), fill=MUTED, anchor='mm')
    im.save(out, quality=92)
if __name__ == '__main__':
    S = json.load(open('sets.json'))
    import os; os.makedirs('out', exist_ok=True)
    for k, s in S.items(): render(k, s, f'out/{k}.jpg')
    print('done', len(S))

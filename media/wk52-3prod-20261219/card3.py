# Static 3-product end card (Gear World Hub banner style), 1080x1920. 19/12/2026, 3-product rule.
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/wk52/cards')
import editcard as E
from PIL import Image, ImageDraw
F = '/usr/share/fonts/truetype/google-fonts/'
def f(n, s): return E.font(n, s)
GOLD = (247, 168, 35); NAVY = (13, 27, 62); WHITE = (255, 255, 255); LIGHT = (205, 215, 235)
def wrap(d, t, fo, mw):
    out, cur = [], ''
    for w in t.split():
        x = (cur + ' ' + w).strip()
        if d.textlength(x, font=fo) > mw and cur: out.append(cur); cur = w
        else: cur = x
    return out + [cur]
def make(base_path, out, prods, close, fix_slogan=False):
    img = Image.open(base_path).convert('RGB')
    if fix_slogan: img = E.slogan(img)
    img = E.rowfill(img, 395, 1920)
    d = ImageDraw.Draw(img)
    y = 420
    for p in prods:
        ph = Image.open(p['photo']).convert('RGB').resize((280, 280), Image.LANCZOS)
        d.rounded_rectangle([56, y, 56 + 300, y + 300], radius=26, fill=WHITE); img.paste(ph, (66, y + 10))
        tx = 392; mw = 1080 - tx - 40
        fo = f('Poppins-Medium.ttf', 40); ls = wrap(d, p['n'], fo, mw)[:2]
        yy = y + 8
        for l in ls: d.text((tx, yy), l, font=fo, fill=WHITE); yy += 50
        yy += 4
        d.text((tx, yy), p['p'], font=f('Poppins-Bold.ttf', 84), fill=GOLD); yy += 104
        d.text((tx, yy), f"at {p['r']} · {p['site']}", font=f('Poppins-Regular.ttf', 28), fill=LIGHT); yy += 38
        d.text((tx, yy), f"price checked {p['pc']}, may change", font=f('Poppins-Regular.ttf', 28), fill=LIGHT)
        y += 340
    # close line in the gold box (same look as before)
    fo = f('Poppins-Bold.ttf', 44); ls = wrap(d, close, fo, 900); yy = 1450
    for l in ls:
        w = d.textlength(l, font=fo); d.rectangle([540 - w / 2 - 14, yy - 6, 540 + w / 2 + 14, yy + 58], fill=GOLD)
        d.text((540, yy + 26), l, font=fo, fill=NAVY, anchor='mm'); yy += 66
    d.text((540, yy + 60), 'Link in bio · gearworldhub.com', font=f('Poppins-Medium.ttf', 44), fill=WHITE, anchor='mm')
    d.text((540, 1820), '#ad · AI-generated scenes and AI voice', font=f('Poppins-Regular.ttf', 26), fill=(160, 175, 205), anchor='mm')
    img.save(out); print('ok', out)
if __name__ == '__main__':
    P = json.load(open('/home/claude/three/final/products.json'))
    jobs = {'23': ('/home/claude/wk52/vids/new_card23.png', "Don't have baubles? You'll find them on Gear World.", False),
            '24': ('/home/claude/wk52/vids/new_card24.png', "Don't have a dinner set? You'll find it on Gear World.", False),
            '29': ('/home/claude/three/v29/card29_src.png', "Don't have an insulated mug? You'll find it on Gear World.", True)}
    for day, (b, close, fx) in jobs.items():
        pr = [dict(p, photo=f'/home/claude/three/final/{day}_p{i}.jpg') for i, p in enumerate(P[day])]
        make(b, f'card3_{day}.png', pr, close, fx)

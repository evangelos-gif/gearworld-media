# "Dave tries, Sophie saves" recipe reel v3, UK, 1080x1920, 30 fps (14/12/2026, «ΕΓΚΡΙΝΩ FAL £15 ΣΥΝΤΑΓΕΣ ΚΑΘΕΤΑ ΠΛΑΝΑ EP4-12»).
# Talking shots are Kling AI Avatar VERTICAL clips filling the whole screen: no split panel, no gold line, no pasted heads/hands.
# Same voices, same texts and step timings as v1. No commission sentence anywhere (11/12 rule); #ad stays in the chip.
# v4 (19/12/2026): 3-product rule (expensive >£60, cheap £35-60, very cheap £10-25) - card from bike26.
# usage: DAY=20 python3 compose_recipe_v4.py <KEY> <out.mp4> [stills]
import json, os, subprocess, sys
sys.path.insert(0, '/home/claude/bike26')
from PIL import Image, ImageDraw, ImageFilter
import compose_tip as T

W, H, FPS = T.W, T.H, T.FPS
NAVY, GOLD, ORANGE, WHITE = T.NAVY, T.GOLD, T.ORANGE, T.WHITE
END = 2.6
BOX_Y = 900                       # text boxes sit on the chest: face above and pot below stay visible
SEGS = ['D1', 'S1', 'D2', 'S2']

def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())

def frames(src, out):
    if not os.path.isdir(out):
        os.makedirs(out)
        subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={FPS},scale={W}:{H}:flags=lanczos', '-q:v', '3', f'{out}/%04d.jpg'], check=True)
    return [f'{out}/{f}' for f in sorted(os.listdir(out))]

# Where the text box sits. Default: top of the box at y 900 (chest), face above and food below stay visible.
# Where the person holds the food at chest height, the box goes to the bottom of the frame instead.
LOW = {('R2', 'D2'), ('R5', 'D1'), ('R5', 'D2'), ('R10', 'D1'), ('R10', 'D2')}
LOW_Y = 1800

def box_h(lines):
    d = ImageDraw.Draw(Image.new('RGB', (W, 10))); blocks = []
    for text, size, w8 in lines:
        f = T.font(size, w8); blocks.append((T.wrap(d, text, f, 880), int(size * 1.18)))
    return sum(len(b[0]) * b[1] for b in blocks) + 10 * (len(blocks) - 1) + 56

def series_tag(base, ep):
    d = ImageDraw.Draw(base, 'RGBA'); f = T.font(30, 'ExtraBold'); t = f'Dave tries, Sophie saves · Ep {ep}'
    tw = d.textlength(t, font=f)
    d.rounded_rectangle([60, 128, 60 + tw + 40, 128 + 52], radius=26, fill=ORANGE + (235,))
    d.text((60 + 20, 128 + 26), t, font=f, fill=NAVY, anchor='lm')

def talk_box(base, K, g, who, lines, p):
    low = (K, g) in LOW; bh = box_h(lines)
    top = (LOW_Y - bh) if low else BOX_Y
    T.box(base, top, lines, p)
    d = ImageDraw.Draw(base, 'RGBA'); f2 = T.font(32, 'ExtraBold'); w2 = d.textlength(who, font=f2)
    d.rounded_rectangle([40, top - 62, 40 + w2 + 40, top - 10], radius=26, fill=NAVY + (225,))
    d.text((40 + 20, top - 36), who, font=f2, fill=GOLD, anchor='lm')

def end_card3(bg, s, logo, lt):
    base = Image.blend(bg, Image.new('RGB', (W, H), NAVY), 0.72); d = ImageDraw.Draw(base, 'RGBA')
    p = min(1.0, lt / 0.3); lg = logo.resize((300, 300), Image.LANCZOS)
    base.paste(lg, ((W - 300) // 2, 520 + int((1 - p) * 30)), lg)
    d.text((W / 2, 900), 'Gear World', font=T.font(84, 'ExtraBold'), fill=WHITE, anchor='ma')
    d.text((W / 2, 1010), 'gearworldhub.com', font=T.font(52, 'SemiBold'), fill=GOLD, anchor='ma')
    T.box(base, 1150, [(f"Search “{s['what']}” · link in bio", 46, 'ExtraBold')], 1.0)
    d.text((W / 2, 1420), f"Prices checked {s['pc']}. Prices can change.", font=T.font(30, 'Medium'), fill=T.MUTED, anchor='ma')
    T.chip(base)
    return base

def main():
    R = {r['k']: r for fn in ('recipes.json', 'recipes2.json') for r in json.load(open(fn))}; I = json.load(open('vo/info.json'))
    K = sys.argv[1]; OUT = sys.argv[2]; r = R[K]; ep = int(os.environ.get('EP', K[1:]))
    if os.environ.get('PRICE'): r['price'] = os.environ['PRICE']   # today's page price, when the feed changed it
    if os.environ.get('PC'): r['pc'] = os.environ['PC']
    for env, key in (('PSHORT', 'pshort'), ('RETAILER', 'retailer')):
        if os.environ.get(env): r[key] = os.environ[env]
    texts = [r['fail'], r['D2'], r['S2']] + r['steps']
    bad = [w for w in T.BANNED for t in texts if w in t.lower()]
    if bad: raise SystemExit(f'banned words on screen: {bad}')
    segs, t0 = [], 0.0
    for g in SEGS:
        fr = frames(f'k3/{K}{g}.mp4', f'fr3/{K}{g}')
        d = dur(f'kaud/{K}{g}.wav')                        # voice length decides the shot length (Kling pads the end)
        if len(fr) / FPS < d - 0.12: raise SystemExit(f'{K}{g}: clip shorter than voice')
        segs.append((g, t0, t0 + d, fr)); t0 += d
    VOICE_END = t0; DUR = round(VOICE_END + END, 2)
    s1_start = segs[1][1]; steps = [s1_start + x for x in I[K + 'S1']['steps']]
    logo = Image.open(T.LOGO).convert('RGBA')
    bg_end = Image.open(f'scenes/{K}SB.jpg').convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(16))
    PR = json.load(open('/home/claude/three/final/products.json'))[os.environ['DAY']]
    sites = {p['site'] for p in PR}
    pcs = sorted(p['pcd'] for p in PR); d0, d1 = int(pcs[0][8:]), int(pcs[-1][8:])
    pcr = f'{d0} Dec 2026' if d0 == d1 else f'{d0}–{d1} Dec 2026'
    card_s = dict(products=[dict(n=p['n'], p=p['p'], r=p['r'], pc=p['pc'].replace(' 2026', '')) for p in PR],
                  site=sites.pop() if len(sites) == 1 else 'Gear World', what=r['what'], pc=pcr)
    for p in PR:
        bad = [w for w in T.BANNED if w in (p['n'] + ' ' + p['r']).lower()]
        if bad: raise SystemExit(f'banned words on screen: {bad}')
    photo = [Image.open(f"/home/claude/three/final/{os.environ['DAY']}_p{i}.jpg").convert('RGB') for i in range(3)]

    def render(t):
        if t >= VOICE_END: return end_card3(bg_end, card_s, logo, t - VOICE_END)
        g, a, e, fr = segs[-1]
        for s in segs:
            if s[1] <= t < s[2]: g, a, e, fr = s; break
        lt = t - a
        base = Image.open(fr[max(0, min(len(fr) - 1, int(lt * FPS)))]).convert('RGB')
        T.chip(base)
        series_tag(base, ep)
        if g == 'D1':
            talk_box(base, K, g, 'Dave', [(r['fail'] + '?', 58, 'ExtraBold')], min(1, lt / 0.2))
        elif g == 'S1':
            if t < steps[0] - 0.05:
                talk_box(base, K, g, 'Sophie', [("Sophie's fix", 62, 'ExtraBold')], min(1, lt / 0.2))
            else:
                k = max(i for i, st in enumerate(steps) if t >= st - 0.05)
                talk_box(base, K, g, 'Sophie', [(f'Step {k + 1} of 3', 36, 'SemiBold'), (r['steps'][k], 54, 'ExtraBold')], min(1, (t - steps[k] + 0.05) / 0.2))
        elif g == 'D2':
            talk_box(base, K, g, 'Dave', [(r['D2'], 62, 'ExtraBold')], min(1, lt / 0.2))
        else:
            T.box(base, 1105, [(r['S2'], 44, 'ExtraBold')], min(1, lt / 0.2), anchor='bottom')
            T.card(base, card_s, photo, min(1, lt / 0.35))
        return base

    if len(sys.argv) > 3 and sys.argv[3] == 'stills':
        os.makedirs('st4', exist_ok=True)
        for t in [0.3, 1.5, s1_start + 1.0] + [x + 1.0 for x in steps] + [segs[2][1] + 0.6, segs[3][1] + 1.5, VOICE_END + 1.5]:
            render(t).save(f'st4/{K}_{t:05.2f}.jpg', quality=85)
        print('stills', DUR); return
    lst = f'fr3/{K}_alist.txt'
    with open(lst, 'w') as f:
        for g, a, e, fr in segs:
            f.write(f"file '{os.path.abspath(f'kaud/{K}{g}.wav')}'\n")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-ac', '1', '-ar', '44100', f'fr3/{K}_voice.wav'], check=True)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', T.MUSIC, '-i', f'fr3/{K}_voice.wav',
           '-filter_complex', f'[1:a]volume=0.20,afade=t=in:st=0:d=0.3,afade=t=out:st={DUR - 1.4}:d=1.4,apad[m];[2:a]volume=1.0,apad[v];'
                              f'[m][v]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-t', str(DUR), '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): pr.stdin.write(render(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('done', OUT, DUR, pr.returncode)

if __name__ == '__main__':
    main()

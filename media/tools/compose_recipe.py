# "Dave tries, Sophie saves" recipe reel, UK, 1080x1920, 30 fps.
# Timeline: D1 Dave's fail -> S1 Sophie's fix (3 steps) -> D2 Dave's result -> S2 Sophie + product card -> end card (no voice).
# Every voiced second is a talking clip where the speaker's mouth moves (rule 10 Dec 2026).
# usage: python3 compose_recipe.py <KEY> <out.mp4> [stills]
import json, os, subprocess, sys
sys.path.insert(0, '/home/claude/tips')
from PIL import Image, ImageDraw, ImageFilter
import compose_tip as T

W, H, FPS = T.W, T.H, T.FPS
NAVY, GOLD, ORANGE, WHITE = T.NAVY, T.GOLD, T.ORANGE, T.WHITE
END = 2.6
HEAD_Y, HEAD_H = 200, 700          # talking head panel (landscape clip, full width)
FOOD_Y = HEAD_Y + HEAD_H            # food panel below it: the dish from the scene picture, no face
FOOD_H = H - FOOD_Y
SEGS = ['D1', 'S1', 'D2', 'S2']


def frames(src, out):
    if not os.path.isdir(out):
        os.makedirs(out)
        subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={FPS},scale={W}:{HEAD_H}:flags=lanczos', '-q:v', '3', f'{out}/%04d.jpg'], check=True)
    return [f'{out}/{f}' for f in sorted(os.listdir(out))]


def series_tag(base, ep, who):
    d = ImageDraw.Draw(base, 'RGBA'); f = T.font(30, 'ExtraBold'); t = f'Dave tries, Sophie saves · Ep {ep}'
    tw = d.textlength(t, font=f)
    d.rounded_rectangle([60, 128, 60 + tw + 40, 128 + 52], radius=26, fill=ORANGE + (235,))
    d.text((60 + 20, 128 + 26), t, font=f, fill=NAVY, anchor='lm')
    if who:   # who is speaking, bottom-left above the boxes
        f2 = T.font(32, 'ExtraBold'); w2 = d.textlength(who, font=f2)
        d.rounded_rectangle([40, FOOD_Y - 72, 40 + w2 + 40, FOOD_Y - 20], radius=26, fill=NAVY + (225,))
        d.text((40 + 20, FOOD_Y - 46), who, font=f2, fill=GOLD, anchor='lm')


def main():
    R = {r['k']: r for fn in ('recipes.json', 'recipes2.json') for r in json.load(open(fn))}; I = json.load(open('vo/info.json'))
    K = sys.argv[1]; OUT = sys.argv[2]; r = R[K]; ep = int(os.environ.get('EP', K[1:]))
    texts = [r['fail'], r['D2'], r['S2'], r['pshort'], r['retailer'], r['site']] + r['steps']
    bad = [w for w in T.BANNED for t in texts if w in t.lower()]
    if bad: raise SystemExit(f'banned words on screen: {bad}')
    segs, t0 = [], 0.0
    for g in SEGS:
        fr = frames(f'talk/{K}{g}.mp4', f'fr/{K}{g}')
        segs.append((g, t0, t0 + len(fr) / FPS, fr)); t0 += len(fr) / FPS
    VOICE_END = t0; DUR = round(VOICE_END + END, 2)
    s1_start = segs[1][1]; steps = [s1_start + x for x in I[K + 'S1']['steps']]
    photo = Image.open(f'photos/{K}.jpg').convert('RGB') if r.get('photo_ok', True) else None; logo = Image.open(T.LOGO).convert('RGBA')
    bg_end = Image.open(f'scenes/{K}SB.jpg').convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(16))
    def food_crop(key):
        im = Image.open(f'scenes/{K}{key}.jpg').convert('RGB'); im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
        y0 = min(int(0.47 * im.height), im.height - FOOD_H); return im.crop((0, y0, W, y0 + FOOD_H))
    FOOD = {'DA': food_crop('DA'), 'SB': food_crop('SB')}
    card_s = dict(pshort=r['pshort'], price=r['price'], retailer=r['retailer'], pc=r['pc'], site=r['site'], what=r['what'])

    def render(t):
        if t >= VOICE_END: return T.end_card(bg_end, card_s, logo, t - VOICE_END)
        g, a, e, fr = segs[-1]
        for s in segs:
            if s[1] <= t < s[2]: g, a, e, fr = s; break
        lt = t - a; head = Image.open(fr[max(0, min(len(fr) - 1, int(lt * FPS)))]).convert('RGB')
        base = Image.new('RGB', (W, H), NAVY)
        src = FOOD['DA'] if g == 'D1' else FOOD['SB']
        z = 1.0 + 0.07 * min(1.0, lt / max(1.0, e - a))            # slow push-in on the dish
        zw, zh = int(W / z), int(FOOD_H / z); ox, oy = (W - zw) // 2, (FOOD_H - zh) // 2
        food = src.crop((ox, oy, ox + zw, oy + zh)).resize((W, FOOD_H), Image.BILINEAR)
        if g == 'S2': food = food.filter(ImageFilter.GaussianBlur(10))
        base.paste(food, (0, FOOD_Y)); base.paste(head, (0, HEAD_Y))
        dd = ImageDraw.Draw(base); dd.line([(0, FOOD_Y), (W, FOOD_Y)], fill=GOLD, width=6)
        T.chip(base)
        if g == 'D1':
            series_tag(base, ep, 'Dave'); T.box(base, FOOD_Y + 30, [(r['fail'] + '?', 58, 'ExtraBold')], min(1, lt / 0.2))
        elif g == 'S1':
            series_tag(base, ep, 'Sophie')
            if t < steps[0] - 0.05:
                T.box(base, FOOD_Y + 30, [("Sophie's fix", 62, 'ExtraBold')], min(1, lt / 0.2))
            else:
                k = max(i for i, st in enumerate(steps) if t >= st - 0.05)
                T.box(base, FOOD_Y + 30, [(f'Step {k + 1} of 3', 36, 'SemiBold'), (r['steps'][k], 54, 'ExtraBold')], min(1, (t - steps[k] + 0.05) / 0.2))
        elif g == 'D2':
            series_tag(base, ep, 'Dave'); T.box(base, FOOD_Y + 30, [(r['D2'], 62, 'ExtraBold')], min(1, lt / 0.2))
        else:
            series_tag(base, ep, 'Sophie')
            T.box(base, FOOD_Y + 30, [(r['S2'], 46, 'ExtraBold')], min(1, lt / 0.2))
            T.card(base, card_s, photo, min(1, lt / 0.35))
        return base

    if len(sys.argv) > 3 and sys.argv[3] == 'stills':
        for t in [1.5, s1_start + 1.0] + [x + 1.0 for x in steps] + [segs[2][1] + 0.6, segs[3][1] + 1.5, VOICE_END + 1.5]:
            render(t).save(f'st_{K}_{t:05.2f}.jpg', quality=85)
        print('stills', DUR); return
    lst = f'fr/{K}_alist.txt'
    with open(lst, 'w') as f:
        for g, a, e, fr in segs:
            wav = f'fr/{K}{g}_a.wav'
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'talk/{K}{g}.mp4', '-vn', '-ac', '1', '-ar', '44100', '-af', f'apad=whole_dur={e - a:.4f}', '-t', f'{e - a:.4f}', wav], check=True)
            f.write(f"file '{os.path.abspath(wav)}'\n")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-ac', '1', '-ar', '44100', f'fr/{K}_voice.wav'], check=True)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', T.MUSIC, '-i', f'fr/{K}_voice.wav',
           '-filter_complex', f'[1:a]volume=0.20,afade=t=in:st=0:d=0.3,afade=t=out:st={DUR - 1.4}:d=1.4,apad[m];[2:a]volume=1.0,apad[v];'
                              f'[m][v]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-t', str(DUR), '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): pr.stdin.write(render(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('done', OUT, DUR, pr.returncode)


if __name__ == '__main__':
    main()

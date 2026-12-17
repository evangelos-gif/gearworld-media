# "The Gear World app is on iPhone & Android" reel, UK, 1080x1920, 30 fps, 12 s, no AI, no voice (17/12/2026, chat 2).
# Real App Store screenshots (gear-world-code, claude/app-via-1217, app/brand/store/ios-screenshots/*-en-*), brand track 26/11.
# usage: python3 make_app_video.py out.mp4 [stills]
import subprocess, sys
sys.path.insert(0, '/home/claude/tips')
from PIL import Image, ImageDraw, ImageFilter
import compose_tip as T

W, H, FPS, DUR = 1080, 1920, 30, 12.0
NAVY, GOLD, WHITE, MUTED = T.NAVY, T.GOLD, T.WHITE, T.MUTED
SHOTS = ['en-1-home', 'en-2-search', 'en-3-product', 'en-5-world']
HOOK, SH, XF = 2.4, 1.8, 0.25
END0 = HOOK + SH * len(SHOTS)          # 9.6
MUSIC = '/home/claude/gearworld-media/media/audio/gearworld-brand-track-20261126.mp3'

icon = Image.open('/home/claude/appios/icon.png').convert('RGBA')
logo = Image.open(T.LOGO).convert('RGBA')

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=r, fill=255)
    out = im.convert('RGBA'); out.putalpha(m); return out

SH_H = 1600; SH_W = round(1206 * SH_H / 2622)
shots = [rounded(Image.open(f'/home/claude/appios/shots/{n}.jpg').convert('RGB').resize((SH_W, SH_H), Image.LANCZOS), 46) for n in SHOTS]
shadow = Image.new('RGBA', (SH_W + 80, SH_H + 80), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle([40, 52, SH_W + 40, SH_H + 52], radius=46, fill=(0, 0, 0, 120))
shadow = shadow.filter(ImageFilter.GaussianBlur(18))

def bg():
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    for y in range(0, H, 8): d.rectangle([0, y, W, y + 8], fill=(11, 21 + y // 160, 48 + y // 40))
    return im
BG = bg()

def text_c(d, y, s, size, fill, w8='ExtraBold'):
    f = T.font(size, w8); x = (W - d.textlength(s, font=f)) / 2; d.text((x, y), s, font=f, fill=fill)

def chip(im):
    d = ImageDraw.Draw(im, 'RGBA'); f = T.font(44, 'Bold'); s = '#ad · Gear World app'
    d.rounded_rectangle([36, 40, 36 + d.textlength(s, font=f) + 52, 118], radius=30, fill=(0, 0, 0, 150))
    d.text((62, 52), s, font=f, fill=WHITE)

def paste_icon(im, cx, cy, size):
    ic = rounded(icon.resize((size, size), Image.LANCZOS).convert('RGB'), int(size * 0.225)); im.paste(ic, (int(cx - size / 2), int(cy - size / 2)), ic)

def hook(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    a = ease(t / 0.5)
    if a > 0: text_c(d, 430 + int((1 - a) * 30), 'Gift hunting', 96, WHITE); text_c(d, 545 + int((1 - a) * 30), 'on your phone?', 96, WHITE)
    p = ease((t - 0.9) / 0.5)
    if p > 0:
        paste_icon(im, W / 2, 980, int(330 * (0.6 + 0.4 * p)))
        d = ImageDraw.Draw(im)
        text_c(d, 1230, 'The Gear World app', 84, GOLD); text_c(d, 1335, 'is on iPhone & Android', 76, GOLD)
    return im

def shot_frame(i, t):
    im = BG.copy(); z = 1.0 + 0.04 * (t / SH)
    s = shots[i].resize((int(SH_W * z), int(SH_H * z)), Image.BILINEAR)
    x = (W - s.size[0]) // 2; y = 150 + (SH_H - s.size[1]) // 2
    im.paste(shadow, (x - 40, y - 40), shadow); im.paste(s, (x, y), s)
    d = ImageDraw.Draw(im)
    text_c(d, 1812, 'Screens from our App Store page. Prices shown are examples.', 30, MUTED, 'Medium')
    return im

def end(t):
    im = BG.copy(); a = ease(t / 0.4); d = ImageDraw.Draw(im)
    paste_icon(im, W / 2, 470, int(300 * (0.85 + 0.15 * a)))
    d = ImageDraw.Draw(im)
    text_c(d, 700, 'Free on iPhone & Android', 78, GOLD)
    text_c(d, 805, 'App Store · Google Play', 64, WHITE, 'Bold')
    text_c(d, 960, 'Search “Gear World”', 70, WHITE)
    text_c(d, 1110, "Don't have the app yet?", 52, MUTED, 'Bold')
    text_c(d, 1180, "You'll find it on the App Store and Google Play.", 44, MUTED, 'Bold')
    lg = logo.resize((150, 150), Image.LANCZOS); im.paste(lg, (W // 2 - 75, 1420), lg)
    d = ImageDraw.Draw(im); text_c(d, 1590, 'gearworldhub.com', 54, WHITE, 'Bold')
    text_c(d, 1665, 'We compare retailers. We don’t sell products.', 34, MUTED, 'Medium')
    return im

def render(t):
    if t < HOOK: im = hook(t)
    elif t < END0:
        k = int((t - HOOK) // SH); lt = t - HOOK - k * SH; im = shot_frame(k, lt)
        if lt < XF:
            prev = hook(HOOK - 0.001) if k == 0 else shot_frame(k - 1, SH)
            im = Image.blend(prev, im, lt / XF)
    else:
        lt = t - END0; im = end(lt)
        if lt < XF: im = Image.blend(shot_frame(len(SHOTS) - 1, SH), im, lt / XF)
    chip(im); return im

def main():
    out = sys.argv[1]
    if len(sys.argv) > 2:
        for s in (1.8, 4.0, 7.5, 11.0): render(s).save(f'/home/claude/appios/still_{s}.jpg', quality=85)
        return
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-ss', '0', '-t', str(DUR), '-i', MUSIC,
                           '-filter_complex', f'[1:a]afade=t=in:d=0.4,afade=t=out:st={DUR - 1.2}:d=1.2,loudnorm=I=-16:TP=-1.5:LRA=11[a]',
                           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): pr.stdin.write(render(i / FPS).tobytes())
    pr.stdin.close(); pr.wait(); print('done', out, pr.returncode)

if __name__ == '__main__': main()

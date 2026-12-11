# "Why Gear World" v3: as v2, but Sophie is always seen speaking when her voice plays (rule 10 Dec 2026).
# 3.6-6.8: solo Sophie, lip-synced to her line. Phone / codes / end card: a round "Sophie" bubble, lip-synced to the same voice.
import os, subprocess, sys
from PIL import Image, ImageDraw
import compose_why_ds as b
import compose_why_ds2 as v2

W, H, FPS, DUR = 1080, 1920, 30, v2.DUR
FIX = '/home/claude/fix'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'why_ds_v3.mp4'
D = 240                                     # bubble diameter
BX, BY = W - 70 - D, 1630                   # bubble top-left
BUBS = [(6.8, 16.6, 'bub1'), (16.6, 23.8, 'bub2'), (27.2, DUR, 'bub3')]


def frames_dir(src, out, vf):
    if not os.path.isdir(out):
        os.makedirs(out)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-vf', vf, '-q:v', '3', f'{out}/%04d.jpg'], check=True)
    return sorted(os.listdir(out))


S1 = frames_dir(f'{FIX}/ads1_ls.mp4', 'frS1', f'fps={FPS},scale={W}:{H}')
BF = {k: frames_dir(f'{FIX}/{k}_ls.mp4', f'fr_{k}', f'fps={FPS},crop=300:300:210:320,scale={D}:{D}') for _, _, k in BUBS}
MASK = Image.new('L', (D, D), 0); ImageDraw.Draw(MASK).ellipse([0, 0, D - 1, D - 1], fill=255)


def pick(lst, folder, lt):
    i = max(0, min(len(lst) - 1, int(lt * FPS))); return Image.open(f'{folder}/{lst[i]}').convert('RGB')


def bubble(base, fr, a=1.0):
    d = ImageDraw.Draw(base, 'RGBA')
    d.ellipse([BX - 9, BY - 9, BX + D + 9, BY + D + 9], fill=b.GOLD + (int(255 * a),))
    if a >= 1: base.paste(fr, (BX, BY), MASK)
    else: base.paste(Image.blend(base.crop((BX, BY, BX + D, BY + D)), fr, a), (BX, BY), MASK)
    f = b.font(34, 'ExtraBold'); lab = 'Sophie'; tw = d.textlength(lab, font=f); cx = BX + D / 2
    d.rounded_rectangle([cx - tw / 2 - 20, BY - 34, cx + tw / 2 + 20, BY + 14], radius=24, fill=b.NAVY + (int(240 * a),))
    d.text((cx, BY - 29), lab, font=f, fill=b.GOLD + (int(255 * a),), anchor='ma')


def render(t):
    if 3.6 <= t < 6.8:                                   # Sophie alone, speaking (lip-synced)
        lt = t - 3.6; base = pick(S1, 'frS1', lt); b.chip(base)
        b.box(base, 200, [('Sophie:', 40, 'SemiBold'), ('“Love, stop. Try Gear World.”', 52, 'ExtraBold')], min(1, lt / 0.2))
        return base
    base = v2.render(t)
    for a, e, k in BUBS:
        if a <= t < e:
            lt = t - a; bubble(base, pick(BF[k], f'fr_{k}', lt), min(1.0, lt / 0.2) if a != 16.6 and a != 6.8 else 1.0)
    return base


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        for t in [2.0, 4.5, 8.0, 11.0, 15.0, 18.0, 21.0, 25.0, 29.0]:
            render(t).save(f's3_{t:05.2f}.jpg', quality=88)
        sys.exit()
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', 'brand.mp3', '-i', 'vo/voice_mix.wav',
           '-filter_complex', f'[1:a]volume=0.26,afade=t=in:st=0:d=0.3,afade=t=out:st=28.6:d=1.4,apad[m];[2:a]volume=1.0,apad[v];'
                              f'[m][v]amix=inputs=2:duration=longest:normalize=0,atrim=0:{DUR},loudnorm=I=-15:TP=-1.5:LRA=11[a]',
           '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-t', str(DUR), '-movflags', '+faststart', OUT]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): pr.stdin.write(render(i / FPS).convert('RGB').tobytes())
    pr.stdin.close(); pr.wait(); print('done', OUT, pr.returncode)

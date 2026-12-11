# Tighten pauses in the R5-R12 voice clips, find the step starts in S1, and pad a copy for Runway (_rw.mp3, at least 2.0 s).
import json, sys, subprocess
sys.path.insert(0, '/home/claude/tips')
import numpy as np
from vo_proc_lib import load, save, silences, tighten, SR
R = json.load(open('recipes2.json')); info = json.load(open('vo/info.json'))
for r in R:
    k = r['k']
    for seg in ['D1', 'S1', 'D2', 'S2']:
        a = tighten(load(f'vo/{k}{seg}.mp3'), 0.34 if seg == 'S1' else 0.3)
        save(f'vo/{k}{seg}_t.wav', a); du = len(a) / SR; d = dict(dur=round(du, 3))
        if seg == 'S1':
            sil = [s1 for s0, s1 in silences(a) if 0.2 < s0 < du - 0.2]
            parts = [r['intro']] + r['spoken_steps']; tot = sum(len(p) + 1 for p in parts); acc = 0; starts = []
            for p in parts[:-1]:
                acc += len(p) + 1; est = acc / tot * du
                starts.append(min(sil, key=lambda c: abs(c - est)) if sil else est)
            d['steps'] = [round(x, 2) for x in starts]
        rw = round(max(2.0, du + 0.25), 2); d['rw_dur'] = rw
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'vo/{k}{seg}_t.wav', '-af', f'apad=whole_dur={rw}',
                        '-ar', '44100', '-ac', '1', '-b:a', '128k', f'vo/{k}{seg}_rw.mp3'], check=True)
        info[k + seg] = d
json.dump(info, open('vo/info.json', 'w'), indent=1)
for k in [r['k'] for r in R]:
    print(k, {s: info[k + s] for s in ['D1', 'S1', 'D2', 'S2']})

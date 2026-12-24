# finished frames -> frames without boiling grain. python3 clean.py FILMDIR FRAMES OUT [r=2] [full=1] : common/stab.py over every shot, never across a cut
import sys, os, glob, re; import cv2, numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.abspath(sys.argv[1])]
def one(a):
    import stab
    cv2.setNumThreads(1); ks, todo, idx, out, r = a; I = {}
    for k in todo:
        if os.path.exists(f'{out}/f{k:05d}.jpg'): continue
        j = ks.index(k); q = ks[max(0, j - r):j + r + 1]; I = {x: I[x] if x in I else cv2.imread(idx[x]) for x in q}; cv2.imwrite(f'{out}/f{k:05d}.jpg', stab.stab([I[x] for x in q], q.index(k), r), [cv2.IMWRITE_JPEG_QUALITY, 97, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
if __name__ == '__main__':
    kw = dict(a.split('=') for a in sys.argv[4:]); src, out = sys.argv[2:4]; os.makedirs(out, exist_ok=True); idx = {int(re.findall(r'f(\d+)', os.path.basename(f))[0]): f for f in glob.glob(f'{src}/f[0-9]*.*')}
    import importlib.util as U; t = open(f'{sys.argv[1]}/shots.txt').read().split() if os.path.exists(f'{sys.argv[1]}/shots.txt') else None
    if t is None: import film; t = [n for _, n, _ in film.frames('full' in kw)]
    runs = []; [runs.append([n, []]) for i, n in enumerate(t) if (i == 0 or t[i - 1] != n)]; q = -1
    for i, n in enumerate(t):
        if i == 0 or t[i - 1] != n: q += 1
        if i in idx: runs[q][1].append(i)
    J = [(ks, ks[i:i + 12], idx, out, int(kw.get('r', 2))) for _, ks in runs for i in range(0, len(ks), 12) if ks]
    from multiprocessing import get_context
    with get_context('spawn').Pool(int(kw.get('p', 4))) as p: list(p.imap_unordered(one, J))
    print('clean', len(glob.glob(f'{out}/f*.jpg')), 'of', len(t))

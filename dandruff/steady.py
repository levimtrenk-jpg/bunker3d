# anti-flicker pass, one shot at a time (never across a cut): python3 steady.py RAW_DIR OUT_DIR [tag,tag]   -> OUT_DIR/tag_0000.png
import sys, os, glob, re, cv2; from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../common"); import stab
A, B = sys.argv[1:3]; ONLY = sys.argv[3].split(",") if len(sys.argv) > 3 else None; os.makedirs(B, exist_ok=True); cv2.setNumThreads(1)
import numpy as np
def up(X, W=1080):          # small frames: clean enlargement and a halo-free sharpening (new detail never leaves the range of its surroundings by more than a little)
    h, w = X.shape[:2]; H = round(h * W / w / 2) * 2; Y = cv2.resize(X, (W, 1920 if abs(H - 1920) < 6 else H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); g = lambda s_: cv2.GaussianBlur(Y, (0, 0), s_)
    Z = Y + 0.95 * (Y - g(1.3)) + 0.45 * (Y - g(2.6)) + 0.10 * (Y - g(9)); k5 = np.ones((5, 5), np.uint8); lo, hi = cv2.erode(Y, k5), cv2.dilate(Y, k5); m = (hi - lo) * .10 + 1.5
    return np.clip(np.minimum(np.maximum(Z, lo - m), hi + m), 0, 255).astype(np.uint8)
S = {}
for f in sorted(glob.glob(A + "/*_????.*g")): S.setdefault(re.match(r"(.+)_\d{4}\.", os.path.basename(f))[1], []).append(f)
def one(a):
    t, k = a; F = S[t]; o = f"{B}/{os.path.splitext(os.path.basename(F[k]))[0]}.png"; new = max(map(os.path.getmtime, F[max(0, k - 2):k + 3]))
    if os.path.exists(o) and os.path.getmtime(o) > new: return
    lo = max(0, k - 2); I = [cv2.imread(x) for x in F[lo:k + 3]]; q_ = I[k - lo].shape[1::-1]; I = [i_ if i_.shape[1::-1] == q_ else cv2.resize(i_, q_, interpolation=cv2.INTER_CUBIC) for i_ in I]; X = stab.stab(I, k - lo, 2); X = up(X) if max(X.shape) < 1900 else X; cv2.imwrite(o, X, [cv2.IMWRITE_PNG_COMPRESSION, 2])
if __name__ == "__main__":
    J = [(t, k) for t in S if not ONLY or t in ONLY for k in range(len(S[t]))]
    with Pool(int(os.environ.get("PAR", "4"))) as p: list(p.imap_unordered(one, J, chunksize=2))
    print("steady", len(J))

# anti-flicker pass, one shot at a time (never across a cut): python3 steady.py RAW_DIR OUT_DIR [tag,tag]   -> OUT_DIR/tag_0000.png
import sys, os, glob, re, cv2; from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/../common"); import stab
A, B = sys.argv[1:3]; ONLY = sys.argv[3].split(",") if len(sys.argv) > 3 else None; os.makedirs(B, exist_ok=True); cv2.setNumThreads(1)
S = {}
for f in sorted(glob.glob(A + "/*_????.*g")): S.setdefault(re.match(r"(.+)_\d{4}\.", os.path.basename(f))[1], []).append(f)
def one(a):
    t, k = a; F = S[t]; o = f"{B}/{os.path.splitext(os.path.basename(F[k]))[0]}.png"; new = max(map(os.path.getmtime, F[max(0, k - 2):k + 3]))
    if os.path.exists(o) and os.path.getmtime(o) > new: return
    lo = max(0, k - 2); I = [cv2.imread(x) for x in F[lo:k + 3]]; cv2.imwrite(o, stab.stab(I, k - lo, 2), [cv2.IMWRITE_PNG_COMPRESSION, 2])
if __name__ == "__main__":
    J = [(t, k) for t in S if not ONLY or t in ONLY for k in range(len(S[t]))]
    with Pool(int(os.environ.get("PAR", "4"))) as p: list(p.imap_unordered(one, J, chunksize=2))
    print("steady", len(J))

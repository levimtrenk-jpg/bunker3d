# frames + patches -> the four finished files with cover, checks, YouTube and viewing copies.  python3 finish.py FRAMES PATCHES he|tr|en|entr ...
import sys, os, subprocess, json; D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, D + '/../common', '/mnt/project-files/covers']; from PIL import Image
FR, PT = sys.argv[1:3]; P = '/mnt/project-files'
OUT = dict(he=(f'{P}/qr-code/סרטון סופי/קרוע ועדיין עובד.mp4', ('קוד QR קרוע', 'איך הוא נסרק?'), 95, 1180), tr=(f'{P}/qr-code/סרטון סופי/טרייל-הוק-שונה.mp4', ('הקוד הזה', 'גונב לכם כסף'), 'T', 1000), en=(f'{P}/english/qr/qr-EN.mp4', ('RIPPED QR CODE', 'How does it scan?'), 95, 1180), entr=(f'{P}/english/qr/qr-trial-EN.mp4', ('THIS CODE', 'steals your money'), 'T', 1000))
import make_cover_center as MC, patch as PA, film_times as FT
sh = lambda *a: subprocess.run(a, check=True)
for v in sys.argv[3:]:
    f, title, k, cy = OUT[v]; os.makedirs(os.path.dirname(f), exist_ok=True); env = dict(os.environ, **({'EN': '1', 'PATCH': PT} if v.startswith('en') else {}), **({'TRIAL': '1'} if v.endswith('tr') else {})); raw = f'/tmp/q/fin_{v}.mp4'; subprocess.run([sys.executable, D + '/compose.py', FR, raw], env=env, check=True)
    k = FT.TR0 * 30 + 14 if k == 'T' else k; n = next(x for x in (f'{FR}/f{k:04d}.jpg', f'{FR}/f{k:04d}.png') if os.path.exists(x)); im = Image.open(n).convert('RGB'); im = PA.lay(im, PA.index(PT).get(f'f{k:04d}', [])) if v.startswith('en') else im; im.save(f'/tmp/q/cf_{v}.png'); cov = f'/tmp/q/cover_{v}.jpg'; MC.make(f'/tmp/q/cf_{v}.png', *title, cov, cy); MC.prepend_cover(cov, raw, f'/tmp/q/up_{v}.mp4'); sh('cp', f'/tmp/q/up_{v}.mp4', f); print('OK', f, os.path.getsize(f) >> 20, 'MB', flush=True)

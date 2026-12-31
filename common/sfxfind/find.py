# finds CC0 recordings on Freesound (licence filter) and saves the public previews.  python3 find.py OUT "q1|q2|..." N
import sys, re, os, json, time, urllib.request, urllib.parse, html
O, Q, N = sys.argv[1], sys.argv[2].split('|'), int(sys.argv[3]); os.makedirs(O, exist_ok=True); M = []
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()
for q in Q:
    try: h = get('https://freesound.org/search/?' + urllib.parse.urlencode({'q': q, 'f': 'license:"Creative Commons 0" duration:[0.2 TO 25]', 's': 'Rating (highest first)'})).decode('utf8', 'ignore')
    except Exception as e: print('FAIL', q, e); continue
    n = 0
    for b in re.findall(r'<div[^>]*class="bw-player"[^>]*>', h.replace('\n', ' ')):
        a = dict(re.findall(r'data-([\w-]+)="([^"]*)"', b)); u = a.get('mp3') or a.get('ogg'); i = a.get('sound-id')
        if not u: continue
        slug = re.sub(r'\W+', '_', q); f = f'{slug}_{n}_{i}.mp3'
        try: open(f'{O}/{f}', 'wb').write(get(html.unescape(u)))
        except Exception as e: print('dl', e); continue
        M.append(f"{f}\t{html.unescape(a.get('title', ''))}\t{a.get('duration')}\thttps://freesound.org/s/{i}/\tCC0 (search filter)"); n += 1; time.sleep(.4)
        if n >= N: break
    print(q, n, len(h), h.count('Creative Commons 0'))
open(f'{O}/MANIFEST.tsv', 'a').write('\n'.join(M) + '\n')

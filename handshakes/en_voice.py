# English narration on the Hebrew picture: ONE take (Marcus, eleven_v4), each sentence laid at its Hebrew line, cut only in real pauses (common/narration.py)
# python3 en_voice.py  -> voice_en.wav, voice_en_trial.wav, words_en.json
import sys, os, json, wave, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D + '/../common'); import narration as NR
LN = [(0.0, 2.96, 'A letter vanished in 1967,'), (3.04, 5.36, 'and proved something crazy about all of us.'), (5.76, 11.12, 'An American researcher named Stanley Milgram gave letters to ordinary people in the middle of America.'),
      (11.52, 15.28, 'Each letter had to reach one man, who lived in a faraway city.'), (15.68, 17.20, "You couldn't send it to him directly."), (17.52, 20.88, 'You could only pass it to a friend, who might be closer to him.'),
      (21.28, 25.84, 'And that friend passes it to his friend, and another friend, and another.'), (25.92, 27.92, 'Most letters got lost on the way.'), (28.24, 31.44, 'The rest arrived in about six steps.'), (31.48, 31.92, 'How?'),
      (32.48, 36.48, 'You know about a hundred people, and each of them knows another hundred.'), (36.80, 38.08, "That's already ten thousand."), (38.48, 45.60, 'So through that one friend who knows everyone, in about six friends, you can reach almost anyone on Earth.'),
      (46.00, 48.10, 'We explain something new every day. Follow!')]
x = NR.load(D + '/voice_en_raw.mp3'); W = json.load(open(D + '/en_raw_words.json'))
parts, words, J = NR.fit(x, W, LN, late=.45); NR.no_overlap(parts)
v = np.zeros(int(49 * NR.SR))
for z, s in parts: i = int(s * NR.SR); v[i:i + len(z)] += z[:len(v) - i]
def wr(p, y): w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(NR.SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
wr(D + '/voice_en.wav', v); fl = {'We', 'explain', 'something', 'new', 'every', 'day.', 'Follow!'}; fi = min(i for i, w in enumerate(words) if w[2] == 'We')
t = NR.load(D + '/voice_en_trial_raw.mp3'); wr(D + '/voice_en_trial.wav', t)
json.dump({'words': [[a, b, w, i >= fi] for i, (a, b, w) in enumerate(words)], 'trial': [[.16, .32, 'One'], [.48, .64, 'letter'], [.8, .96, 'passed'], [1.12, 1.28, 'through'], [1.36, 1.6, 'six'], [1.68, 2.48, 'strangers,']]}, open(D + '/words_en.json', 'w'))
print('pieces', len(parts), 'last word', words[-1])

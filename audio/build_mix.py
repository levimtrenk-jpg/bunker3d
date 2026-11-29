#!/usr/bin/env python3
"""Build audio/final.flac: narration + sound design.

Usage:  python3 audio/build_mix.py <narration.mp3|wav> [--duration 44.0]

Every cue is a real CC0 recording from sfxlib/cc0 (see sfxlib/cc0/MANIFEST.tsv),
never a synthesized tone.  The only synthesized layer is the room bed: a single
continuous brown-noise wash, because looping a real ambience recording leaves an
audible seam every few seconds.

Three loudness tiers, as the style rulebook sets out:
  HERO   -18 dBFS  the four story beats
  ACTION -27 dBFS  things we actually see happen
  BED    -46 dBFS  the room, barely there
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, 'sfxlib', 'cc0', 'oga')
HERO, ACTION, SOFT, BED = -18.0, -27.0, -33.0, -46.0


def ev():
    """Read the event times straight out of score.js, so sound cannot drift from picture."""
    out = subprocess.run(
        ['node', '-e', "const s=require('./score.js');"
                       "console.log(JSON.stringify({ev:s.ev,dur:s.DURATION,lines:s.LINES}))"],
        cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def cues(e, dur):
    """file, at (s), gain (dBFS), speed, fade-in, fade-out, trim"""
    E = e['ev']
    c = [
        # ---- HERO: the four beats the story turns on
        ('sfx100v2_air_01',      E['zoom'] - 0.30, HERO - 2, 1.25, 0.02, 0.55, 1.6),   # into the skin
        ('sfx100v2_metal_05',    E['slice'] - 0.90, ACTION, 0.80, 0.25, 0.30, 1.1),    # the blade travelling
        ('sfx100v2_metal_hit_01', E['slice'],      HERO,    1.35, 0.00, 0.22, 0.45),   # the cut
        ('sfx100v2_door_03',     E['y1928'] - 0.22, HERO - 3, 0.72, 0.04, 1.40, 2.2),  # the jump back in time
        ('hit_02',               E['end'] - 0.12,  HERO - 4, 0.62, 0.01, 1.10, 1.6),   # the last line lands

        # ---- ACTION: what is visibly happening
        ('sfx100v2_misc_11',     E['tipShot'] + 0.10, SOFT + 2,  1.30, 0.01, 0.25, 0.35),  # the point is marked
        ('paper_03',             E['slice'] + 0.16, SOFT - 3, 1.40, 0.00, 0.30, 0.40), # the tip falling
        ('sfx100v2_air_02',      E['regrow'] + 0.25, SOFT + 3, 0.55, 0.60, 1.80, 3.0), # growing back
        ('sfx100v2_air_03',      E['dead'] - 0.25, SOFT + 4,      0.85, 0.10, 0.70, 1.6),  # out of the archive
    ]
    # the micrometer closing once per man measured, and a page turn for each row written
    span = E['dead'] - E['y1928']
    for i in range(4):
        t0 = E['y1928'] + span * (i + 0.17) / 4.0
        c.append(('switch_01', t0, ACTION - 4, 1.0, 0.0, 0.12, 0.26))
        c.append(('paper_02', t0 + 0.42, SOFT - 4, 1.15, 0.0, 0.30, 0.50))
    return c


def main():
    if len(sys.argv) < 2:
        sys.exit('usage: build_mix.py <narration audio>')
    vo = os.path.abspath(sys.argv[1])
    e = ev()
    dur = float(sys.argv[sys.argv.index('--duration') + 1]) if '--duration' in sys.argv else e['dur']

    ins, filt, mixn = ['-i', vo], [], []
    # 1. the narration: warm EQ, gentle compression, a 13 ms room reflection
    filt.append('[0:a]highpass=f=70,equalizer=f=160:t=q:w=1.0:g=2.5,'
                'equalizer=f=3300:t=q:w=1.4:g=-2.2,equalizer=f=8000:t=q:w=1.2:g=1.5,'
                'acompressor=threshold=-18dB:ratio=3:attack=12:release=180,'
                'aecho=0.9:0.25:13:0.05,aformat=sample_rates=48000:channel_layouts=mono[vo]')
    mixn.append('[vo]')

    # 2. one continuous brown-noise room, never a looped recording
    ins += ['-f', 'lavfi', '-t', str(dur),
            '-i', 'anoisesrc=color=brown:amplitude=0.6:sample_rate=48000']
    filt.append(f'[1:a]lowpass=f=320,volume={BED}dB,'
                f'afade=t=in:st=0:d=1.2,afade=t=out:st={dur-1.4:.2f}:d=1.4[bed]')
    mixn.append('[bed]')

    n = 2
    for name, at, gain, speed, fin, fout, trim in cues(e, dur):
        path = os.path.join(LIB, name + '.mp3')
        if not os.path.exists(path) or at < 0 or at > dur:
            print('skip', name, at)
            continue
        ins += ['-i', path]
        ms = int(round(at * 1000))
        atempo = ''
        if abs(speed - 1.0) > 0.01:                      # keep atempo inside its legal 0.5-2.0 range
            s, parts = speed, []
            while s < 0.5:
                parts.append('atempo=0.5'); s /= 0.5
            while s > 2.0:
                parts.append('atempo=2.0'); s /= 2.0
            parts.append(f'atempo={s:.4f}')
            atempo = ',' + ','.join(parts)
        filt.append(f'[{n}:a]aformat=sample_rates=48000:channel_layouts=mono{atempo},'
                    f'atrim=0:{trim},volume={gain}dB,'
                    f'afade=t=in:st=0:d={max(fin,0.005):.3f},'
                    f'afade=t=out:st={max(trim-fout,0.01):.3f}:d={fout:.3f},'
                    f'adelay={ms}[s{n}]')
        mixn.append(f'[s{n}]')
        n += 1

    filt.append(''.join(mixn) + f'amix=inputs={len(mixn)}:duration=longest:normalize=0,'
                f'apad=whole_dur={dur},atrim=0:{dur},'
                f'alimiter=limit=0.89,loudnorm=I=-14:TP=-1.5:LRA=11[out]')

    lang = 'en' if 'lang=en' in os.environ.get('RQ', '') else 'he'
    out = os.path.join(ROOT, 'audio', 'final.flac' if lang == 'he' else 'final_en.flac')
    cmd = ['ffmpeg', '-y', '-v', 'error'] + ins + \
          ['-filter_complex', ';'.join(filt), '-map', '[out]',
           '-ar', '48000', '-ac', '1', out]
    subprocess.run(cmd, check=True)
    print('wrote', out, 'cues:', n - 2, 'duration:', dur)


if __name__ == '__main__':
    main()

"""홍보 영상 편집 — promo_rec.py가 찍은 장면을 자르고, 자막·끝 카드·소리를 입혀 1080p MP4로 (내려받는 것 없음).

    py -I tools/promo_edit.py <찍은 폴더> <결과 mp4> [--still]

순서: 시간표 → music.json을 쓰고 promo_rec music을 돌림(음악이 시대 바꾸는 순간에 맞춰 바뀜) → 그림 합치기 → 소리 섞기 → encode.ps1(Windows.Media.Editing)
"""
import json, math, os, shutil, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30; W, H = 1920, 1080; SR = 48000
ENCODE = r'C:\UEGames\CutFilm\Tools\trailer\encode.ps1'
GOLD, TEAL, INK = (255, 210, 122), (127, 232, 255), (248, 242, 230)
F = lambda size, f='seguisb.ttf': ImageFont.truetype('C:/Windows/Fonts/' + f, size)
# (장면, 시작초, 끝초, 자막, 자막에서 색칠할 낱말, 효과음 배)
CUTS = [
    ('twins', 1.0, 3.15, 'Press SHIFT. The whole keep changes era.', {'SHIFT.': GOLD}, 2.4),
    ('twins', 3.15, 6.05, 'The era you leave freezes. Walk behind it.', {'freezes.': TEAL}, 2.4),
    ('hound', 0.0, 1.6, 'A path that exists only today…', {'today…': TEAL}, 3.6),
    ('hound', 1.6, 3.6, '…is empty air yesterday.', {'yesterday.': GOLD}, 3.6),
    ('queen', 2.8, 5.75, 'Every foe bends time its own way.', {}, 2.6),
    ('ui:map', 0, 1.4, 'Three floors. A new map every run.', {}, 1),
    ('ui:pick', 0, 1.4, '29 relics, 9 blessings, 6 curses.', {}, 1),
    ('warden', 1.35, 5.0, 'The Warden loses track of time when he strikes.', {}, 2.2),
    ('warden', 12.0, 13.75, 'This ceiling falls only today.', {'today.': TEAL}, 2.2),
    ('warden', 19.8, 24.0, "Let him follow you into yesterday's well.", {"yesterday's": GOLD}, 2.2),
    ('end', 0, 3.8, '', {}, 1),
]


def caption(im, text, colors, a):
    if not text or a <= 0:
        return im
    f = F(58); d = ImageDraw.Draw(Image.new('L', (8, 8)))
    words = text.split(' '); sp = d.textlength(' ', font=f); w = sum(d.textlength(x, font=f) for x in words) + sp * (len(words) - 1)
    x, y = (W - w) / 2, 918
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x - 60, y - 6, x + w + 60, y + 88), 46, fill=(0, 0, 0, 150))
    ov = sh.filter(ImageFilter.GaussianBlur(26)); d = ImageDraw.Draw(ov)
    for t in words:
        for dx, dy in ((0, 3), (2, 2), (-2, 2)):
            d.text((x + dx, y + dy), t, font=f, fill=(0, 0, 0, 220))
        d.text((x, y), t, font=f, fill=colors.get(t, INK) + (255,)); x += d.textlength(t, font=f) + sp
    if a < 1:
        ov.putalpha(ov.getchannel('A').point(lambda v: int(v * a)))
    return Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')


LUT = [min(255, int(255 * ((v / 255) ** 0.86))) for v in range(256)] * 3  # 어두운 오늘이 압축에 뭉개지지 않게 살짝 밝힘


def endcard(src):
    now, past = (Image.open(os.path.join(src, 'ui', n + '.jpg')).convert('RGB').point(LUT) for n in ('now', 'past'))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (1140, 0), (780, H), (0, H)], fill=255)
    im = Image.composite(past, now, m.filter(ImageFilter.GaussianBlur(2))).filter(ImageFilter.GaussianBlur(3))
    im = Image.blend(im, Image.new('RGB', (W, H), (6, 8, 12)), 0.44); d = ImageDraw.Draw(im)
    d.line([(1140, 0), (780, H)], fill=(150, 140, 112), width=2)

    def mid(t, y, f, c):
        x = (W - d.textlength(t, font=f)) / 2
        for k in (4, 2):
            d.text((x, y + k), t, font=f, fill=(0, 0, 0))
        d.text((x, y), t, font=f, fill=c)
    mid('Yesterkeep', 270, F(190, 'seguibl.ttf'), INK)
    mid('Shift the keep. The era you leave freezes.', 560, F(62), GOLD)
    mid('Play free in your browser', 715, F(50), INK)
    mid('xmflrtm2.itch.io/yesterkeep', 785, F(64), TEAL)
    mid('Made for GitHub Game Off 2026  ·  Kanul', 940, F(36, 'segoeui.ttf'), (205, 200, 190))
    return im


def rd(p):
    w = wave.open(p)
    return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768


def main(src, out, still):
    marks = {n: json.load(open(os.path.join(src, n + '.json')))['marks'] for n in ('twins', 'hound', 'queen', 'warden')}
    tl, t = [], 0.0
    for name, a, b, cap, col, gain in CUTS:
        n = round((b - a) * FPS); tl.append(dict(name=name, a=a, n=n, t=t, cap=cap, col=col, gain=gain)); t += n / FPS
    total = t; tw = next(c['t'] for c in tl if c['name'] == 'warden')
    sh = []  # 시대를 바꾸는 순간 (영상 시간)
    for c in tl:
        for k, v in marks.get(c['name'], {}).items():
            if k.startswith('shift') and c['a'] <= v < c['a'] + c['n'] / FPS:
                sh.append(round(c['t'] + v - c['a'], 3))
    w0 = next(c for c in tl if c['name'] == 'warden'); back = w0['t'] + marks['warden']['fall1'] + 10 / FPS - w0['a']  # 떨어진 뒤 오늘로 돌아오는 순간
    boss_sh = sorted([round(s - tw, 3) for s in sh if s >= tw] + [round(back - tw, 3)])
    json.dump([dict(out='m_keep.wav', song='keep', era='now', sec=round(tw + 1.0, 2), shifts=[s for s in sh if s < tw], danger=1, phase=0),
               dict(out='m_boss.wav', song='boss', era='now', sec=round(total - tw + 0.5, 2), shifts=boss_sh, danger=0, phase=2)], open(os.path.join(src, 'music.json'), 'w'))
    print('total', round(total, 2), 'shifts', sh, 'warden at', round(tw, 2), flush=True)
    if not still:
        subprocess.run(['py', '-I', os.path.join(HERE, 'promo_rec.py'), src, 'music'], check=True)
    fd = os.path.join(src, 'edit'); shutil.rmtree(fd, ignore_errors=True); os.makedirs(fd)
    end = endcard(src); end.save(os.path.join(src, 'endcard.png')); fi = 0; ui = {}
    for c in tl:
        for k in range(c['n']):
            if c['name'].startswith('ui:'):
                base = ui.setdefault(c['name'], Image.open(os.path.join(src, 'ui', c['name'][3:] + '.jpg')).convert('RGB'))
                z = 0.84 + 0.02 * k / c['n']; w, h = int(W * z), int(H * z)  # 자막이 판넬 글과 안 겹치게 위로 올려 작게
                im = Image.new('RGB', (W, H), (4, 6, 8)); im.paste(base.resize((w, h), Image.LANCZOS), ((W - w) // 2, 10))
            elif c['name'] == 'end':
                im = end
                if k < 10: im = Image.blend(Image.new('RGB', (W, H)), im, k / 10)
                if c['n'] - k < 8: im = Image.blend(Image.new('RGB', (W, H)), im, (c['n'] - k) / 8)
            else:
                im = Image.open(os.path.join(src, c['name'], 'f%05d.jpg' % (round(c['a'] * FPS) + k))).convert('RGB').point(LUT)
            im = caption(im, c['cap'], c['col'], min(1, k / 5, (c['n'] - k) / 4))
            im.save(os.path.join(fd, 't%06d.jpg' % fi), quality=94); fi += 1
    print('frames', fi, flush=True)
    N = int(total * SR) + SR // 10; mix = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32)
    for c in tl:
        if c['name'] in marks:
            s = rd(os.path.join(src, c['name'] + '.wav'))[int(c['a'] * SR):int((c['a'] + c['n'] / FPS) * SR)].copy()
            e = min(len(s), 480); s[:e] *= np.linspace(0, 1, e)[:, None]; s[-e:] *= np.linspace(1, 0, e)[:, None]
            i = int(c['t'] * SR); mix[i:i + len(s)] += s * c['gain']
    k = rd(os.path.join(src, 'm_keep.wav')); b = rd(os.path.join(src, 'm_boss.wav'))
    x = int(0.35 * SR); kn = min(len(k), int(tw * SR) + x); k = k[:kn].copy(); k[-x:] *= np.linspace(1, 0, x)[:, None]; mus[:kn] += k
    i = int(tw * SR); b = b[:N - i].copy(); b[:x // 2] *= np.linspace(0, 1, x // 2)[:, None]
    fo = int(2.6 * SR); s0 = int((total - 2.8) * SR) - i; b[s0:s0 + fo] *= np.linspace(1, 0, fo)[:, None] ** 1.5; b[s0 + fo:] = 0; mus[i:i + len(b)] += b
    rms = lambda d: 20 * math.log10(float(np.sqrt((d ** 2).mean())) + 1e-9)
    mus *= 10 ** ((-21.5 - rms(mus)) / 20); tot = mus + mix; tot *= 10 ** ((-17.0 - rms(tot)) / 20)
    tot = np.tanh(tot * 1.02); tot *= min(1, 0.95 / float(abs(tot).max()))
    print('audio rms', round(rms(tot), 1), 'peak', round(float(abs(tot).max()), 3), 'sfx', round(rms(mix), 1), 'music', round(rms(mus), 1), flush=True)
    wp = os.path.join(src, 'mix.wav'); w = wave.open(wp, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((tot * 32767).astype(np.int16).tobytes()); w.close()
    if still:
        return
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    q = lambda p: "'" + os.path.abspath(p).replace("'", "''") + "'"
    ps = f"& ([scriptblock]::Create((Get-Content -Raw -Encoding UTF8 {q(ENCODE)}))) -Frames {q(fd)} -Audio {q(wp)} -Out {q(out)} -Fps 30 -Exact"
    r = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True)
    print(r.stdout[-600:], r.stderr[-600:], flush=True)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(a[0], a[1], '--still' in sys.argv)

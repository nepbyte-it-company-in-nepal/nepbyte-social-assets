"""NepByte short-form video renderer (1080x1920, 30 fps).
python3 vid.py spec.json out.mp4 [--stills dir]
spec: {"hook": "...", "hook_sub": "...", "points": [{"t": "...", "s": "..."}], "cta": "...", "cta_sub": "..."}
"""
import json, sys, math, os, subprocess, pathlib, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = '/usr/share/fonts/truetype/google-fonts/'
def font(w, s):
    return ImageFont.truetype(F + {'b': 'Poppins-Bold.ttf', 'sb': 'Poppins-Bold.ttf', 'm': 'Poppins-Medium.ttf', 'r': 'Poppins-Regular.ttf'}[w], s)
RED = (232, 33, 63); RED2 = (246, 68, 89); WHITE = (255, 255, 255); SOFT = (207, 214, 245)
LOGO = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'brand', 'nepbyte-logo-transparent.png')).convert('RGBA')

def ease(t):  # easeOutCubic
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3

def background():
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    base = np.array([11, 26, 74]) * (1 - y[..., None]) * 0.9 + np.array([6, 15, 53]) * (y[..., None] + .1)
    glow = np.exp(-(((x - .9) ** 2) / .08 + ((y - .05) ** 2) / .03))[..., None] * np.array([19, 48, 126]) * .9
    glow2 = np.exp(-(((x - 0) ** 2) / .1 + ((y - 1) ** 2) / .04))[..., None] * np.array([42, 11, 61]) * .9
    arr = np.clip(base + glow + glow2, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, 'RGB').convert('RGBA')
BG = background()

def hexpts(cx, cy, r, rot=0):
    return [(cx + r * math.cos(math.radians(60 * i - 30 + rot)), cy + r * math.sin(math.radians(60 * i - 30 + rot))) for i in range(6)]

def deco(img, t):
    d = ImageDraw.Draw(img, 'RGBA')
    for (cx, cy, r, col, sp) in [(880, 330, 230, (232, 33, 63, 110), 1), (640, 210, 90, (232, 33, 63, 120), -1.5),
                                 (120, 1500, 170, (120, 140, 220, 80), .8), (960, 1650, 120, (232, 33, 63, 90), -1)]:
        dy = math.sin(t * .8 * sp) * 12
        d.polygon(hexpts(cx, cy + dy, r, t * 4 * sp), outline=col, width=3)
    # dots
    for i in range(6):
        for j in range(4):
            d.ellipse((800 + i * 24, 620 + j * 24, 804 + i * 24, 624 + j * 24), fill=(255, 255, 255, 50))

def wrap(text, fnt, maxw, d):
    words, lines, cur = text.split(), [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if d.textlength(test, font=fnt) <= maxw: cur = test
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def text_layer(lines_spec, size=(W, H)):
    """lines_spec: list of (y, text, font, color, maxw) -> RGBA layer, returns layer and bottom y"""
    layer = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    y0 = 0
    for (y, text, fnt, col, maxw, lh) in lines_spec:
        for ln in wrap(text, fnt, maxw, d):
            d.text((90, y), ln, font=fnt, fill=col); y += lh
        y0 = y
    return layer, y0

def header(img, progress):
    L = LOGO.resize((96, int(96 * LOGO.height / LOGO.width)), Image.LANCZOS)
    img.alpha_composite(L, (90, 120))
    d = ImageDraw.Draw(img)
    d.text((206, 140), 'Nep', font=font('b', 46), fill=WHITE)
    d.text((206 + d.textlength('Nep', font=font('b', 46)), 140), 'Byte', font=font('b', 46), fill=RED2)
    # progress bar
    d.rounded_rectangle((90, 60, W - 90, 68), 4, fill=(255, 255, 255, 40))
    d.rounded_rectangle((90, 60, 90 + (W - 180) * progress, 68), 4, fill=RED)
    d.text((90, H - 120), 'nepbyte.com', font=font('m', 34), fill=SOFT)

def slide_in(img, layer, t, dx=80):
    a = ease(t / .45)
    if a <= 0: return
    lay = layer.copy()
    if a < 1:
        alpha = lay.getchannel('A').point(lambda v: int(v * a)); lay.putalpha(alpha)
    img.alpha_composite(lay, (int(dx * (1 - a)), 0))

def scenes(spec):
    out = []
    fb, fsb, fm, fr = font('b', 104), font('sb', 40), font('m', 44), font('r', 40)
    # hook
    lay, by = text_layer([(640, spec['hook'], fb, WHITE, 900, 118)])
    sub, _ = text_layer([(by + 40, spec.get('hook_sub', ''), font('m', 46), SOFT, 900, 64)])
    out.append(('hook', 3.0, lambda img, t, lay=lay, sub=sub: (
        ImageDraw.Draw(img).rectangle((90, 590, 90 + 140 * ease(t / .4), 598), fill=RED),
        slide_in(img, lay, t), slide_in(img, sub, t - .5))))
    n = len(spec['points'])
    for i, p in enumerate(spec['points']):
        title, by = text_layer([(820, p['t'], font('b', 84), WHITE, 900, 100)])
        s, _ = text_layer([(by + 36, p['s'], font('m', 46), SOFT, 900, 64)])
        def draw(img, t, i=i, title=title, s=s):
            d = ImageDraw.Draw(img)
            a = ease(t / .35); sz = int(180 * (0.6 + .4 * a))
            d.rounded_rectangle((90, 560, 90 + sz, 560 + sz), 36, fill=RED + (int(255 * a),))
            num = f'{i + 1}'
            fn = font('b', int(110 * (0.6 + .4 * a)))
            tw = d.textlength(num, font=fn)
            d.text((90 + sz / 2 - tw / 2, 560 + sz / 2 - fn.size * .62), num, font=fn, fill=(255, 255, 255, int(255 * a)))
            d.text((310, 600), f'{i + 1} / {n}', font=font('sb', 36), fill=(170, 179, 220, int(255 * a)))
            slide_in(img, title, t - .15); slide_in(img, s, t - .55)
        out.append((f'p{i}', 3.6, draw))
    # cta
    cta, by = text_layer([(820, spec['cta'], font('b', 88), WHITE, 900, 104)])
    csub, _ = text_layer([(by + 36, spec['cta_sub'], font('m', 46), SOFT, 900, 64)])
    def draw_cta(img, t):
        a = ease(t / .5)
        L = LOGO.resize((260, int(260 * LOGO.height / LOGO.width)), Image.LANCZOS)
        if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
        img.alpha_composite(L, (90, int(500 + 40 * (1 - a))))
        slide_in(img, cta, t - .2); slide_in(img, csub, t - .5)
        d = ImageDraw.Draw(img)
        b = ease((t - .9) / .4)
        if b > 0:
            y = 1360
            d.rounded_rectangle((90, y, 90 + int(540 * b), y + 120), 24, fill=RED)
            if b > .9: d.text((130, y + 30), 'Visit nepbyte.com', font=font('sb', 46), fill=WHITE)
    out.append(('cta', 4.0, draw_cta))
    return out

def render(spec, outp, stills=None):
    sc = scenes(spec); total = sum(s[1] for s in sc)
    tmpdir = pathlib.Path(outp).with_suffix(''); tmpdir.mkdir(exist_ok=True)
    elapsed = 0; files = []
    for name, dur, fn in sc:
        nfr = int(round(dur * FPS)); part = tmpdir / f'{name}.part.mp4'; fin = tmpdir / f'{name}.mp4'
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-vf', 'fade=t=in:st=0:d=0.2' if name != 'hook' else 'null', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), str(part)], stdin=subprocess.PIPE)
        for f in range(nfr):
            t = f / FPS; gt = elapsed + t
            img = BG.copy(); deco(img, gt); header(img, gt / total); fn(img, t)
            if stills is not None and f == nfr - 12:
                img.convert('RGB').save(f'{stills}/{pathlib.Path(outp).stem}_{name}.jpg', quality=85)
            p.stdin.write(img.convert('RGB').tobytes())
        p.stdin.close(); assert p.wait() == 0; part.rename(fin); files.append(fin); elapsed += dur
    lst = tmpdir / 'list.txt'; lst.write_text(''.join(f"file '{f.resolve()}'\n" for f in files))
    silent = tmpdir / 'silent.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(silent)], check=True)
    wav = tmpdir / 'music.wav'; music(total, wav)
    tmp = str(outp) + '.part.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(silent), '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                    '-af', f'afade=t=out:st={total - 1.5}:d=1.5', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.rename(tmp, outp)
    return total

def music(dur, path, sr=44100, bpm=100):
    """Original synthesized backing track (royalty-free, made here)."""
    import wave
    n = int(dur * sr); t = np.arange(n) / sr; out = np.zeros(n)
    beat = 60 / bpm; bar = beat * 4
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    for k in range(int(dur / bar) + 1):
        s = int(k * bar * sr); e = min(n, int((k + 1) * bar * sr))
        if s >= n: break
        tt = t[s:e] - k * bar; env = np.minimum(1, tt / .4) * np.exp(-tt * .25)
        for m in chords[k % 4]:
            f = hz(m)
            out[s:e] += .06 * env * (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt + .5))
        bass = hz(chords[k % 4][0] - 12)
        out[s:e] += .09 * np.exp(-tt * 1.2) * np.sin(2 * np.pi * bass * tt)
    rng = np.random.default_rng(1)
    for b in range(int(dur / beat) + 1):
        s = int(b * beat * sr)
        if s >= n: break
        L = min(n - s, int(.25 * sr)); tt = np.arange(L) / sr
        kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14) * .22
        out[s:s + L] += kick
        hs = int((b + .5) * beat * sr)
        if hs < n:
            HL = min(n - hs, int(.06 * sr)); out[hs:hs + HL] += rng.normal(0, 1, HL) * np.exp(-np.arange(HL) / sr * 60) * .03
    out[:int(.5 * sr)] *= np.linspace(0, 1, int(.5 * sr))
    out = out / (np.max(np.abs(out)) + 1e-9) * .5
    st = (np.stack([out, out], 1) * 32767).astype(np.int16)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1])); stills = None
    if '--stills' in sys.argv: stills = sys.argv[sys.argv.index('--stills') + 1]; os.makedirs(stills, exist_ok=True)
    if '--preview' in sys.argv:
        sc = scenes(spec); total = sum(s[1] for s in sc); el = 0
        for name, dur, fn in sc:
            img = BG.copy(); deco(img, el + dur - .4); header(img, (el + dur) / total); fn(img, dur - .4)
            img.convert('RGB').save(f'{stills}/{name}.jpg', quality=85); el += dur
        sys.exit()
    print(render(spec, sys.argv[2], stills))

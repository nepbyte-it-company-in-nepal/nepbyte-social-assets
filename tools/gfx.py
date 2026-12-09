"""NepByte graphic templates -> PNG via headless Chrome.
Usage: python3 gfx.py spec.json outdir
spec.json: list of {"file": "...png", "tpl": "tips|myth|service|question|cover|slide|cta|season", ...fields}
"""
import json, sys, pathlib, asyncio, html
from playwright.async_api import async_playwright

LOGO = (pathlib.Path(__file__).resolve().parent.parent / 'brand' / 'nepbyte-logo-transparent.png').resolve().as_uri()
E = html.escape

CSS = """
:root{--red:#E8213F;--red2:#F64459;--navy:#060F35;--navy2:#0B1A4A}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1080px;font-family:'Poppins',sans-serif;color:#fff;overflow:hidden}
.c{position:relative;width:1080px;height:1080px;overflow:hidden;
 background:radial-gradient(900px 700px at 90% 5%,#13307e 0%,rgba(19,48,126,0) 60%),
 radial-gradient(700px 600px at 0% 100%,#2a0b3d 0%,rgba(42,11,61,0) 60%),linear-gradient(160deg,#0B1A4A 0%,#060F35 70%)}
.hex{position:absolute;width:var(--s);height:calc(var(--s)*1.1547);background:var(--col);
 clip-path:polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%)}
.hex::after{content:"";position:absolute;inset:3px;background:#0a1747;clip-path:inherit}
.corner{position:absolute;right:-230px;bottom:-250px;width:480px;height:480px;
 background:linear-gradient(135deg,#F64459,#9b031a);transform:rotate(45deg)}
.dots{position:absolute;right:60px;top:300px;width:150px;height:90px;
 background-image:radial-gradient(rgba(255,255,255,.22) 2px,transparent 2.5px);background-size:22px 22px}
.top{position:absolute;left:80px;top:64px;display:flex;align-items:center;gap:18px}
.top img{width:70px}.brand{font-weight:700;font-size:34px}.brand span{color:var(--red2)}
.eyebrow{display:flex;align-items:center;gap:14px;font-weight:600;font-size:22px;letter-spacing:4px;color:#cfd6f5;text-transform:uppercase}
.eyebrow::before{content:"";width:48px;height:3px;background:var(--red)}
.body{position:absolute;left:80px;right:80px;top:180px}
h1{font-weight:700;font-size:var(--h,74px);line-height:1.08;letter-spacing:-.5px;margin-top:18px}
h1 em{font-style:normal;color:var(--red2)}
ol{list-style:none;margin-top:40px;display:flex;flex-direction:column;gap:14px}
ol li{display:flex;align-items:center;gap:22px;font-size:var(--li,32px);font-weight:500;line-height:1.25;
 background:rgba(255,255,255,.06);border:1.5px solid rgba(255,255,255,.14);border-radius:18px;padding:14px 24px}
ol li b{flex:none;width:54px;height:54px;border-radius:14px;background:var(--red);display:grid;place-items:center;font-size:26px;font-weight:700}
.cta{position:absolute;left:80px;bottom:48px;background:var(--red);padding:18px 32px;border-radius:14px;
 font-weight:600;font-size:26px;box-shadow:0 14px 40px rgba(232,33,63,.45)}
.foot{position:absolute;right:80px;bottom:52px;font-size:19px;line-height:1.5;color:#fff;font-weight:500;text-align:right;text-shadow:0 1px 6px rgba(0,0,0,.35)}
.mf{display:grid;grid-template-columns:1fr;gap:26px;margin-top:40px}
.card{border-radius:22px;padding:30px 34px}
.card .k{font-size:24px;font-weight:700;letter-spacing:4px;margin-bottom:10px}
.card p{font-size:34px;line-height:1.3;font-weight:500}
.myth{background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.18)}
.myth .k{color:#aab3dc}.myth p{text-decoration:line-through;text-decoration-color:rgba(246,68,89,.8);text-decoration-thickness:3px}
.fact{background:linear-gradient(135deg,rgba(232,33,63,.95),rgba(155,3,26,.95))}
.opts{margin-top:40px;display:grid;grid-template-columns:1fr 1fr;gap:18px}
.opts div{font-size:30px;font-weight:500;padding:24px 26px;border-radius:18px;background:rgba(255,255,255,.07);border:1.5px solid rgba(255,255,255,.16)}
.opts b{color:var(--red2);margin-right:10px}
.sub{margin-top:24px;font-size:30px;line-height:1.45;color:#d9def5}
.big{position:absolute;left:80px;right:80px;top:300px}
.num{position:absolute;right:80px;top:64px;font-size:26px;font-weight:600;color:#aab3dc}
.slideN{font-size:180px;font-weight:700;color:var(--red2);line-height:1;opacity:.95}
.swipe{position:absolute;right:80px;bottom:130px;font-size:24px;font-weight:600;color:#cfd6f5}
.season h1{font-size:110px;text-align:center}
.season .sub{text-align:center}
"""

def deco(v=0):
    sets = [
        '<div class="hex" style="--s:280px;--col:rgba(232,33,63,.5);right:50px;top:30px;opacity:.55"></div>'
        '<div class="hex" style="--s:110px;--col:rgba(232,33,63,.6);right:340px;top:110px;opacity:.45"></div>',
        '<div class="hex" style="--s:240px;--col:rgba(120,140,220,.35);right:-40px;top:260px;opacity:.6"></div>'
        '<div class="hex" style="--s:130px;--col:rgba(232,33,63,.55);right:200px;top:40px;opacity:.5"></div>',
    ]
    return sets[v % 2] + '<div class="corner"></div>'

def head():
    return f'<div class="top"><img src="{LOGO}"><div class="brand">Nep<span>Byte</span></div></div>'

def foot(cta=None):
    s = f'<div class="cta">{E(cta)}</div>' if cta else ''
    return s + '<div class="foot">nepbyte.com<br>nepbyte.it@gmail.com</div>'

def title(t):
    # *word* -> red emphasis
    out = E(t)
    import re
    out = re.sub(r'\*(.+?)\*', r'<em>\1</em>', out)
    return out.replace('\n', '<br>')

def render(p, i):
    t = p['tpl']; v = p.get('v', i)
    st = ''
    if p.get('h'): st += f"--h:{p['h']}px;"
    if p.get('li'): st += f"--li:{p['li']}px;"
    if t == 'tips':
        items = ''.join(f'<li><b>{n+1}</b><span>{E(x)}</span></li>' for n, x in enumerate(p['items']))
        inner = f'<div class="body" style="{st}"><div class="eyebrow">{E(p["eyebrow"])}</div><h1>{title(p["title"])}</h1><ol>{items}</ol></div>' + foot(p.get('cta'))
    elif t == 'myth':
        inner = (f'<div class="body" style="{st}"><div class="eyebrow">{E(p.get("eyebrow","Myth vs fact"))}</div><h1>{title(p["title"])}</h1>'
                 f'<div class="mf"><div class="card myth"><div class="k">MYTH</div><p>{E(p["myth"])}</p></div>'
                 f'<div class="card fact"><div class="k">FACT</div><p>{E(p["fact"])}</p></div></div></div>' + foot(p.get('cta')))
    elif t == 'service':
        items = ''.join(f'<li><b>✓</b><span>{E(x)}</span></li>' for x in p['items'])
        inner = (f'<div class="body" style="{st}"><div class="eyebrow">{E(p["eyebrow"])}</div><h1>{title(p["title"])}</h1>'
                 f'<p class="sub">{E(p["sub"])}</p><ol>{items}</ol></div>' + foot(p.get('cta')))
    elif t == 'question':
        opts = ''.join(f'<div><b>{"ABCD"[n]}</b>{E(x)}</div>' for n, x in enumerate(p['options']))
        inner = (f'<div class="body" style="{st}"><div class="eyebrow">{E(p["eyebrow"])}</div><h1>{title(p["title"])}</h1>'
                 f'<div class="opts">{opts}</div><p class="sub">{E(p.get("sub",""))}</p></div>' + foot(p.get('cta')))
    elif t == 'cover':
        inner = (f'<div class="big" style="{st}"><div class="eyebrow">{E(p["eyebrow"])}</div><h1>{title(p["title"])}</h1>'
                 f'<p class="sub">{E(p.get("sub",""))}</p></div><div class="swipe">Swipe →</div>' + foot())
    elif t == 'slide':
        inner = (f'<div class="num">{E(p["count"])}</div><div class="big" style="top:250px;{st}"><div class="slideN">{E(p["n"])}</div>'
                 f'<h1 style="font-size:62px">{title(p["title"])}</h1><p class="sub">{E(p["text"])}</p></div>' + foot())
    elif t == 'cta':
        inner = (f'<div class="big" style="{st}"><div class="eyebrow">{E(p["eyebrow"])}</div><h1>{title(p["title"])}</h1>'
                 f'<p class="sub">{E(p["sub"])}</p></div>' + foot(p.get('cta')))
    elif t == 'season':
        inner = (f'<div class="big season" style="top:330px;{st}"><div class="eyebrow" style="justify-content:center">{E(p["eyebrow"])}</div>'
                 f'<h1>{title(p["title"])}</h1><p class="sub">{E(p["sub"])}</p></div>' + foot(p.get('cta')))
    else:
        raise ValueError(t)
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="c">{deco(v)}<div class="dots"></div>{head()}{inner}</div></body></html>'

async def main(spec, outdir):
    outdir = pathlib.Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1080, 'height': 1080})
        for i, p in enumerate(spec):
            f = outdir / (p['file'] + '.html'); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(render(p, i))
            await pg.goto(f.resolve().as_uri()); await pg.wait_for_timeout(250)
            # overflow check
            ov = await pg.evaluate("""()=>{const c=document.querySelector('.c').getBoundingClientRect();
              let bad=[];document.querySelectorAll('h1,li,.card,.opts div,.sub,.cta').forEach(e=>{const r=e.getBoundingClientRect();
              if(r.bottom>c.bottom-90&&!e.classList.contains('cta')||r.right>c.right-20)bad.push(e.tagName+':'+e.textContent.slice(0,30)+':'+Math.round(r.bottom))});
              const ol=document.querySelector('ol,.mf,.opts,.sub');const cta=document.querySelector('.cta');
              if(ol&&cta){const a=[...document.querySelectorAll('li,.card,.opts div,.sub')].map(e=>e.getBoundingClientRect().bottom);
                const m=Math.max(...a);if(m>cta.getBoundingClientRect().top-12)bad.push('collides cta '+Math.round(m))}
              return bad}""")
            await pg.screenshot(path=str(outdir / p['file']), clip={'x': 0, 'y': 0, 'width': 1080, 'height': 1080})
            f.unlink()
            print(p['file'], 'OK' if not ov else 'OVERFLOW ' + str(ov))
        await b.close()

if __name__ == '__main__':
    asyncio.run(main(json.load(open(sys.argv[1])), sys.argv[2]))

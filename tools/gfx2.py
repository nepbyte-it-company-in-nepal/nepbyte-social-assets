"""NepByte v2 templates: one theme only (navy + NepByte red, official logo).
Usage: python3 gfx2.py spec.json outdir
Sizes: feed 1080x1350 (portrait), story 1080x1920.
"""
import json, sys, pathlib, asyncio, html
from playwright.async_api import async_playwright

import base64
def duri(path):
    path=pathlib.Path(path); m='image/png' if path.suffix=='.png' else 'image/jpeg'
    return f'data:{m};base64,'+base64.b64encode(path.read_bytes()).decode()
LOGO = duri('/home/claude/brand/logo_hd.png')
ASSETS = pathlib.Path('/home/claude/studio/assets')
E = html.escape

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Poppins',sans-serif;color:#fff;overflow:hidden}
.c{position:relative;width:var(--w);height:var(--hh);overflow:hidden;
 background:radial-gradient(60% 45% at 50% 42%,#173a9e 0%,rgba(23,58,158,0) 70%),linear-gradient(180deg,#0A1A52 0%,#060F35 100%)}
.grid{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 1.6px,transparent 2px);background-size:34px 34px}
.wedge-r{position:absolute;right:0;top:0;width:220px;height:100%;
 background:linear-gradient(180deg,#E8213F,#9B031A);clip-path:polygon(70% 0,100% 0,100% 100%,40% 100%,85% 55%,55% 30%)}
.wedge-l{position:absolute;left:0;bottom:0;width:260px;height:300px;background:linear-gradient(45deg,#9B031A,#E8213F);clip-path:polygon(0 25%,100% 100%,0 100%)}
.hex{position:absolute;width:var(--s);height:calc(var(--s)*1.1547);border:0;
 clip-path:polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%);background:var(--col)}
.hex::after{content:"";position:absolute;inset:4px;background:#0a1a52;clip-path:inherit}
.top{position:absolute;left:80px;top:72px;display:flex;align-items:center;gap:18px}
.top img{height:84px}.wm{font-weight:700;font-size:46px;letter-spacing:-.5px}.wm span{color:#F64459}
.tag{position:absolute;right:80px;top:96px;font-weight:600;font-size:24px;letter-spacing:3px;color:#CFD6F5}
.body{position:absolute;left:80px;right:110px}
.eyebrow{display:inline-block;background:#E8213F;font-weight:700;font-size:24px;letter-spacing:3px;padding:10px 20px;border-radius:8px;text-transform:uppercase}
h1{font-weight:700;font-size:var(--h1,84px);line-height:1.08;letter-spacing:-1px;margin-top:28px}
h1 em{font-style:normal;color:#F64459}
.sub{font-size:var(--sub,36px);font-weight:500;color:#CFD6F5;margin-top:26px;line-height:1.35}
.rule{width:120px;height:6px;background:#E8213F;border-radius:3px;margin-top:34px}
ul{list-style:none;margin-top:44px;display:flex;flex-direction:column;gap:20px}
ul li{display:flex;align-items:center;gap:22px;font-size:36px;font-weight:500;
 background:rgba(255,255,255,.07);border:1.5px solid rgba(255,255,255,.16);border-radius:20px;padding:20px 28px}
ul li i{flex:none;width:18px;height:18px;border-radius:50%;background:#E8213F;box-shadow:0 0 0 6px rgba(232,33,63,.25)}
.num{position:absolute;right:110px;top:250px;font-weight:700;font-size:30px;color:#CFD6F5}
.num b{color:#fff;font-size:44px}
.icon{width:170px;height:170px;border-radius:40px;background:linear-gradient(145deg,#F64459,#9B031A);
 display:grid;place-items:center;box-shadow:0 30px 60px rgba(232,33,63,.35),inset 0 2px 0 rgba(255,255,255,.35)}
.icon svg{width:96px;height:96px;stroke:#fff;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.btn{display:inline-flex;align-items:center;gap:16px;background:#E8213F;padding:24px 40px;border-radius:60px;
 font-weight:700;font-size:36px;box-shadow:0 18px 50px rgba(232,33,63,.45)}
.chev{width:22px;height:22px;border-right:5px solid #fff;border-top:5px solid #fff;transform:rotate(45deg)}
.foot{position:absolute;left:0;right:0;bottom:0;height:96px;background:rgba(4,10,38,.85);border-top:2px solid #E8213F;
 display:flex;align-items:center;justify-content:center;gap:40px;font-size:27px;font-weight:500}
.foot .sep{width:2px;height:34px;background:rgba(255,255,255,.35)}
.contact{display:flex;flex-direction:column;gap:22px;margin-top:46px}
.contact div{display:flex;align-items:center;gap:22px;font-size:36px;font-weight:500}
.contact div i{flex:none;width:58px;height:58px;border-radius:50%;background:#E8213F;display:grid;place-items:center;font-style:normal;font-weight:700;font-size:26px}
.img3d{position:absolute;filter:drop-shadow(0 40px 60px rgba(0,0,0,.5))}
.reply{display:flex;gap:30px;margin-top:60px}
.reply div{flex:1;text-align:center;font-weight:700;font-size:64px;padding:40px 0;border-radius:30px;border:3px solid rgba(255,255,255,.25);background:rgba(255,255,255,.07)}
.reply div.r{background:#E8213F;border-color:#E8213F}
.card3d{margin-top:34px;height:var(--ch,400px);border-radius:36px;overflow:hidden;
 background:radial-gradient(70% 80% at 50% 60%,#ffffff 0%,#eef1fb 100%);box-shadow:0 30px 70px rgba(0,0,0,.45),0 0 0 3px rgba(232,33,63,.6);}
.card3d img{width:100%;height:100%;object-fit:contain;padding:18px}.card3d.cover img{padding:0;object-fit:cover}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:30px}
.g2 div{display:flex;align-items:center;gap:14px;font-size:28px;font-weight:500;background:rgba(255,255,255,.07);border:1.5px solid rgba(255,255,255,.16);border-radius:16px;padding:14px 18px;line-height:1.2}
.g2 div i{flex:none;width:14px;height:14px;border-radius:50%;background:#E8213F}
.thumb{margin-top:50px;width:560px;border-radius:26px;border:4px solid #fff;box-shadow:0 30px 60px rgba(0,0,0,.5);transform:rotate(-3deg)}
"""

ICONS = {
 'web': '<rect x="8" y="14" width="80" height="58" rx="6"/><path d="M8 28h80M18 21h2M26 21h2M34 21h2M36 84h24M48 72v12"/><path d="M38 44l-8 8 8 8M58 44l8 8-8 8"/>',
 'app': '<rect x="28" y="6" width="40" height="84" rx="8"/><path d="M42 14h12M44 80h8"/><rect x="36" y="26" width="24" height="18" rx="3"/><path d="M36 54h24M36 62h16"/>',
 'soft': '<rect x="8" y="12" width="80" height="56" rx="6"/><path d="M8 26h80"/><rect x="16" y="34" width="22" height="26" rx="3"/><path d="M46 36h34M46 46h34M46 56h20M34 84h28M48 68v16"/>',
 'seo': '<circle cx="40" cy="40" r="26"/><path d="M59 59l25 25"/><path d="M28 48l9-10 7 6 10-12"/>',
 'ads': '<path d="M12 40v16h12l26 18V22L24 40z"/><path d="M62 34a14 14 0 010 28M70 24a28 28 0 010 48"/>',
 'ai': '<rect x="22" y="26" width="52" height="44" rx="10"/><path d="M48 14v12M48 10a3 3 0 100 1M36 44h.5M60 44h.5M38 58h20M12 44h10M74 44h10"/>',
}

def page(w, h, inner):
    return f"<html><head><style>{CSS}</style></head><body><div class='c' style='--w:{w}px;--hh:{h}px;width:{w}px;height:{h}px'>{inner}</div></body></html>"

def deco(h):
    return (f"<div class='grid'></div><div class='wedge-r'></div><div class='wedge-l'></div>"
            f"<div class='hex' style='--s:120px;--col:rgba(232,33,63,.55);left:-30px;top:{int(h*.30)}px'></div>"
            f"<div class='hex' style='--s:90px;--col:rgba(232,33,63,.7);right:150px;top:{int(h*.17)}px'></div>"
            f"<div class='hex' style='--s:300px;--col:rgba(40,80,190,.45);right:-90px;top:{int(h*.62)}px'></div>")

TOP = f"<div class='top'><img src='{LOGO}'><div class='wm'><span>Nep</span>Byte</div></div>"
FOOT = "<div class='foot'><span>nepbyte.com</span><span class='sep'></span><span>Kathmandu, Nepal</span></div>"

def render(s):
    t = s['tpl']; w, h = (1080, 1920) if s.get('story') else (1080, 1350)
    top = 230 if not s.get('story') else s.get('top',360)
    st = "<style>.sub{font-size:44px}.contact div{font-size:42px}.btn{font-size:42px}.eyebrow{font-size:30px}ul li{font-size:40px}</style>" if s.get('story') else ''
    if t == 'cover':
        img = f"<img class='img3d' src='{duri(ASSETS/s['img'])}' style='width:{s.get("iw",820)}px;right:40px;bottom:{s.get("ib",140)}px'>" if s.get('img') else ''
        inner = deco(h) + TOP + img + f"""<div class='body' style='top:{top}px'><span class='eyebrow'>{E(s['eyebrow'])}</span>
<h1 style='--h1:{s.get('h1',88)}px'>{s['title']}</h1><div class='sub'>{E(s['sub'])}</div>
{"<div style='margin-top:40px' class='btn'>"+E(s['btn'])+"<span class='chev'></span></div>" if s.get('btn') else ''}</div>""" + FOOT
    elif t == 'service':
        lis = ''.join(f"<li><i></i>{E(x)}</li>" for x in s['points'])
        inner = deco(h) + TOP + f"""<div class='num'><b>{s['n']}</b> / {s['of']}</div>
<div class='body' style='top:270px'><div class='icon'><svg viewBox='0 0 96 96'>{ICONS[s['icon']]}</svg></div>
<h1 style='--h1:{s.get('h1',76)}px'>{s['title']}</h1><div class='sub' style='--sub:32px'>{E(s['sub'])}</div><ul>{lis}</ul></div>""" + FOOT
    elif t == 'feature':
        g = ''.join(f"<div><i></i>{E(x)}</div>" for x in s['points'])
        cov = ' cover' if s.get('cover') else ''
        inner = deco(h) + TOP + f"""<div class='body' style='top:{s.get('top',185)}px'><span class='eyebrow'>{E(s['eyebrow'])}</span>
<h1 style='--h1:{s.get('h1',68)}px;margin-top:20px'>{s['title']}</h1><div class='sub' style='--sub:30px;margin-top:14px'>{E(s['sub'])}</div>
<div class='card3d{cov}' style='--ch:{s.get('ch',520)}px'><img src='{duri(ASSETS/s['img'])}'></div><div class='g2'>{g}</div></div>""" + FOOT
    elif t == 'blank':
        inner = deco(h) + TOP + f"<div class='body' style='top:1640px;text-align:center;right:80px'><div class='btn'>{E(s['btn'])}</div></div>" + FOOT
    elif t == 'cta':
        c = ''.join(f"<div><i>{E(k)}</i>{E(v)}</div>" for k, v in s['contact'])
        inner = deco(h) + TOP + f"""<div class='body' style='top:{top}px'><span class='eyebrow'>{E(s['eyebrow'])}</span>
<h1 style='--h1:{s.get('h1',84)}px'>{s['title']}</h1><div class='sub'>{E(s['sub'])}</div>
<div style='margin-top:46px' class='btn'>{E(s['btn'])}<span class='chev'></span></div><div class='contact'>{c}</div></div>""" + FOOT
    elif t == 'question':
        inner = deco(h) + TOP + f"""<div class='body' style='top:{top+60}px'><span class='eyebrow'>{E(s['eyebrow'])}</span>
<h1 style='--h1:{s.get('h1',92)}px'>{s['title']}</h1><div class='sub'>{E(s['sub'])}</div>
<div class='reply'><div class='r'>{E(s['a'])}</div><div>{E(s['b'])}</div></div></div>""" + FOOT
    elif t == 'share':
        inner = deco(h) + TOP + f"""<div class='body' style='top:{top}px'><span class='eyebrow'>{E(s['eyebrow'])}</span>
<h1 style='--h1:{s.get('h1',84)}px'>{s['title']}</h1><div class='sub'>{E(s['sub'])}</div>
<img class='thumb' src='{duri(s['thumb'])}'></div>""" + FOOT
    return page(w, h, st+inner), w, h

async def main(spec, out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for s in spec:
            doc, w, h = render(s)
            pg = await b.new_page(viewport={'width': w, 'height': h})
            await pg.set_content(doc); await pg.wait_for_timeout(250)
            over = await pg.evaluate("""()=>{const b=document.querySelector('.body');if(!b)return 0;
              const r=b.getBoundingClientRect();const f=document.querySelector('.foot').getBoundingClientRect();
              let m=0;b.querySelectorAll('*').forEach(e=>{const q=e.getBoundingClientRect();if(q.bottom>m)m=q.bottom});return m-f.top}""")
            await pg.screenshot(path=str(out / s['file']))
            print(s['file'], 'OVERFLOW %d' % over if over > -20 else 'ok')
            await pg.close()
        await b.close()

if __name__ == '__main__':
    asyncio.run(main(json.load(open(sys.argv[1])), sys.argv[2]))

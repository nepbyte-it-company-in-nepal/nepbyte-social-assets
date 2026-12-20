"""Turn a 1080x1350 NepByte graphic into a 12s 1080x1920 vertical video with slow zoom, branded top/bottom and original music."""
import sys, subprocess, os, importlib.util
from PIL import Image
spec=importlib.util.spec_from_file_location('vid','/home/claude/studio/vid.py'); vid=importlib.util.module_from_spec(spec); spec.loader.exec_module(vid)
src,out=sys.argv[1],sys.argv[2]; D=12
bg=Image.open('/home/claude/studio/out/vbg.png').convert('RGB')
# build background: blur-free plain navy theme frame from template, cover centre with graphic
canvas=bg.copy()
g=Image.open(src).convert('RGB').resize((1000,1250))
# backing frame
from PIL import ImageDraw
pass
canvas.paste(g,(40,240))
tmp=out+'.bg.png'; canvas.save(tmp)
wav=out+'.wav'; vid.music(D,wav)
z="zoompan=z='min(1+0.0004*on,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=%d:s=1080x1920:fps=30"%(D*30)
subprocess.run(['ffmpeg','-loglevel','error','-y','-loop','1','-i',tmp,'-i',wav,'-filter_complex',f"[0:v]scale=1080:1920,{z},fade=t=in:st=0:d=0.4,format=yuv420p[v]",'-map','[v]','-map','1:a','-t',str(D),'-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out+'.tmp.mp4'],check=True)
os.replace(out+'.tmp.mp4',out); os.remove(tmp); os.remove(wav); print('ok',out)

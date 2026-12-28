"""Shared drawing, captions, sound and rendering for reels.
python3 reelkit.py still PROJECT t1 t2 ...   -> PROJECT/stills.png
python3 reelkit.py render PROJECT OUT.mp4
PROJECT/scene.py defines scene(g,t) and optional SFX=[(kind,time,...)]; it does `from reelkit import *`."""
import cairocffi as c, math, json, random, subprocess, sys, os, re, wave, importlib.util
W,H,FPS=1080,1920,30
BG=(.075,.09,.17);CREAM=(1,.955,.86);YEL=(1,.78,.24);COR=(1,.42,.36);TEAL=(.2,.75,.68);BLUE=(.45,.55,.95);PINK=(.86,.5,.8);INK=(.09,.1,.19);DIM=(.42,.46,.62);DEEP=(.04,.05,.1)
PAL=[COR,TEAL,BLUE,PINK,YEL]; MONO='DejaVu Sans Mono'
if __name__=='__main__': os.environ['REEL_PROJECT']=sys.argv[2]
PROJ=os.environ.get('REEL_PROJECT','.')
WORDS=json.load(open(f'{PROJ}/words.json')); DUR=round(WORDS[-1][2]+1.1,2)
def cl(x,a=0,b=1): return max(a,min(b,x))
def ease(t,a,b): x=cl((t-a)/(b-a)); return x*x*(3-2*x)
def out(t,a,b): return 1-(1-cl((t-a)/(b-a)))**3
def pop(t,a,d=.32):
    x=cl((t-a)/d)
    if x<=0: return 0
    x-=1; return 1+2.9*x**3+1.9*x*x
def on(t,a,b): return ease(t,a,a+.12)*(1-ease(t,b-.15,b))
def mix(a,b,k): return tuple(p+(q-p)*k for p,q in zip(a,b))
def at(word,n=1,after=0,end=False):
    """start (or end) time of the nth time `word` is said after `after` seconds"""
    for w,s,e,_ in WORDS:
        if s>=after and re.sub(r"[^a-z0-9']",'',w.lower())==word.lower():
            n-=1
            if n==0: return e if end else s
    raise KeyError(word)
def rr(g,x,y,w,h,r):
    r=min(r,w/2,h/2); g.new_path(); g.arc(x+w-r,y+r,r,-math.pi/2,0); g.arc(x+w-r,y+h-r,r,0,math.pi/2); g.arc(x+r,y+h-r,r,math.pi/2,math.pi); g.arc(x+r,y+r,r,math.pi,1.5*math.pi); g.close_path()
def font(g,size,f='Poppins'): g.select_font_face(f,c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_BOLD); g.set_font_size(size)
def adv(g,s): return g.text_extents(s)[4]
def runs(g,parts,x,y,size,f='Poppins',a=1,k=1,anchor=.5):
    if k<=.01 or a<=0: return
    g.save(); g.translate(x,y); g.scale(k,k); font(g,size,f); tot=sum(adv(g,s) for s,_ in parts); p=-tot*anchor
    for s,col in parts: g.move_to(p,size*.35); g.set_source_rgba(*col,a); g.show_text(s); p+=adv(g,s)
    g.new_path(); g.restore()
def text(g,s,x,y,size,col,f='Poppins',a=1,k=1,anchor=.5): runs(g,[(s,col)],x,y,size,f,a,k,anchor)
def title(g,t,a,b,parts,y=320,size=104): 
    if a<=t<b: runs(g,parts,540,y,size,a=on(t,a,b),k=.8+.2*pop(t,a,.28))
def value_box(g,x,y,v,col,w=160,h=170,k=1,a=1,glow=0,vk=1,lift=0):
    """one box of a row: coloured frame, light face, value inside (vk: 0..1 how much of the value shows)"""
    if k<=.01 or a<=.01: return
    g.save(); g.translate(x,y-lift); g.scale(k,k); g.push_group()
    if glow>0: rr(g,-w/2-13,-h/2-13,w+26,h+26,36); g.set_source_rgba(*YEL,glow); g.set_line_width(10); g.stroke()
    rr(g,-w/2,-h/2,w,h,26); g.set_source_rgb(*col); g.fill()
    rr(g,-w/2+15,-h/2+15,w-30,h-30,15); g.set_source_rgb(*mix(INK,CREAM,vk)); g.fill()
    if vk>0: text(g,str(v),0,0,70*(.5+.5*vk),INK,MONO,a=vk)
    g.pop_group_to_source(); g.paint_with_alpha(cl(a)); g.restore()
def badge(g,x,y,s,k=1,col=YEL,r=36,a=1,ink=INK):
    if k<=.01 or a<=0: return
    g.save(); g.translate(x,y); g.scale(k,k); g.arc(0,0,r,0,7); g.set_source_rgba(*col,a); g.fill(); text(g,str(s),0,0,r*1.3,ink,MONO,a=a); g.restore()
def panel(g,x,y,w,h,a=1,k=1,col=DEEP):
    g.save(); g.translate(x,y); g.scale(max(k,.01),max(k,.01)); rr(g,-w/2,-h/2,w,h,32); g.set_source_rgba(*col,a); g.fill_preserve(); g.set_source_rgba(*DIM,a*.6); g.set_line_width(3); g.stroke(); g.restore()
def cross(g,x,y,s,p,a=1,w=24):
    g.set_source_rgba(*COR,a); g.set_line_width(w); g.set_line_cap(c.LINE_CAP_ROUND)
    if p>0: g.move_to(x-s,y+s); g.line_to(x-s+2*s*p,y+s-2*s*p); g.stroke()
def seq(t,events,start=None):
    """value of the last (time,value) event that has happened: seq(t,[(1.2,4),(3.0,9)])"""
    v=start
    for a,x in events:
        if t>=a: v=x
    return v
def row(g,t,values,t0=0,name=None,look=(),glow=(),dim=(),y=880,numbers=True,a=1,hide=()):
    """a row of numbered boxes (up to 7). look=[(time,i),...] moves a pointer under the row; glow/dim/hide are box numbers"""
    n=len(values); pitch=min(184,1000/n); z=pitch/184; X=lambda i:540+(i-(n-1)/2)*pitch
    if name:
        k=pop(t,t0+.1)
        if k>.01: g.save(); g.translate(540,y-190*z); g.scale(k,k); font(g,52,MONO); w=adv(g,name)+90; rr(g,-w/2,-42,w,84,42); g.set_source_rgba(*YEL,a); g.fill(); text(g,name,0,-2,52,INK,MONO,a=a); g.restore()
    for i,v in enumerate(values):
        value_box(g,X(i),y,v,PAL[i%5],k=pop(t,t0+i*.1)*z,glow=1 if i in glow else 0,a=a*(.35 if i in dim else 1),vk=0 if i in hide else 1)
        if numbers: badge(g,X(i),y+150*z,i,pop(t,t0+.3+i*.1)*z,a=a*(.35 if i in dim else 1))
    past=[e for e in look if t>=e[0]]
    if past:
        x=X(past[-1][1]); 
        if len(past)>1: q=ease(t,past[-1][0],past[-1][0]+.25); x=X(past[-2][1])*(1-q)+x*q
        yy=y+(225 if numbers else 130)*z+6*math.sin(t*6); g.new_path(); g.move_to(x,yy); g.line_to(x-34,yy+48); g.line_to(x+34,yy+48); g.close_path(); g.set_source_rgba(*CREAM,a*min(1,(t-past[0][0])/.15)); g.fill()
    return X
def memory(g,t,label,value,t0,y=530,col=TEAL,a=1,changed=None):
    """a named box that remembers one value, such as biggest or total. changed = time of the last change, for a small bounce"""
    k=pop(t,t0)*(1+.12*math.sin(math.pi*cl((t-changed)/.3)) if changed is not None else 1)
    if k<=.01: return
    g.save(); g.translate(540,y); g.scale(k,k); font(g,64); w=adv(g,label); font(g,88,MONO); v=adv(g,str(value)); tot=w+v+150
    rr(g,-tot/2,-75,tot,150,40); g.set_source_rgba(*DEEP,a); g.fill_preserve(); g.set_source_rgba(*col,a); g.set_line_width(8); g.stroke()
    text(g,label,-tot/2+50,0,64,CREAM,a=a,anchor=0); text(g,str(value),tot/2-50,0,88,YEL,MONO,a=a,anchor=1); g.restore()
def codeline(g,t,parts,t0,y=440,size=70,a=1):
    """one short line of code in a dark panel; parts=[(text,colour),...]"""
    k=pop(t,t0); font(g,size,MONO); w=sum(adv(g,s) for s,_ in parts)+110; z=min(1,1000/w)
    if k>.01: panel(g,540,y,w,size*1.9,a,k*z); runs(g,parts,540,y,size,MONO,a=a,k=k*z)
def comment_cta(g,t,t0,word,t_dm):
    """end card: someone types the keyword, then the DM arrives"""
    if t<t0: return
    k=pop(t,t0); panel(g,540,600,880,190,1,k,col=(.13,.155,.28))
    if k>.9:
        g.arc(200,600,48,0,7); g.set_source_rgb(*TEAL); g.fill(); g.arc(200,586,17,0,7); g.set_source_rgb(*CREAM); g.fill(); g.arc(200,632,28,math.pi,0); g.close_path(); g.fill()
        n=int(len(word)*cl((t-t0-.25)/.45)); text(g,word[:n],280,600,86,YEL,a=1,anchor=0)
    k=pop(t,t_dm)
    if k>0:
        g.save(); g.translate(540,900); g.scale(k,k); rr(g,-440,-130,880,260,40); g.set_source_rgb(*BLUE); g.fill()
        text(g,"Your notes and code",0,-55,62,CREAM); rr(g,-250,10,500,90,45); g.set_source_rgb(*CREAM); g.fill(); text(g,"Open notes",0,55,48,INK); g.restore()
        text(g,"sent to your DM",540,1100,56,DIM,a=ease(t,t_dm+.2,t_dm+.5))
# captions
GR=[]
for w in WORDS:
    if not GR or GR[-1][0][3]!=w[3]: GR.append([])
    GR[-1].append(w)
def caption(g,t):
    for n,gr in enumerate(GR):
        a=gr[0][1]; b=min(gr[-1][2]+.4, GR[n+1][0][1] if n+1<len(GR) else 99)
        if a<=t<b:
            size=76; font(g,size); sp=adv(g,' '); ws=[adv(g,w[0]) for w in gr]; tot=sum(ws)+sp*(len(ws)-1); z=min(1,940/tot)*(.9+.1*out(t,a-.03,a+.1))
            g.save(); g.translate(540,1450); g.scale(z,z); x=-tot/2
            for (w,s,e,_),ww in zip(gr,ws):
                g.move_to(x,26); g.text_path(w); g.set_source_rgb(*BG); g.set_line_width(18); g.set_line_join(c.LINE_JOIN_ROUND); g.stroke_preserve(); g.set_source_rgb(*(YEL if s<=t<e else CREAM)); g.fill(); x+=ww+sp
            g.restore(); return
def _bg():
    s=c.ImageSurface(c.FORMAT_RGB24,W,H); g=c.Context(s); p=c.LinearGradient(0,0,0,H)
    for o,q in((0,(.06,.07,.145)),(.55,(.115,.135,.25)),(1,(.06,.07,.14))): p.add_color_stop_rgb(o,*q)
    g.set_source(p); g.paint(); R=random.Random(4)
    for _ in range(70): g.arc(R.random()*W,R.random()*820,R.choice([1.5,2,3]),0,7); g.set_source_rgba(*CREAM,R.uniform(.12,.4)); g.fill()
    return s
def mix_sfx(events,path):
    import numpy as np
    R=48000;N=int(DUR*R);x=np.zeros(N);rng=np.random.default_rng(1)
    def add(t,y):
        i=int(max(t,0)*R); y=y[:max(0,N-i)]; x[i:i+len(y)]+=y
    def noise(d,lo,hi):
        n=int(d*R);F=np.fft.rfft(rng.standard_normal(n));q=np.fft.rfftfreq(n,1/R);F[(q<lo)|(q>hi)]=0;y=np.fft.irfft(F,n);return y/abs(y).max()
    for e in events:
        k,t=e[0],e[1]
        if k=='pop': f=e[2] if len(e)>2 else 520; n=np.arange(int(.11*R))/R; add(t,.15*np.sin(2*np.pi*(f*n+f*2.2*n*n))*np.exp(-n*38))
        elif k=='whoosh': y=noise(e[2] if len(e)>2 else .5,400,3500); add(t,.12*y*np.sin(np.pi*np.linspace(0,1,len(y)))**2)
        elif k=='thud': n=np.arange(int(.2*R))/R; add(t,.3*np.sin(2*np.pi*95*n)*np.exp(-n*22))
        elif k=='bell':
            for j,f in enumerate((1047,1319,1568)): n=np.arange(int(.7*R))/R; add(t+j*.07,.05*np.sin(2*np.pi*f*n)*np.exp(-n*7))
        elif k=='tick': y=noise(.02,1500,6000); add(t,.08*y)
    w=wave.open(path,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); w.close()
def main():
    cmd,proj=sys.argv[1],sys.argv[2]
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    sp=importlib.util.spec_from_file_location('scene',f'{proj}/scene.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); bg=_bg()
    def frame(t):
        s=c.ImageSurface(c.FORMAT_RGB24,W,H); g=c.Context(s); g.set_source_surface(bg); g.paint(); m.scene(g,t); caption(g,t); return s
    if cmd=='still':
        ts=[float(x) for x in sys.argv[3:]]; w,h,cols=300,533,7; S=c.ImageSurface(c.FORMAT_RGB24,w*cols,h*math.ceil(len(ts)/cols)); G=c.Context(S)
        for i,t in enumerate(ts): G.save(); G.translate(i%cols*w,i//cols*h); G.scale(w/W,h/H); G.set_source_surface(frame(t)); G.paint(); G.restore()
        S.write_to_png(f'{proj}/stills.png'); print('duration',DUR)
    elif cmd=='part':
        a,b,o=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
        for n in range(a,b): p.stdin.write(bytes(frame(n/FPS).get_data()))
        p.stdin.close(); sys.exit(p.wait())
    elif cmd=='render':
        o=sys.argv[3]; N=int(DUR*FPS); K=os.cpu_count() or 2; cut=[N*i//K for i in range(K+1)]; parts=[os.path.abspath(f'{proj}/part{i}.mp4') for i in range(K)]
        ps=[subprocess.Popen([sys.executable,__file__,'part',proj,str(cut[i]),str(cut[i+1]),parts[i]]) for i in range(K)]
        if any(p.wait() for p in ps): sys.exit('render failed')
        mix_sfx(getattr(m,'SFX',[]),f'{proj}/sfx.wav'); open(f'{proj}/parts.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
        flt=f'[1]aresample=48000,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,apad=whole_dur={DUR}[v];[2]volume=0.55[s];[v][s]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=0,pan=stereo|c0=c0|c1=c0[o]'
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',f'{proj}/parts.txt','-i',f'{proj}/voice.wav','-i',f'{proj}/sfx.wav','-filter_complex',flt,'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(N/FPS),'-movflags','+faststart',o],check=True)
        for p in parts: os.remove(p)
        print('made',o,DUR,'s')
if __name__=='__main__': main()

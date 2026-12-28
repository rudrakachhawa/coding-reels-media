"""python3 voice.py PROJECT  ->  PROJECT/voice.wav + PROJECT/words.json
script.json: {"voice":"am_fenrir","speed":1.0,"lang":"en-us","lines":[["Ever washed|a stack of plates?",0.35], ...]}
"|" splits caption groups; the number is the pause after the line, in seconds."""
import sys, os, json, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from pocketsphinx import Decoder
P=sys.argv[1]; D=os.environ.get('REEL_MODELS',os.path.expanduser('~/.reel-models'))
S=json.load(open(f'{P}/script.json')); k=Kokoro(f'{D}/kokoro-v1.0.onnx',f'{D}/voices-v1.0.bin')
dic=Decoder(samprate=16000,loglevel='FATAL')
def align(a,r,words):
    """word times inside one line; falls back to word length if the aligner can't place it"""
    dur=len(a)/r; clean=[re.sub(r"[^a-z']",'',w.lower().replace('’',"'")) for w in words]
    try:
        if S.get('lang','en-us')[:2]!='en' or any(not w or dic.lookup_word(w) is None for w in clean): raise ValueError
        n=int(len(a)*16000/r); b=np.interp(np.arange(n)*r/16000,np.arange(len(a)),a)
        d=Decoder(samprate=16000,loglevel='FATAL',lm=None); d.set_align_text(' '.join(clean)); d.start_utt()
        d.process_raw((np.clip(b,-1,1)*32000).astype('<i2').tobytes(),full_utt=True); d.end_utt()
        g=[(s.start_frame/100,(s.end_frame+1)/100) for s in d.seg() if s.word[0] not in '<[']
        if len(g)!=len(words): raise ValueError
        return g,'aligned'
    except Exception:
        L=[len(w)+1.5 for w in words]; c=np.cumsum([0]+L)/sum(L)*dur
        return list(zip(c[:-1],c[1:])),'estimated'
out=[];W=[];t=0;grp=0
for i,(line,pause) in enumerate(S['lines']):
    txt=line.replace('|',' '); a,r=k.create(S.get('say',{}).get(str(i),txt),voice=S['voice'],speed=S.get('speed',1.0),lang=S.get('lang','en-us'))
    a=a.squeeze(); z=np.where(abs(a)>.01)[0]; a=a[max(0,z[0]-int(.03*r)):z[-1]+int(.08*r)].copy()
    n=int(.012*r); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n)
    g,how=align(a,r,txt.split()); j=0
    for part in line.split('|'):
        for w in part.split(): W.append([w,round(t+g[j][0],2),round(t+g[j][1],2),grp]); j+=1
        grp+=1
    print(f'{t:6.2f}-{t+len(a)/r:6.2f} {how:9} {txt}   [{k.tokenizer.phonemize(txt,S.get("lang","en-us"))}]')
    out+=[a,np.zeros(int(pause*r))]; t+=len(a)/r+pause
sf.write(f'{P}/voice.wav',np.concatenate(out),r); json.dump(W,open(f'{P}/words.json','w'),ensure_ascii=False)
print('total',round(t,2),'s'); print(*[f'{w}:{a}' for w,a,_,_ in W])

"""Builds one notes page. In PROJECT/page.py:
    from notepage import *
    check(JAVA,PYTHON,CPP)                 # runs all three; stops if the outputs differ
    save('biggest','Find the biggest number','One plain sentence.',BODY,'/path/to/repo')
Page address: https://rkdevv-notes.embarko.app/n/?note=biggest#biggest"""
import html,os,subprocess,tempfile,json,glob
def code(java,python,cpp):
    L=[('Java',java),('Python',python),('C++',cpp)]
    t=''.join(f'<button role="tab" aria-selected="{"true" if i==0 else "false"}">{n}</button>' for i,(n,_) in enumerate(L))
    p=''.join(f'<pre{"" if i==0 else " hidden"}><code>{html.escape(s.strip(chr(10)),quote=False)}</code></pre>\n' for i,(_,s) in enumerate(L))
    return f'<div class="code"><div class="bar"><div class="tabs" role="tablist">{t}</div><button class="copy">Copy code</button></div>\n{p}</div>'
def check(java,python,cpp):
    r=[]
    with tempfile.TemporaryDirectory() as d:
        for f,s in(('Main.java',java),('m.py',python),('m.cpp',cpp)): open(f'{d}/{f}','w').write(s)
        for cmd in('javac Main.java && java Main','python3 m.py','g++ -std=c++17 -Wall -o m m.cpp && ./m'):
            q=subprocess.run(cmd,shell=True,cwd=d,capture_output=True,text=True,timeout=90); assert q.returncode==0,q.stderr; r.append(q.stdout.split())
    assert r[0] and r[0]==r[1]==r[2],r; print('all three print',' '.join(r[0])); return r[0]
def boxes(name,values):
    """tappable row of numbered boxes"""
    b=''.join(f'<button data-i="{i}"><b>{html.escape(str(v))}</b><i>{i}</i></button>' for i,v in enumerate(values))
    return f'<section class="demo" id="row"><p class="hint">Tap a box to open it</p><div class="name">{name}</div><div class="boxes">{b}</div><output aria-live="polite"><code>{name}[<b>0</b>]</code> gives <strong>{html.escape(str(values[0]))}</strong></output></section>'
def steps_table(head,rows):
    """shows how values change step by step"""
    e=lambda x:html.escape(str(x))
    return '<table class="trace"><tr>'+''.join(f'<th>{e(h)}</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join(f'<td>{e(c)}</td>' for c in r)+'</tr>' for r in rows)+'</table>'
def save(slug,title,desc,body,repo):
    json.dump({'title':title,'desc':desc,'body':f'<h1>{title}</h1>\n<p class="lead">{desc}</p>\n{body}'},open(f'{repo}/notes/{slug}.json','w'),ensure_ascii=False); index(repo); print('saved',slug)
def index(repo):
    """list of all notes, shown when a link arrives without its name"""
    L=[]
    for f in sorted(glob.glob(f'{repo}/notes/*.json')):
        n=os.path.basename(f)[:-5]
        if n!='index': L.append([n,json.load(open(f))['title']])
    json.dump(L,open(f'{repo}/notes/index.json','w'),ensure_ascii=False)

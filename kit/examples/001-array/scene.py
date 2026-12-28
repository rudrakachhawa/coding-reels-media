from reelkit import *
V=[85,92,78,64,71]
T5=at('five'); FH=at('five',3); LOT=at('lot'); ARR=at('array'); ROW=at('row'); NAME=at('name'); KEEP=at('keeps')
NUM=at('number'); QUICK=at('quickly'); WE=at('we',2); ZERO=at('zero'); NOT=at('not'); SO1=at('so',2+1); FB=at('first'); THIRD=at('third'); TWO=at('two'); NOS=at('no')
CH=at('change'); OP2=at('open',2); NEW=at('new'); CATCH=at('catch'); SQ=at('squeeze'); MID=at('middle'); EV=at('everyone'); STEP=at('step'); REM=at('remember'); ONE=at('one',1,REM); MANY=at('many'); CNT=at('counting',1,MANY); COM=at('comment'); SEND=at('send')
def note(g,x,y,s,v,col,a=1,rot=0):
    g.save(); g.translate(x,y); g.rotate(rot); g.scale(s,s); rr(g,-75,-75,150,150,8); g.set_source_rgba(*col,a); g.fill()
    if s>.45: text(g,str(v),0,4,64,INK,a=a)
    g.restore()
def scene(g,t):
    # five notes, then five hundred
    if t<ARR+.6:
        title(g,t,-1,FH-.05,[("5",YEL),(" friends",CREAM)],size=116)
        if FH-.05<=t: runs(g,[(str(int(5+495*out(t,FH,FH+1.0))),COR),(" friends?",CREAM)],540,320,112,a=1-ease(t,ARR-.35,ARR-.15),k=.8+.2*pop(t,FH,.28))
        go=ease(t,FH,FH+.5); suck=ease(t,ARR-.4,ARR+.15)
        for i in range(500):
            r=(i*137%500)/500; tx,ty=79+(i%20)*48.5,470+(i//20)*34.5
            if i<5:
                k=pop(t,-.5+i*.28); x0,y0=(290,560,790,400,680)[i],(640,600,660,900,910)[i]; x=x0+(tx-x0)*go; y=y0+(ty-y0)*go; s=k*(1.25+(.2-1.25)*go); rot=(-.08,.06,.1,.05,-.07)[i]*(1-go)
            else: s=.2*pop(t,FH+.15+r*.95,.2); x,y,rot=tx,ty,0
            x+=(540-x)*suck; y+=(860-y)*suck; s*=1-suck*.9
            if s>.025 and suck<1: note(g,x,y,s,V[i%5],PAL[i if i<5 else (i*7+i//20*3+i//3)%5],rot=rot)
    if t<ARR+.1: return
    # the word, then the row
    title(g,t,ARR,ROW-.3,[("array",YEL)],y=860,size=190)
    if t<ROW-.25: return
    end=ease(t,COM-.3,COM-.05); al=1-end
    if al<=0: comment_cta(g,t,COM,"ARRAY",SEND); return
    ins=ease(t,SQ,SQ+.55); mv=out(t,EV+.1,EV+.75)
    pitch=184; z=1-.13*ease(t,SQ-.1,SQ+.4)
    drop=ease(t,REM-.1,REM+.25)
    g.save(); g.push_group(); g.translate(540,880+130*drop); g.scale(z,z)
    # name tag
    k=pop(t,NAME)
    if k>0: g.save(); g.translate(0,-190); g.scale(k,k); rr(g,-140,-45,280,90,45); g.set_source_rgb(*YEL); g.fill(); text(g,"marks",0,-2,56,INK,MONO); g.restore()
    third=on(t,THIRD,CH-.05); foc=max(on(t,FB-.05,THIRD-.15),0)
    for i in range(5):
        px=((i-2)*(1-mv)+((i+1 if i>=2 else i)-2.5)*mv)*pitch; tb=ROW+i*.12; k=pop(t,tb); v=V[i]; gl=0; lift=0
        if i==2 and t>NEW: v=95
        if i==2: gl=max(on(t,TWO-.1,CATCH-.4),0); lift=26*max(on(t,TWO-.1,CATCH-.4),0)
        if i==0: gl=foc
        if i>=2: lift+=14*math.sin(math.pi*cl((t-EV-.1)/.65))
        vk=out(t,KEEP+i*.12,KEEP+.3+i*.12)
        if i==2: vk*=1-(on(t,OP2,NEW+.02) if t<NEW+.02 else 0)
        dim=.35*on(t,TWO-.1,CATCH-.4)*(i!=2)
        value_box(g,px,0,v,PAL[i],k=k,glow=gl,vk=vk,lift=lift,a=1-dim)
        lab=i+(1 if i>=2 and mv>.5 else 0)
        badge(g,px,150,lab,pop(t,NUM+i*.13)*(1+.25*foc*(i==0)),a=1-dim)
    if t>SQ:
        y=-330*(1-out(t,EV+.05,EV+.6))
        value_box(g,-.5*pitch,y,70,YEL,k=pop(t,SQ),glow=on(t,SQ,REM))
        badge(g,-.5*pitch,150,2,pop(t,EV+.7))
    g.pop_group_to_source(); g.paint_with_alpha(al); g.restore()
    title(g,t,ROW,KEEP-.15,[("a row of ",CREAM),("boxes",YEL)])
    title(g,t,KEEP-.1,NUM-.5,[("1 box = ",CREAM),("1 thing",YEL)])
    title(g,t,NUM-.4,WE-.1,[("every box has a ",CREAM),("number",YEL)],size=80)
    if WE-.05<t<FB-.3:
        a=on(t,WE-.05,FB-.3); text(g,"we start at",540,290,76,CREAM,a=a); text(g,"0",410,490,270,YEL,MONO,a=a,k=pop(t,ZERO)); text(g,"1",670,490,270,DIM,MONO,a=a,k=pop(t,NOT,.2)); cross(g,670,490,105,out(t,NOT+.25,NOT+.42),a)
    title(g,t,FB-.25,THIRD-.2,[("first box = number ",CREAM),("0",YEL)],size=80)
    if THIRD-.15<t<CH-.1:
        a=on(t,THIRD-.15,CH-.1); text(g,"third mark?",540,300,96,CREAM,a=a)
        for j,s in enumerate(("1st","2nd","3rd")): text(g,s,540+(j-2)*pitch,560,56,YEL if j==2 else DIM,a=a,k=pop(t,THIRD+.2+j*.2))
        if t>TWO: panel(g,540,440,560,130,a,pop(t,TWO)); runs(g,[("marks[",CREAM),("2",YEL),("]",CREAM)],540,440,82,MONO,a=a,k=pop(t,TWO))
    title(g,t,CH-.1,CATCH-.45,[("78",DIM),(" to ",DIM),("95",YEL)],size=120)
    title(g,t,CATCH-.4,SQ-.1,[("one ",CREAM),("catch",COR)],size=120)
    title(g,t,SQ-.05,EV-.05,[("add ",CREAM),("70",YEL),(" in the middle",CREAM)],size=84)
    title(g,t,EV,REM-.1,[("everyone ",CREAM),("moves",COR)],size=108)
    for j,(tt,p) in enumerate(((ONE,[("1 ",YEL),("name",CREAM)]),(MANY,[("many ",YEL),("boxes",CREAM)]),(CNT,[("starts from ",CREAM),("0",YEL)]))):
        if t>tt: runs(g,p,540,330+j*125,96,a=al,k=pop(t,tt))
SFX=[('pop',-.0+i*.28,420+50*i) for i in range(5)]+[('tick',FH+.15+i*.07) for i in range(14)]+[('whoosh',ARR-.4),('pop',ARR,500)]+[('pop',ROW+i*.12,440+40*i) for i in range(5)]+[('pop',NAME,620)]+[('pop',NUM+i*.13,600+50*i) for i in range(5)]+[('pop',ZERO,420),('whoosh',NOT+.2,.25),('pop',TWO,640),('pop',NEW,700),('thud',CATCH),('whoosh',SQ,.4),('whoosh',EV+.05,.6),('thud',EV+.7),('pop',ONE,500),('pop',MANY,580),('pop',CNT,660),('pop',COM,560)]+[('tick',COM+.25+i*.09) for i in range(5)]+[('bell',SEND)]

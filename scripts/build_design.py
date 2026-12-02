"""Build the editable, self-contained SVG artwork (Python 3 standard library)."""
from pathlib import Path
from html import escape
import math, random
ROOT=Path(__file__).resolve().parents[1]/'assets'
ROOT.mkdir(exist_ok=True)
C='#64e9ff'; V='#b696ff'; WHITE='#e8f3ff'; MUTED='#a5b9d8'
def t(x,y,s,size=20,color=WHITE,weight=400,extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" {extra}>{escape(s)}</text>'
def line(x,y,x2,y2,color=C,opacity=.6): return f'<path d="M{x} {y} L{x2} {y2}" stroke="{color}" stroke-opacity="{opacity}" fill="none"/>'
def panel(w,h,body,label='',accent=C):
    return svg(w,h, f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="19" fill="url(#bg)" stroke="url(#edge)" stroke-width="1.4"/><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="18" fill="url(#grid)" opacity=".38"/><path d="M20 2 H{w*.4} L{w*.4-15} 5 H20 Z" fill="{accent}" opacity=".85"/>'+ (t(24,31,label,17,accent,700,'letter-spacing="2"')+line(24,44,w-24,44,accent,.2)+t(w-56,31,'///',16,V,700) if label else '')+body)
def svg(w,h,body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Arial, Helvetica, sans-serif" role="img">
<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#101e38"/><stop offset=".52" stop-color="#091322"/><stop offset="1" stop-color="#14132d"/></linearGradient><linearGradient id="edge" x2="1" y2="1"><stop stop-color="#38d6ed"/><stop offset=".48" stop-color="#273b64"/><stop offset="1" stop-color="#9d6efa"/></linearGradient><linearGradient id="ice" x2="1" y2="1"><stop stop-color="#e7fcff"/><stop offset=".42" stop-color="#35d6ff"/><stop offset="1" stop-color="#a278ff"/></linearGradient><linearGradient id="glass" x2="1" y2="1"><stop stop-color="#77ebff" stop-opacity=".42"/><stop offset="1" stop-color="#7959ff" stop-opacity=".12"/></linearGradient><radialGradient id="halo"><stop stop-color="#396be8" stop-opacity=".48"/><stop offset="1" stop-color="#10162d" stop-opacity="0"/></radialGradient><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" stroke="#5689d1" stroke-opacity=".16" fill="none"/></pattern><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>{body}</svg>'''
def write(name,s): (ROOT/(name+'.svg')).write_text(s,encoding='utf-8')
def diamond(x,y,r,color=C):
    return f'<path d="M{x} {y-r}l{r} {r/2} 0 {r} -{r} {r/2} -{r} -{r/2} 0 -{r}Z" fill="url(#glass)" stroke="{color}" stroke-width="1.4"/><path d="M{x-r} {y-r/2}l{r} {r/2} {r} -{r/2} M{x} {y}v{r*1.5}" fill="none" stroke="{color}" stroke-width="1.1"/>'
def chip(x,y,w,s,color=C):
    return f'<rect x="{x}" y="{y}" width="{w}" height="27" rx="7" fill="#13283e" stroke="{color}" stroke-opacity=".47"/>'+t(x+w/2,y+18,s,13,color,600,'text-anchor="middle"')
def orbit(cx,cy,rx,ry,color=C,rotate=0):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{color}" stroke-width="1.2" opacity=".8" transform="rotate({rotate} {cx} {cy})"/>'
def mountain(w,y):
    rng=random.Random(4); a=''; rows=[]
    for j in range(5):
        row=[]
        for i in range(22):
            x=i*w/21; amp=(math.sin(i*.73)**2)*24+ rng.random()*10; row.append((x,y+j*9-amp*(1-j/6)))
        rows.append(row)
        a+=f'<polyline points="'+ ' '.join(f'{x:.1f},{z:.1f}' for x,z in row)+f'" fill="none" stroke="{C if j%2==0 else V}" opacity=".35"/>'
    for j in range(4):
        for i in range(21):
            a+=line(*rows[j][i],*rows[j+1][i],V,.22)+line(*rows[j][i],*rows[j+1][i+1],C,.2)
    return a
# Hero: layered planet, orbiting holographic cube, floating nodes, light sweeps.
w,h=1000,325
b='<ellipse cx="775" cy="130" rx="300" ry="230" fill="url(#halo)"/><path d="M530 232 Q598 -44 1000 19 L1000 0 H630 Z" fill="#173d79" opacity=".25"/><path d="M530 232 Q598 -44 1000 19" fill="none" stroke="#269dff" stroke-width="3" filter="url(#glow)"/>'
rng=random.Random(22)
for i in range(95):
    x=rng.randrange(18,982); y=rng.randrange(15,295); r=rng.choice([.6,.9,1.3]); b+=f'<circle cx="{x}" cy="{y}" r="{r}" fill="{C if i%3 else V}" opacity=".35">'+(f'<animate attributeName="opacity" values=".15;.9;.15" dur="{3+i%5}s" begin="{i%4}s" repeatCount="indefinite"/>' if i%5==0 else '')+'</circle>'
b+=mountain(w,281)+t(32,37,'4vvvv  /  sw-8189',17,C,700,'letter-spacing="2"')+t(970,37,'PERSONAL PROFILE  //  01',13,MUTED,600,'text-anchor="end" letter-spacing="2"')
b+=t(32,112,"Hi, I'm",48,WHITE,700)+t(224,112,'4vvvv.',68,'url(#ice)',800,'font-style="italic"')+t(34,153,'AI Agent Developer  /  Security Explorer',22,WHITE,600)+t(34,184,'Building intelligent systems.',21,MUTED)+t(34,212,'Exploring secure and reliable AI.',21,MUTED)
b+='<rect x="34" y="239" width="434" height="38" rx="8" fill="#071826" stroke="#25667d"/>'+t(48,264,'>  AI  /  SECURITY  /  ENGINEERING',15,C,700,'letter-spacing="1.2"')+'<rect x="414" y="250" width="8" height="15" fill="#64e9ff"><animate attributeName="opacity" values="1;1;0;0;1" dur="1.2s" repeatCount="indefinite"/></rect>'
for k in range(3): b+=orbit(755,244,145-k*23,32-k*5,C if k%2==0 else V)
b+='<ellipse cx="755" cy="244" rx="90" ry="20" fill="#37b9ff" opacity=".13"/><path d="M690 235L717 181H793L820 235Z" fill="url(#glass)" opacity=".32"/>'
b+='<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" dur="4s" repeatCount="indefinite"/>'+diamond(755,135,66)+diamond(755,135,48,V)+orbit(755,136,102,34,V,-17)+orbit(755,136,100,30,C,23)+t(755,147,'AI',43,'url(#ice)',800,'text-anchor="middle"')+'</g>'
for j,(x,y,s) in enumerate([(558,78,'AGENT'),(847,77,'SECURITY'),(543,180,'RAG'),(857,180,'LLM')]):
    b+=line(x+47,y+22,755,135,C,.28)+f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 {(-1)**j*5};0 0" dur="{3.4+j*.7}s" repeatCount="indefinite"/><rect x="{x}" y="{y}" width="110" height="44" rx="9" fill="url(#glass)" stroke="{C if j%2==0 else V}"/><rect x="{x+5}" y="{y+5}" width="100" height="34" rx="6" fill="#0a172d" fill-opacity=".65"/>'+t(x+55,y+28,s,15,WHITE,700,'text-anchor="middle" letter-spacing="1"')+'</g>'
b+='<circle cx="0" cy="0" r="3" fill="#aefaff" filter="url(#glow)"><animateMotion path="M610 244 a145 32 0 1 0 290 0 a145 32 0 1 0 -290 0" dur="7s" repeatCount="indefinite"/></circle>'
write('hero',panel(w,h,b))
# about / tech panels
b=diamond(74,124,35,V)+orbit(74,151,51,13)+t(74,130,'4v',22,WHITE,700,'text-anchor="middle"')
for i,(a,s) in enumerate([('BACKGROUND','Network Engineering'),('FOCUS','AI Agents + AI Security'),('ENGINEERING','LLM Apps / Backend Systems'),('MISSION','Build reliable intelligent systems')]):
    y=72+i*36; b+=t(137,y,a,10,C,700,'letter-spacing="1.1"')+t(137,y+17,s,16,WHITE,600)
b+=mountain(480,219)
write('about',panel(490,250,b,'01 / ABOUT ME'))
b=''
for i,(a,ss) in enumerate([('LANGUAGES',['Python','Java']),('AI / AGENT',['LangChain','LangGraph','RAG']),('BACKEND',['FastAPI','Spring Boot','SQLAlchemy']),('DATA / INFRA',['PostgreSQL','MySQL','Milvus','Docker','Git'])]):
    y=57+i*45; b+=t(24,y+12,a,10,C,700,'letter-spacing=".7"'); x=24
    for s in ss:
        wid=max(47,len(s)*7+20); b+=chip(x,y+17,wid,s,V if i%2 else C); x+=wid+7
write('stack',panel(490,250,b,'02 / TECH STACK',V))
# Projects: geometric icon per project, independent link wrapping in README.
projects=[('rag','LLM-GA RAG Optimization','LLM-assisted genetic algorithms','for retrieval configuration.',['Python','LLM','RAG'],'stack'),('learning','Learning Platform','Online learning platform and','Java application practice.',['Java','Web'],'cap'),('hegcl','HEGCL','Hypergraph contrastive learning','reproduction and experiments.',['Python','PyTorch','Graph'],'graph'),('dataset','UAV Patent Dataset','Patent data construction and','citation network analysis.',['Dataset','Research'],'data')]
for i,(name,title,d1,d2,tags,typ) in enumerate(projects):
    x,y=62,77; b='<ellipse cx="62" cy="93" rx="65" ry="72" fill="url(#halo)"/>'+orbit(x,109,44,13,V)
    if typ=='stack':
        for z in [15,0,-15]: b+=f'<path d="M62 {y-23+z}l34 16 -34 16 -34 -16 Z" fill="url(#glass)" stroke="{C}"/><path d="M28 {y-7+z}v8l34 16 34 -16v-8" fill="url(#glass)" stroke="{V}"/>'
    elif typ=='cap': b+='<path d="M20 65L62 42 104 65 62 87Z M38 75V94Q62 111 86 94V75 M102 65V100" fill="url(#glass)" stroke="#b696ff" stroke-width="2"/>'
    elif typ=='graph':
        pts=[(62,40),(29,73),(95,73),(48,109),(83,109)];
        for a,c in [(0,1),(0,2),(1,2),(1,3),(2,4),(3,4),(0,4)]: b+=line(*pts[a],*pts[c],V,.8)
        for xx,yy in pts:b+=f'<circle cx="{xx}" cy="{yy}" r="7" fill="url(#ice)" stroke="#d2e9ff"/>'
    else:
        for yy in [92,74,56]: b+=f'<path d="M31 {yy}v14c0 14 62 14 62 0v-14" fill="url(#glass)" stroke="{C}"/><ellipse cx="62" cy="{yy}" rx="31" ry="11" fill="#12375a" stroke="{C}"/>'
    b+=t(121,40,title,20,WHITE,700)+t(121,65,d1,15,MUTED)+t(121,85,d2,15,MUTED)+t(460,30,'↗',22,C,700,'text-anchor="end"')
    xx=121
    for s in tags:
        wid=len(s)*7+21; b+=chip(xx,103,wid,s,C if i%2==0 else V); xx+=wid+7
    write('project-'+name,panel(490,146,b,accent=C if i%2==0 else V))
# research map
b=diamond(103,126,49,V)+orbit(103,159,75,17,C)+t(103,128,'AI',30,WHITE,700,'text-anchor="middle"')+t(103,151,'SECURITY',10,C,700,'text-anchor="middle" letter-spacing="1.5"')
for j,(yy,title,items,color) in enumerate([(83,'Agent Security',['Prompt Injection','Secure Tool Use','Behavior Evaluation'],C),(160,'Intelligent Systems',['RAG','Multi-Agent','LLM Applications'],V)]):
    b+=f'<path d="M155 127 H190 V{yy} H222" stroke="{color}" fill="none" stroke-width="1.5"/><circle cx="222" cy="{yy}" r="4" fill="{color}"/>'+t(240,yy+5,title,22,WHITE,700); x=240
    for s in items:
        wid=len(s)*8+26; b+=chip(x,yy+17,wid,s,color); x+=wid+12
b+=t(965,222,'RESEARCH IN PROGRESS',11,MUTED,600,'text-anchor="end" letter-spacing="2"')
write('research',panel(1000,240,b,'04 / RESEARCH INTERESTS'))
b=''
for i,(s,small) in enumerate([('Multi-Agent','Workflow orchestration'),('LLM Security','Trust boundaries'),('RAG Optimization','Retrieval evaluation')]):
    x=24+i*321; b+=f'<rect x="{x}" y="56" width="310" height="78" rx="12" fill="url(#glass)" stroke="#445c8f"/>'+diamond(x+35,91,17,C if i%2==0 else V)+t(x+68,88,s,19,WHITE,700)+t(x+68,110,small,14,MUTED)
write('exploring',panel(1000,151,b,'06 / CURRENTLY EXPLORING',V))
b=mountain(1000,75)+t(500,46,'Learn deeply. Build patiently. Keep exploring.',23,'url(#ice)',700,'text-anchor="middle"')+t(500,70,'ALWAYS LEARNING  /  ALWAYS BUILDING',11,MUTED,600,'text-anchor="middle" letter-spacing="3"')
write('footer',panel(1000,105,b))

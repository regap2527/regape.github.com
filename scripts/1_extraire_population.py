import pandas as pd, unicodedata, re, json
f='Population_communes.xlsx'
x=pd.ExcelFile(f)
def norm(s):
    s=unicodedata.normalize('NFD',str(s).strip().lower())
    s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    return re.sub(r'[^a-z0-9]+',' ',s).strip()
def num(v):
    if v is None or (isinstance(v,float) and pd.isna(v)): return None
    s=str(v).replace(' ','').replace('\xa0','').replace(' ','').replace(',','.')
    try: return float(s)
    except: return None
# totaux par préfecture (Page038 haut)
d0=x.parse('Page038',header=None)
preftot={}
for i in range(4,47):
    n=d0.iloc[i,0]
    if isinstance(n,str) and not n.startswith('Région') and n!='Ensemble':
        n=re.sub(r'\[image\]\s*','',n)
        preftot[norm(n)]=num(d0.iloc[i,5])
print(len(preftot),'préfectures dans les totaux',sum(preftot.values()))
pages=sorted([s for s in x.sheet_names if s.startswith('Page') and s!='Page038'])
seq=[]   # ('row',name,pop) ou ('cut',)
for s in pages:
    df=x.parse(s,header=None)
    pc=None
    for i in range(0,3):
        for j,v in enumerate(df.iloc[i]):
            if isinstance(v,str) and 'Population' in v: pc=j
    for i in range(2,len(df)):
        name=df.iloc[i,0]; pv=num(df.iloc[i,pc])
        if isinstance(name,str) and name.startswith('Source'): break
        if isinstance(name,str) and name.strip():
            n=name.strip()
            if n.startswith(('Sous pr','Ensemble','Région de')): continue
            if n.startswith('Préfecture de'): seq.append(('cut',)); continue
            seq.append(('row',n,pv,s))
        else:
            if pv is None: seq.append(('cut',))
            else: seq.append(('row','SANS NOM',pv,s))
groups=[[]]
prev=None
for it in seq:
    if it[0]=='cut':
        if groups[-1]: groups.append([])
        prev=None; continue
    n=norm(it[1])
    if it[1]=='SANS NOM':
        groups[-1].append(it); continue
    if prev is not None and n<prev and groups[-1]:
        groups.append([])
    groups[-1].append(it); prev=n
groups=[g for g in groups if g]
print(len(groups),'groupes')
inv={}
for k,v in preftot.items(): inv.setdefault(int(v),[]).append(k)
ok=0
for gi,g in enumerate(groups):
    tot=sum(r[2] or 0 for r in g)
    m=inv.get(int(tot))
    print(gi,len(g),int(tot),m,[r[1] for r in g][:3])
    if m: ok+=1
print('groupes validés',ok)
json.dump({'groups':[[(r[1],r[2]) for r in g] for g in groups],'preftot':preftot},open('work/groups.json','w'),ensure_ascii=False)

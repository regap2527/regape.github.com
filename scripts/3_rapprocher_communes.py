import json, unicodedata, re, shapefile, difflib, collections
from shapely.geometry import shape
S='work/'
D='Donnees/'
units=json.load(open(S+'pref_units.json'))
def norm(s):
    s=unicodedata.normalize('NFD',str(s).strip().lower())
    s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    return re.sub(r'[^a-z0-9]+',' ',s).strip()
def key(n):
    n=re.sub(r'\([^)]*\)','',n); k=norm(n)
    k=re.sub(r'^cu ','',k); k=re.sub(r'\bcentre\b','',k)
    return k.replace(' ','')
def cpre(c): return norm(c['PRE']).replace(' ','')
r=shapefile.Reader(D+'Communes',encoding='utf-8')
recs=[]
for sr in r.iterShapeRecords():
    d=sr.record.as_dict(); g=shape(sr.shape.__geo_interface__)
    d['_area']=g.area; recs.append(d)
# unités : liste plate avec préfecture d'origine
U=[]
for pre,us in units.items():
    for n,p in us: U.append({'pre':pre,'name':n,'key':key(n) if n!='SANS NOM' else '?','pop':p,'used':False})
pop=[None]*len(recs); how=['']*len(recs)
def sim(a,b):
    if not a or not b: return 0
    s=difflib.SequenceMatcher(None,a,b).ratio()
    if len(a)>=4 and len(b)>=4 and (a in b or b in a): s=max(s,.9)
    return s
def take(i,u,h): pop[i]=u['pop'];u['used']=True;how[i]=h
# 1) exact (clé identique) dans la préfecture ; communes "Centre" -> CU préfecture
for i,c in enumerate(recs):
    pre=cpre(c); nm=c['SUBPRE'].strip()
    k=key(nm) if nm else ''
    if nm=='' and pre=='conakry': k='kaloum'
    elif 'centre' in norm(nm): k=key(c['PRE'].replace("'",''))
    for u in U:
        if u['pre']==pre and not u['used'] and (u['key']==k or u['key']==k.replace('nzerekore','nzerekore')):
            take(i,u,'exact');break
# 2) approchant dans la préfecture
for i,c in enumerate(recs):
    if pop[i] is not None or cpre(c)=='mangrove':continue
    k=key(c['SUBPRE']);best=None
    for u in U:
        if u['pre']==cpre(c) and not u['used']:
            s=sim(k,u['key'])
            if s>=.78 and (not best or s>best[0]):best=(s,u)
    if best: take(i,best[1],'approchant')
# 3) unité sans nom : seule commune restante de la préfecture
for pre in set(cpre(c) for c in recs):
    left=[i for i,c in enumerate(recs) if cpre(c)==pre and pop[i] is None and pre!='mangrove']
    ul=[u for u in U if u['pre']==pre and not u['used'] and u['name']=='SANS NOM']
    if len(left)==1 and len(ul)==1: take(left[0],ul[0],'par élimination')
# 4) approchant toutes préfectures confondues
for i,c in enumerate(recs):
    if pop[i] is not None or cpre(c)=='mangrove' or not c['SUBPRE'].strip():continue
    k=key(c['SUBPRE']);best=None
    for u in U:
        if not u['used']:
            s=sim(k,u['key'])
            if s>=.85 and (not best or s>best[0]):best=(s,u)
    if best: take(i,best[1],'autre préfecture')
# 5) reste : population des unités sans polygone répartie à la surface dans leur préfecture
pool=collections.Counter()
for u in U:
    if not u['used']: pool[u['pre']]+=u['pop']
n_unmatched=collections.Counter()
for pre,tot in pool.items():
    idx=[i for i,c in enumerate(recs) if cpre(c)==pre and not (pre=='conakry' and c['SUBPRE'].strip()=='')]  # Kaloum déjà exact
    A=sum(recs[i]['_area'] for i in idx)
    for i in idx:
        add=tot*recs[i]['_area']/A
        pop[i]=(pop[i] or 0)+add
        how[i]+=('+' if how[i] else '')+'résidu'
for i in range(len(recs)):
    if pop[i] is None: pop[i]=0; how[i]='aucune'
tot=sum(pop); ref=sum(sum(p for _,p in v) for v in units.values())
print('population répartie',round(tot),'/ total RGPH-4',round(ref))
print(collections.Counter(h.split('+')[0] for h in how))
print('résidu par préfecture:',{k:round(v) for k,v in pool.items() if v>0})
print('unités sans polygone:',sum(1 for u in U if not u['used']),'unités',len(U))
json.dump([round(p,1) for p in pop],open(S+'pop2025.json','w'))
# totaux préfecture 2025
pt=json.load(open(S+'groups.json'))['preftot']
json.dump(pt,open(S+'preftot2025.json','w'),ensure_ascii=False)
for i,c in enumerate(recs):
    if how[i] in ('','aucune') or cpre(c)=='mangrove': print('!!',c['SUBPRE'],c['PRE'],how[i],pop[i])

import json, unicodedata, re, shapefile, collections
G=json.load(open('work/groups.json'))
groups=G['groups']; pt=G['preftot']
def norm(s):
    s=unicodedata.normalize('NFD',str(s).strip().lower())
    s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    return re.sub(r'[^a-z0-9]+',' ',s).strip()
# fusion séquentielle des groupes pour retrouver les totaux de préfecture
order=list(pt.items()); used=set(); out={}
i=0
while i<len(groups):
    acc=[];tot=0;j=i;found=None
    while j<len(groups):
        acc+=groups[j]; tot+=sum(p or 0 for _,p in groups[j]); j+=1
        m=[k for k,v in pt.items() if int(v)==int(tot) and k not in used]
        if m: found=m[0];break
    if found: used.add(found); out[found]=acc; i=j
    else: print('pas de correspondance à partir du groupe',i,[g[0] for g in groups[i:i+2]]); i+=1
print(len(out),'préfectures reconstituées',[k for k in pt if k not in out])
json.dump(out,open('work/pref_units.json','w'),ensure_ascii=False)
print(sum(len(v) for v in out.values()),'unités')
D='Donnees/'
r=shapefile.Reader(D+'Communes',encoding='utf-8')
com=[x.as_dict() for x in r.iterRecords()]
bypre=collections.defaultdict(list)
for c in com: bypre[norm(c['PRE'])].append(c)
print({k:len(v) for k,v in bypre.items()})
print(sorted(set(bypre)-set(out)),sorted(set(out)-set(bypre)))

import shapefile, json, unicodedata, math
from shapely.geometry import shape, mapping, box
from shapely.ops import unary_union
from shapely import force_2d, make_valid, STRtree, Point
from shapely.geometry import MultiPolygon, Polygon

D='Donnees/'
OUT='data/'
def read(name):
    r=shapefile.Reader(D+name, encoding='utf-8')
    fields=[f[0] for f in r.fields[1:]]
    out=[]
    for sr in r.iterShapeRecords():
        g=shape(sr.shape.__geo_interface__)
        g=force_2d(g)
        if not g.is_valid: g=make_valid(g)
        out.append((dict(zip(fields,sr.record)),g))
    return out
def polys(g):
    if g.geom_type=='Polygon': return [g]
    if g.geom_type in('MultiPolygon','GeometryCollection'):
        return [p for gg in g.geoms for p in polys(gg)]
    return []
def clean(g,tol):
    g=g.simplify(tol,preserve_topology=True)
    ps=[p for p in polys(g) if not p.is_empty]
    if not ps: return None
    return ps[0] if len(ps)==1 else MultiPolygon(ps)
def rnd(c,n=4):
    if isinstance(c,(int,float)): return round(c,n)
    return [rnd(x,n) for x in c]
def geo(g):
    m=mapping(g); return {'type':m['type'],'coordinates':rnd(m['coordinates'])}
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD',s.strip().lower()) if unicodedata.category(c)!='Mn').replace("'",'').replace('’','')
def slug(s): return norm(s).replace(' ','-')

# ---- couches
gn=read('Limite Guinée'.replace('é','#U00e9'))
prefs=read('Limite Préfectures'.replace('é','#U00e9'))
communes=read('Communes')
POP25=json.load(open('work/pop2025.json'))
PT25=json.load(open('work/preftot2025.json'))
ap_all=read('Limite REGAP')
land=read('Limite_zone_terrestre')
sea=read('Limite_zone_marine')
zon=read('Zonage REGAP')
zm=read('Zone_marine_GN')
vr=shapefile.Reader(D+'Villages',encoding='utf-8')
vill=[(rec.as_dict(),Point(sh.points[0])) for rec,sh in zip(vr.iterRecords(),vr.iterShapes())]
print('villages',len(vill))

# ---- régions et préfectures : noms propres
REG={'conakry':'Conakry','nzerekore':"N’Zérékoré",'boke':'Boké','kindia':'Kindia','faranah':'Faranah','mamou':'Mamou','kankan':'Kankan','labe':'Labé'}
def reg(n): return REG.get(norm(n))
def pname(a):
    n=a['SUBPRE'].strip()
    if n=='': return 'Kaloum' if a['Région_Ad'].upper()=='CONAKRY' else 'Mangrove'
    return {'Boke':'Boké','Forecariah':'Forécariah',"N'Zérékoré":'N’Zérékoré'}.get(n,n)

def fixp(n):
    n=n.strip()
    return {'Boke':'Boké','Forecariah':'Forécariah',"N'Zérékoré":'N’Zérékoré'}.get(n,n)
# ---- noms d'affichage (noms du jeu de données, accents rétablis pour les plus évidents)
LABEL={'Ile de Loss':'Îles de Loos','Pic de Font-Mont Bero':'Pic de Fon – Mont Béro','Diecke':'Diécké','Kounoukan':'Kounounkan','Konkoure':'Konkouré'}
land_by={a['Nom']:(a,g) for a,g in land}
sea_by={a['Nom']:(a,g) for a,g in sea}
zon_by={}
for a,g in zon: zon_by.setdefault(a['AP'],[]).append((a,g))
ZORD={'ZIP':0,'Zone tampon':1,'Zone transition':2}

# index espace
vpts=[p for a,p in vill]
vtree=STRtree(vpts)
cgeoms=[g for a,g in communes]
ctree=STRtree(cgeoms)

aps=[]
tot_land=sum(a['Surface'] for a,g in land)
for a,g in ap_all:
    nm=a['Nom']
    has_land=nm in land_by; has_sea=nm in sea_by
    lg=land_by[nm][1] if has_land else None
    sg=sea_by[nm][1] if has_sea else None
    zs=sorted(zon_by[nm],key=lambda t:ZORD[t[0]['zone']])
    # villages dans l'aire (toutes zones)
    idx=vtree.query(g,predicate='intersects')
    vcount=len(idx)
    vpref={}
    for i in idx:
        vpref[vill[i][0]['Pre']]=vpref.get(vill[i][0]['Pre'],0)+1
    # communes / préfectures / régions / population estimée
    area_ap=g.area
    com=set();pop=0.0;pre=set();rg=set()
    for i in ctree.query(g,predicate='intersects'):
        ca,cg=communes[i]
        ov=cg.intersection(g).area
        if ov<=0: continue
        if ov>=0.10*cg.area or ov>=0.01*area_ap:
            com.add(i);pop+=POP25[i]*min(1,ov/cg.area)
            
            if reg(ca['Région_Ad']): rg.add(reg(ca['Région_Ad']))
    for pa,pg in prefs:
        ov=pg.intersection(g).area
        if (ov>=0.01*area_ap or ov>=0.10*pg.area) and pname(pa)!='Mangrove': pre.add(pname(pa))
    ZN={'ZIP':'zip','Zone tampon':'tampon','Zone transition':'transition'}
    zones=[{'k':ZN[za['zone']],'ha':za['surface'],'pct':za['Pourcentag']} for za,zg in zs]
    aps.append({
      'id':slug(nm),'code':nm,'name':LABEL.get(nm,nm),
      'ha':a['Surface'],'pct':a['Pourcentag'],
      'ha_land':land_by[nm][0]['Surface'] if has_land else 0,
      'ha_sea':sea_by[nm][0]['Surface'] if has_sea else 0,
      'kind':'mixte' if has_land and has_sea else ('marin' if has_sea else 'terrestre'),
      'zones':zones,
      'regions':sorted(rg),'prefs':sorted(pre),
      'communes':len(com),'villages':vcount,'vtop':[[fixp(k),v] for k,v in sorted(vpref.items(),key=lambda t:-t[1])[:6] if k.strip()],'pop':round(pop),
      'pop_note':'RGPH-4 2025 (résultats préliminaires), pondération par la surface',
    })
    aps[-1]['_geom']=g; aps[-1]['_zg']=[(ZN[za['zone']],zg) for za,zg in zs]
    aps[-1]['_land']=lg; aps[-1]['_sea']=sg

# ---- fichiers de sortie
def fc(feats): return {'type':'FeatureCollection','features':feats}
aps_fc=[]
zones_fc=[]
for p in aps:
    g=clean(p['_geom'],0.0012)
    props={k:v for k,v in p.items() if not k.startswith('_')}
    aps_fc.append({'type':'Feature','properties':props,'geometry':geo(g)})
    for k,zg in p['_zg']:
        pieces=[]
        if p['_land'] is not None and p['_sea'] is not None:
            pieces=[('terrestre',zg.intersection(p['_land'])),('marin',zg.intersection(p['_sea']))]
        else:
            pieces=[(p['kind'],zg)]
        for kind,pg in pieces:
            if pg.is_empty or pg.area<1e-7: continue
            z=clean(pg,0.0012)
            if z is not None: zones_fc.append({'type':'Feature','properties':{'ap':p['id'],'zone':k,'kind':kind},'geometry':geo(z)})
    if p['_sea'] is not None:
        s=clean(p['_sea'],0.0012)
        aps_fc[-1]['properties']['sea_geom']=True
json.dump(fc(aps_fc),open(OUT+'aires.geojson','w'),separators=(',',':'),ensure_ascii=False)
json.dump(fc(zones_fc),open(OUT+'zonage.geojson','w'),separators=(',',':'),ensure_ascii=False)
# marines / terrestres séparées pour le contour
parts=[]
for p in aps:
    for kind,g in (('terrestre',p['_land']),('marin',p['_sea'])):
        if g is not None:
            c=clean(g,0.0012)
            parts.append({'type':'Feature','properties':{'ap':p['id'],'kind':kind},'geometry':geo(c)})
json.dump(fc(parts),open(OUT+'parties.geojson','w'),separators=(',',':'),ensure_ascii=False)

pf=[]
for a,g in prefs:
    c=clean(g,0.002)
    pf.append({'type':'Feature','properties':{'name':pname(a),'region':reg(a['Région_Ad']),'pop':PT25.get('conakry' if pname(a)=='Kaloum' else norm(pname(a)).replace(' ',''),None),'lat':a['latitude'] or None,'lon':a['Longitude'] or None},'geometry':geo(c)})
json.dump(fc(pf),open(OUT+'prefectures.geojson','w'),separators=(',',':'),ensure_ascii=False)

gn_geom=clean(gn[0][1],0.002)
zm_geom=clean(zm[0][1],0.01)
json.dump(fc([{'type':'Feature','properties':{'name':'Guinée'},'geometry':geo(gn_geom)},
              {'type':'Feature','properties':{'name':'Zone marine','ha':zm[0][0]['Superficie']},'geometry':geo(zm_geom)}]),
          open(OUT+'limites.geojson','w'),separators=(',',':'),ensure_ascii=False)

# voisins
nr=json.load(open('work/neigh_raw.json'))
FR={'Sierra Leone':'SIERRA LEONE','Senegal':'SÉNÉGAL','Mali':'MALI','Liberia':'LIBERIA','Guinea-Bissau':'GUINÉE-BISSAU',"Côte d'Ivoire":"CÔTE D’IVOIRE",'Gambia':'GAMBIE'}
view=box(-19.5,5.5,-6.0,14.2)
nf=[]
for f in nr['features']:
    n=f['properties']['name']
    if n=='Guinea': continue
    g=shape(f['geometry']).intersection(view)
    g=clean(g,0.004)
    if g is not None: nf.append({'type':'Feature','properties':{'name':FR[n]},'geometry':geo(g)})
json.dump(fc(nf),open(OUT+'voisins.geojson','w'),separators=(',',':'),ensure_ascii=False)

# ---- résumé national
summary={
 'gn_ha':round(sum(1 for _ in [0])*0), # remplacé plus bas
}
# superficie Guinée : déduite du ratio donné par la plateforme d'origine et vérifiée
terr=sum(a['Surface'] for a,g in land)
marine=sum(a['Surface'] for a,g in sea)
zm_ha=zm[0][0]['Superficie']
zsum={'zip':0,'tampon':0,'transition':0}
for p in aps:
    for z in p['zones']: zsum[z['k']]+=z['ha']
from pyproj import Geod
gn_ha=abs(Geod(ellps='WGS84').geometry_area_perimeter(gn[0][1])[0])/1e4
summary={
 'gn_ha':round(gn_ha),'terrestre_ha':terr,'marine_ha':marine,'zm_ha':zm_ha,
 'regions':len(REG),'prefectures':len(prefs),'communes':len(communes),'villages':len(vill),
 'zonage_ha':zsum,
 'regions_list':sorted(REG.values()),
}
json.dump(summary,open(OUT+'resume.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(summary,ensure_ascii=False))
tz=sum(zsum.values())
print({k:round(v/tz*100,2) for k,v in zsum.items()})
for p in aps: print(p['name'],p['kind'],p['ha'],p['regions'],p['prefs'],p['communes'],p['villages'],p['pop'])

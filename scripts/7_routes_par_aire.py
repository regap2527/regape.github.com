import shapefile, json, collections
from shapely.geometry import shape
from shapely import force_2d, make_valid
from pyproj import Geod
S='work/'
geod=Geod(ellps='WGS84')
def km(g):
    if g.is_empty: return 0.0
    if g.geom_type=='LineString': return abs(geod.geometry_length(g))/1000
    if g.geom_type in('MultiLineString','GeometryCollection'): return sum(km(x) for x in g.geoms)
    return 0.0
# aires (géométrie d'origine)
r=shapefile.Reader('Donnees/Limite REGAP',encoding='utf-8')
aps={}
for sr in r.iterShapeRecords():
    g=force_2d(shape(sr.shape.__geo_interface__))
    if not g.is_valid: g=make_valid(g)
    aps[sr.record.as_dict()['Nom']]=g
# routes (géométrie d'origine)
rr=shapefile.Reader('Donnees/Route',encoding='utf-8')
roads=[]
for sr in rr.iterShapeRecords():
    a=sr.record.as_dict(); g=force_2d(shape(sr.shape.__geo_interface__))
    roads.append(((a['ROAD_NAME'] or '').strip(),(a['Type_route'] or '').strip(),g,a['LENGTH'] or 0))
print('longueur totale des routes (géodésique) :',round(sum(km(g) for _,_,g,_ in roads)),'km | champ LENGTH :',round(sum(l for *_,l in roads)),'km')
out={}
for code,ag in aps.items():
    agg=collections.defaultdict(float)
    for nom,typ,g,_ in roads:
        if not g.intersects(ag): continue
        k=km(g.intersection(ag))
        if k>0.01: agg[(nom,typ)]+=k
    out[code]=sorted([[n,t,round(v,1)] for (n,t),v in agg.items()],key=lambda x:(x[1]!='Routes principales',-x[2]))
    tot=collections.defaultdict(float)
    for n,t,v in out[code]: tot[t]+=v
    print(f'{code:28s}',{t:round(v,1) for t,v in tot.items()},len(out[code]),'routes')
json.dump(out,open(S+'roads_in_ap.json','w',encoding='utf-8'),ensure_ascii=False)
# écrire le résultat dans data/aires.geojson
fc=json.load(open('data/aires.geojson',encoding='utf-8'))
for f in fc['features']:
    f['properties']['routes']=out[f['properties']['code']]
json.dump(fc,open('data/aires.geojson','w',encoding='utf-8'),separators=(',',':'),ensure_ascii=False)
print('data/aires.geojson mis à jour')

import shapefile, json, math, collections
from shapely.geometry import LineString, MultiLineString, shape, mapping
D='/tmp/claude-0/-home-claude/a6db694f-e49b-55b4-828b-316616f78215/scratchpad/routes/x/Route'
OUT=['/home/claude/plateforme/data/routes.geojson','/home/claude/aires-protegees-guinee/data/routes.geojson']
COS=math.cos(math.radians(10))
r=shapefile.Reader(D,encoding='utf-8')
rnd=lambda c:[round(c[0],4),round(c[1],4)]
feats=[];segs=[]
for sr in r.iterShapeRecords():
    a=sr.record.as_dict(); g=shape(sr.shape.__geo_interface__)
    g=g.simplify(0.0006,preserve_topology=False)
    if g.is_empty: continue
    lines=list(g.geoms) if g.geom_type=='MultiLineString' else [g]
    lines=[l for l in lines if l.length>0]
    if not lines: continue
    geom=mapping(lines[0] if len(lines)==1 else MultiLineString(lines))
    geom={'type':geom['type'],'coordinates':[ [rnd(p) for p in ln] for ln in geom['coordinates']] if geom['type']=='MultiLineString' else [rnd(p) for p in geom['coordinates']]}
    name=(a['ROAD_NAME'] or '').strip(); typ=(a['Type_route'] or '').strip()
    props={'nom':name,'type':typ,'lien':(a['LINK_NAME'] or '').strip(),'surface':(a['SURF_TYPE1'] or '').strip(),'etat':(a['ROAD_COND1'] or '').strip(),'km':round(a['LENGTH'] or 0,1)}
    feats.append({'type':'Feature','properties':props,'geometry':geom})
    longest=max(lines,key=lambda l:l.length)
    segs.append((name,typ,longest))
# étiquettes : une pour le plus long tronçon de chaque route, puis d'autres espacées d'au moins 0,9°
def spot(l):
    L=l.length
    p=l.interpolate(.5,normalized=True); a=l.interpolate(.5-.12,normalized=True); b=l.interpolate(.5+.12,normalized=True)
    dx=(b.x-a.x)*COS; dy=-(b.y-a.y)
    ang=math.degrees(math.atan2(dy,dx))
    if ang>90: ang-=180
    if ang<-90: ang+=180
    return p.x,p.y,ang
by=collections.defaultdict(list)
for n,t,l in segs: by[n].append((t,l))
labels=[]
for n,items in by.items():
    if not n: continue
    items.sort(key=lambda t:-t[1].length)
    placed=[]
    for i,(t,l) in enumerate(items):
        if i>0 and l.length<0.1: continue
        x,y,ang=spot(l)
        if all(math.hypot(x-px,y-py)>=0.9 for px,py in placed):
            placed.append((x,y))
            labels.append({'type':'Feature','properties':{'kind':'label','nom':n,'type':t,'angle':round(ang,1),'minor':len(placed)>1},'geometry':{'type':'Point','coordinates':[round(x,4),round(y,4)]}})
fc={'type':'FeatureCollection','features':feats+labels}
for o in OUT: json.dump(fc,open(o,'w',encoding='utf-8'),separators=(',',':'),ensure_ascii=False)
print(len(feats),'tronçons,',len(labels),'étiquettes dont',sum(1 for l in labels if not l['properties']['minor']),'principales')
print(collections.Counter(f['properties']['type'] for f in feats))
import os;print(os.path.getsize(OUT[0]),'octets')

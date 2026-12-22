"""Assemble le site déployable : données intégrées (data/donnees.js) + index.html complet.
Usage : python3 5_assembler_site.py   (lancé depuis la racine du dépôt, après 4_construire_donnees.py)
"""
import json, re
D='data/'
names=['aires','zonage','prefectures','limites','voisins']
obj={n:json.load(open(D+n+'.geojson',encoding='utf-8')) for n in names}
obj['resume']=json.load(open(D+'resume.json',encoding='utf-8'))
obj['villages']=json.load(open(D+'villages.json'))
obj['routes']=json.load(open(D+'routes.geojson',encoding='utf-8'))
open(D+'donnees.js','w',encoding='utf-8').write('window.DONNEES='+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+';\n')
print('data/donnees.js écrit')

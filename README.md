# Plateforme du réseau guinéen des aires protégées (OGPNRF)

Tableau de bord interactif : carte de la Guinée avec le zonage (ZIP, zone tampon, zone de transition), un panneau « Couches » (en haut à droite de la carte) pour afficher ou masquer les couches, dont les villages en petits points et les routes (masqués au lancement), listes déroulantes Région / Préfecture / AP-AMP, indicateurs nationaux et fiche détaillée par aire protégée (superficies, communes, villages, population, graphiques).

![Vue d'ensemble de la plateforme](docs/apercu-vue-ensemble.png)

![Fiche d'une aire protégée](docs/apercu-aire-protegee.png)

## Indicateurs nationaux

| Indicateur | Valeur |
|---|---|
| Zone terrestre protégée | 5 937 190 ha, soit 24,15 % du territoire |
| Zone marine protégée | 996 049 ha, soit 10,04 % de la zone marine |
| Régions couvertes | 8 |
| Préfectures couvertes | 40 |
| Communes couvertes | 343 |
| Villages couverts | 26 364 |
| Zonage | ZIP 22,46 % · zone tampon 20,68 % · zone de transition 56,87 % |

## Aires protégées

| Aire | Type | Superficie (ha) | Région(s) | Communes | Villages | Population estimée (RGPH-4 2025) |
|---|---|---:|---|---:|---:|---:|
| Haut Niger | Terrestre | 1 159 497 | Faranah, Kankan | 16 | 293 | 322 850 |
| Kankan | Terrestre | 762 077 | Kankan, N’Zérékoré | 5 | 115 | 98 276 |
| Tristao | Terre et mer | 704 643 | Boké | 3 | 189 | 42 107 |
| PNMB | Terrestre | 678 481 | Faranah, Labé, Mamou | 11 | 165 | 105 047 |
| Source Niger | Terrestre | 633 572 | Faranah, Kankan, N’Zérékoré | 12 | 459 | 230 366 |
| Badiar | Terrestre | 443 138 | Boké | 10 | 328 | 141 019 |
| Rio Pongo | Terre et mer | 363 097 | Boké, Kindia | 7 | 335 | 154 921 |
| Kapatchez | Terre et mer | 344 295 | Boké | 5 | 303 | 209 651 |
| Pic de Fon – Mont Béro | Terrestre | 335 717 | N’Zérékoré | 9 | 109 | 161 342 |
| PN PSS | Terrestre | 315 630 | Faranah, Kindia, Mamou | 7 | 151 | 96 541 |
| Ziama | Terrestre | 239 489 | N’Zérékoré | 5 | 85 | 87 735 |
| Konkouré | Terre et mer | 202 553 | Boké, Kindia | 4 | 138 | 217 597 |
| Diécké | Terrestre | 166 453 | N’Zérékoré | 5 | 59 | 106 624 |
| Gangan | Terrestre | 162 080 | Kindia | 8 | 273 | 167 073 |
| Mont Nimba | Terrestre | 141 756 | N’Zérékoré | 5 | 68 | 102 084 |
| Melakore | Terre et mer | 125 007 | Kindia | 5 | 59 | 44 289 |
| Kounounkan | Terrestre | 116 046 | Kindia | 7 | 145 | 93 862 |
| Îles de Loos | Marine | 42 556 | Conakry | 1 | 0 | 36 964 |

Les fichiers `data/*.geojson` s'affichent directement comme cartes dans l'interface de GitHub (ouvrir le fichier dans le dépôt).

## Ouvrir la plateforme

- **Sur GitHub Pages** (recommandé) : voir « Déployer » ci-dessous. L'adresse est `https://<compte>.github.io/<depot>/`.
- **En local, sans serveur** : télécharger le dépôt et ouvrir `index.html` dans un navigateur. Les données sont intégrées dans `data/donnees.js`, donc la carte et les statistiques s'affichent même sans connexion à un serveur. Seules les polices Google nécessitent Internet ; sans elles, des polices système les remplacent.

La page `index.html` ne s'exécute pas dans la visionneuse de fichiers de github.com (GitHub n'y exécute pas le JavaScript). C'est la raison d'être des aperçus ci-dessus et de GitHub Pages.

## Déployer sur GitHub Pages

1. Créer un dépôt GitHub et y envoyer tout le contenu de ce dossier (`index.html`, `logo.png`, `data/`, `vendor/`, `docs/`, `.github/`, `.nojekyll`).
2. Dans le dépôt : **Settings → Pages → Build and deployment → Source : GitHub Actions**.
3. Chaque envoi sur la branche `main` publie le site.

Variante sans Actions : **Settings → Pages → Deploy from a branch → `main` / (root)**.

## Ajouter, enregistrer et supprimer ses propres couches

Dans le panneau « Couches » de la carte, trois boutons :

- **Ajouter** : choisir un fichier `.geojson`, un `.zip` contenant un shapefile, ou les fichiers `.shp` + `.dbf` (+ `.prj`, `.cpg`) sélectionnés ensemble, ou une image `.tif` / `.tiff` (GeoTIFF, voir ci-dessous). La couche apparaît dans la liste (case à cocher pour l'afficher ou la masquer) et la carte se centre dessus. Points, lignes et polygones sont acceptés. Les coordonnées doivent être en degrés (WGS84) ; pour un shapefile dans une autre projection, joindre le `.prj` pour qu'il soit reprojeté.
- **Enregistrer** : demande un mot de passe (champ qui s'affiche sous les boutons), puis conserve les couches ajoutées dans le navigateur (IndexedDB). Elles sont rechargées à la prochaine ouverture de la page, sur le même navigateur et le même appareil.
- **Supprimer** : affiche une croix ✕ à côté des couches ajoutées ; un clic supprime la couche, y compris de l'enregistrement. Les couches de base ne se suppriment pas, elles se masquent en les décochant.

Le mot de passe est vérifié dans le navigateur ; seule son empreinte SHA-256 figure dans `index.html` (constante `SAVE_HASH`). Cela limite l'usage du bouton mais n'est pas un contrôle d'accès sécurisé : le code de la page est public. Pour le changer, remplacer `SAVE_HASH` par le SHA-256 du nouveau mot de passe.

L'enregistrement est propre à chaque navigateur : il n'est pas partagé avec les autres visiteurs. Pour qu'une couche soit visible par tous, l'ajouter au dépôt (voir ci-dessous). La lecture des shapefiles utilise la bibliothèque `vendor/shp.min.js` (shpjs, licence MIT).

### Images GeoTIFF

- L'image doit être **géoréférencée**. Systèmes acceptés : WGS84 (EPSG:4326, ou tout système géographique en degrés), UTM WGS84 (EPSG:326xx nord, 327xx sud) et Web Mercator (EPSG:3857). Pour une autre projection, réexporter l'image en WGS84 ou en UTM.
- Images en couleurs (RGB, RGBA, palette) ou à une seule bande (affichée en niveaux de gris, étirée entre les percentiles 2 % et 98 %). Les pixels « sans donnée » (NoData) sont transparents.
- Pour rester fluide, l'image est réduite (au plus 2048 pixels de côté, 1600 après reprojection) avant d'être affichée ; seule cette version réduite est enregistrée dans le navigateur.
- Chaque image a un curseur **Opacité** dans la liste des couches. Elle est dessinée sous les limites de préfectures et les aires protégées ; décocher « Aires protégées » pour la voir en entier.
- Les bibliothèques `vendor/geotiff.js` (geotiff.js, licence MIT) et `vendor/proj4.js` (proj4js, licence MIT) ne sont chargées qu'à l'ajout d'un `.tif`.

## Ajouter une couche à la carte

Le panneau « Couches » est généré à partir d'une liste, `LAYERS`, dans `index.html` (repérer le commentaire « Couches »). Pour ajouter une couche :

1. Ajouter une entrée : `{id:'ma-couche', label:'Nom affiché', on:false, sw:'<i style="background:#c00"></i>', sel:'.ma-couche'}`. `on` indique si elle est cochée au lancement, `sw` est la pastille de la liste, `sel` est le sélecteur CSS des éléments SVG de la couche.
2. Dessiner ses éléments dans le SVG avec la classe indiquée dans `sel` (voir `drawVillages` pour un exemple avec des points, ou le bloc `svg.innerHTML` dans `init` pour des polygones).
3. Facultatif : `setLayerCount('ma-couche', '1 234')` affiche un compteur à droite du nom.

La case à cocher, le masquage et l'affichage sont gérés automatiquement. Les données de la couche vont dans `data/` (GeoJSON ou JSON) et, pour l'ouverture sans serveur, dans `data/donnees.js` via `scripts/5_assembler_site.py`.

## Contenu

| Fichier | Rôle |
|---|---|
| `index.html` | Page unique (HTML, CSS, JavaScript) |
| `logo.png` | Logo de l'OGPNRF |
| `data/donnees.js` | Toutes les données intégrées (utilisées par la page) |
| `data/aires.geojson` | 18 aires protégées avec leurs statistiques |
| `data/zonage.geojson` | Zonage par aire, séparé terre / mer |
| `data/prefectures.geojson` | Limites des préfectures |
| `data/limites.geojson` | Limite de la Guinée et de la zone marine |
| `data/voisins.geojson` | Pays voisins (fond de carte schématique) |
| `data/resume.json` | Totaux nationaux |
| `data/routes.geojson` | 178 tronçons routiers (catégorie `type`) et étiquettes des noms de route (`kind:"label"`) |
| `data/villages.json` | Coordonnées des 26 364 villages (points de la carte, arrondies à environ 100 m) |
| `vendor/shp.min.js` | Bibliothèque de lecture des shapefiles (bouton « Ajouter ») |
| `vendor/geotiff.js`, `vendor/proj4.js` | Lecture des images GeoTIFF et reprojection UTM (bouton « Ajouter ») |
| `docs/` | Aperçus affichés dans ce README |
| `scripts/` | Scripts Python de préparation des données |

## Routes

La couche « Routes » (désactivée au lancement) vient de `Route.shp`. Les tronçons sont classés par la colonne `Type_route` (routes principales en rouge, routes secondaires en orange) et la légende de la carte affiche ces deux catégories quand la couche est active. Les noms (colonne `ROAD_NAME`, par exemple RN1) sont écrits le long des routes : une étiquette par route à l'échelle du pays, des étiquettes supplémentaires en zoomant.

Quand une aire est sélectionnée, sa fiche indique la longueur de routes qui la traversent (km, par catégorie et par route). Les routes sont découpées à la limite réelle de l'aire et mesurées sur l'ellipsoïde WGS84 (`scripts/7_routes_par_aire.py`, résultat dans la propriété `routes` de `data/aires.geojson`). Les aires marines n'ont aucune route.

## Population

La population par aire est estimée à partir du **RGPH-4 2025 (résultats préliminaires, INS)** :
- chaque commune de la couche cartographique reçoit la population de sa sous-préfecture (rapprochement par nom, avec tolérance sur l'orthographe) ;
- la population d'une aire est la somme des communes qu'elle recouvre, pondérée par la part de chaque commune située dans l'aire (pondération par la surface) ;
- les sous-préfectures créées depuis le découpage de la couche des communes n'ont pas de polygone : leur population est répartie par la surface entre les communes de leur préfecture, ce qui conserve le total de chaque préfecture ;
- le total réparti (17 521 167) correspond au total national du RGPH-4.

C'est une estimation. Elle devient plus précise si la couche des communes est mise à jour avec les nouveaux découpages.

## Mettre à jour les données

Les scripts de `scripts/` lisent les shapefiles d'origine (dossier `Donnees/` : limites REGAP, zonage, communes, préfectures, villages), le fichier Excel `Population_communes.xlsx` et un dossier de travail `work/`, puis réécrivent `data/`. Les chemins sont relatifs au dossier d'où on lance les scripts. Ordre : `1_extraire_population.py` → `2_fusionner_prefectures.py` → `3_rapprocher_communes.py` → `4_construire_donnees.py` → `6_construire_routes.py` → `7_routes_par_aire.py` → `5_assembler_site.py` (regénère `data/donnees.js`). Pour que les aperçus du README suivent, refaire deux captures d'écran dans `docs/`. Nécessite Python 3 avec `pyshp`, `shapely`, `pandas`, `pyproj`, `openpyxl`. Le fond des pays voisins (`voisins.geojson`) vient du paquet npm `world-atlas`.

## Limites connues

- Le fond de carte est schématique (contours simplifiés). Pour un fond satellite ou routier, remplacer le dessin SVG par Leaflet ou MapLibre GL avec des tuiles en ligne.
- Les noms d'aires sont ceux de la donnée source (PNMB, PN PSS…).

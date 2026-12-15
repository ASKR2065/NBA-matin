# NBA Matin

L'app du matin pour la NBA sur iPhone. Elle montre les matchs de la nuit, notés sans spoiler, avec un lien direct vers le replay League Pass. On y trouve aussi l'actu (transferts, blessures, Shams, presse US, TrashTalk), les vidéos des grosses perfs et les analyses de spécialistes américains.

- `build.py` : récupère les données (ESPN, Bluesky, flux RSS, YouTube, Wikihoops pour les liens replay) et écrit `data.json`.
- `index.html` : l'app. Elle lit `data.json` et s'installe sur l'écran d'accueil depuis Safari.
- `bundle.py` : produit `preview.html`, un aperçu autonome avec les données et les logos intégrés.
- `.github/workflows/daily.yml` : relance `build.py` chaque matin.
- `CONCEPT.md` : la note de conception, les décisions à valider et les pistes.

Lancer en local : `python3 build.py && python3 -m http.server`, puis ouvrir http://localhost:8000

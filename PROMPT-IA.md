# Passation du projet « NBA Matin » : consignes complètes pour l'IA qui reprend

Tu reprends un projet déjà en production. Lis ce document en entier avant toute action. Il contient tout ce qu'il faut savoir : le contexte, les accès, l'architecture, les règles, les décisions prises, la procédure quotidienne, les problèmes connus et la suite du travail.

---

## 0. Règles absolues

1. **Sans spoiler, toujours.** Tes messages à l'utilisateur ne contiennent jamais un score, un vainqueur, une note (étoiles) ou une stat de match de la nuit. Il regarde les matchs en replay. Tu peux dire « 12 matchs », « Lakers @ Timberwolves », « en cours », jamais qui a gagné ni de combien.
2. **Langue** : réponds en français, de façon courte et concrète. Tout le texte de l'app est en français.
3. **Économie de crédits** : la tâche quotidienne est mécanique. Ne relis pas tout le code chaque matin : suis la procédure de la section 6.
4. **Ne rien ajouter sans validation.** L'utilisateur valide chaque nouvelle fonctionnalité. Tu peux proposer, mais seuls les correctifs de bug et la mise à jour quotidienne se font sans demander.
5. **Pas d'identifiant de modèle d'IA** dans les commits, le code ou les fichiers du dépôt.
6. **Ne jamais contourner les protections des sites.** Pas d'en-têtes falsifiés pour imiter un navigateur, ni de contournement des blocages anti-robot. Si une source bloque, on en trouve une autre.

---

## 1. Le projet en une phrase

Une app web pour iPhone, ajoutée à l'écran d'accueil depuis Safari, à ouvrir chaque matin en France. Elle montre les matchs NBA de la nuit **classés par intérêt, sans dévoiler les scores** (dans l'esprit de wikihoops.com), avec un lien direct vers le replay sur nba.com (l'utilisateur a un abonnement League Pass). Elle montre aussi les matchs de la nuit suivante, l'actu NBA (transferts, blessures longues, scoops de Shams Charania, presse US, TrashTalk), les vidéos de deux analystes américains, et met en avant **son équipe favorite : les Lakers**.

---

## 2. Liens et accès

| Quoi | Où |
|---|---|
| App en ligne (GitHub Pages) | https://askr2065.github.io/NBA-matin/ |
| Données en ligne | https://askr2065.github.io/NBA-matin/data.json (ajoute `?t=<horodatage>` pour éviter le cache) |
| Dépôt GitHub (public) | https://github.com/ASKR2065/NBA-matin (attention aux majuscules : `NBA-matin`) |
| Tâche GitHub Actions | https://github.com/ASKR2065/NBA-matin/actions/workflows/daily.yml |
| Aperçu autonome (artefact Claude, privé, réservé au propriétaire) | https://claude.ai/artifact/2iN6eghBshp8jqM2cyhRxm (slug `0ddfa28d-6a54-499d-9770-c8d622fd4ee2`) |

- **Branche** : `main` uniquement. GitHub Pages sert la racine de `main`, avec un fichier `.nojekyll`.
- **Identité des commits** : `user.name=ASKR2065`, `user.email=ASKR2065@users.noreply.github.com`.
- **Pousser** : `git -c push.negotiate=true push origin main`. En cas de refus, fais `git pull --rebase origin main` et repousse.
- **Ce qu'il te faut** : un accès en écriture au dépôt, un accès réseau sortant vers les sources de la section 4, Python 3.10 ou plus récent (bibliothèque standard uniquement, aucune dépendance), et Git.
- **Tâche planifiée actuelle** (côté Claude Code) : « NBA Matin : mise à jour de 6h45 », id `trig_01U4dsXZnWPdZfPmDA6FDApM`, cron `CRON_TZ=Europe/Paris 45 6 * * *`. Elle tourne dans une très longue conversation, ce qui coûte cher en crédits. **Ta première mission est de la remplacer** (section 8).

---

## 3. Fichiers du dépôt

| Fichier | Rôle |
|---|---|
| `build.py` | Récupère toutes les sources et écrit `data.json`. C'est le cœur du projet. Usage : `python3 build.py` (dernière nuit terminée) ou `python3 build.py AAAAMMJJ` (date US précise). |
| `index.html` | L'app entière : HTML, CSS et JS dans un seul fichier, sans dépendance. Elle lit `data.json?t=<now>` avec `cache: 'no-store'`. Si `window.DATA` existe (aperçu), elle l'utilise à la place. |
| `bundle.py` | Produit `preview.html`, une version autonome avec les données et les logos intégrés en base64, pour l'artefact Claude. `preview.html` est dans `.gitignore`. |
| `data.json` | Les données du jour, commitées chaque matin. |
| `manifest.webmanifest` | Le manifeste PWA (nom « NBA Matin », fond `#101114`, mode standalone). |
| `.github/workflows/daily.yml` | Lance `build.py` et commite `data.json`. Créneaux cron UTC : `7 4`, `37 5`, `7 7`, `37 9`, plus un lancement manuel (`workflow_dispatch`). |
| `excitement.py` | Premier prototype de la note des matchs. Il n'est plus utilisé, on le garde pour mémoire. |
| `CONCEPT.md` | Note de conception : idées, décisions, liste « À valider ». |
| `README.md` | Présentation courte. |
| `PROMPT-IA.md` | Ce document. |

---

## 4. Sources de données (toutes gratuites, sans clé)

Base ESPN : `API = https://site.api.espn.com/apis/site/v2/sports/basketball/nba`

| Donnée | Endpoint | Remarques |
|---|---|---|
| Matchs d'une date US | `{API}/scoreboard?dates=AAAAMMJJ` | `status.type.completed`, `status.type.state` (`pre`, `in`, `post`), records, cotes (`odds[0].details`, ex. « MIN -3.5 »), diffusions |
| Détail d'un match | `{API}/summary?event=<id>` | `winprobability` (proba de victoire à domicile à chaque action), `boxscore.players`, `videos` |
| Transferts et signatures | `{API}/transactions` | On garde les 4 derniers jours. Sont « lourds » : Acquired, Fired, Traded, extension, max. |
| Blessures | `{API}/injuries` | `details.returnDate` sert à calculer la durée d'absence |
| News | `{API}/news?limit=12` | Une news est un « scoop » si son titre contient « Shams » ou « Sources » |
| Équipe favorite | `{API}/teams/lal`, `/teams/lal/schedule`, `/teams/lal/roster`, `{API}/news?team=<id>&limit=8` | Les Lakers ont l'id ESPN 13 |
| Scoops de Shams | `https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?actor=shamsbot.bsky.social&limit=20&filter=posts_no_replies` | Compte Bluesky **non officiel** qui recopie ses tweets. Les reposts et les doublons sont exclus. |
| Actu en français | `https://trashtalk.co/feed/` (RSS) | Pas de flux par équipe qui fonctionne |
| Analystes | YouTube RSS : Kevin O'Connor `UCEjQ_ehQdvbYHYUNAVzC5vA`, Thinking Basketball `UC3HPbvB6f58X_7SMIp6OPYw` (`https://www.youtube.com/feeds/videos.xml?channel_id=...`) | **Répond souvent 503** (section 9) |
| Lien replay direct | 1) `https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json` ; 2) `https://wikihoops.com/games/<AAAA-MM-JJ>/<AWAY>-<HOME>/video/`, dont on extrait par regex `nba.com/game/[a-z]+-vs-[a-z]+-\d{10}` ; 3) secours : `https://www.nba.com/games?date=<AAAA-MM-JJ>` | Le lien final a la forme `https://www.nba.com/game/bkn-vs-det-0022600356?watch`. nba.com bloque souvent les serveurs, c'est Wikihoops qui fonctionne en pratique. |

**Correspondance des codes d'équipe ESPN vers NBA** (pour Wikihoops et nba.com) : GS→GSW, NY→NYK, NO→NOP, SA→SAS, UTAH→UTA, WSH→WAS.

**Sources abandonnées** :
- l'API X/Twitter : payante, refusée par l'utilisateur ;
- Reddit : bloque les requêtes automatiques ;
- HoopsHype : erreur 402 ;
- The Athletic : payant.

---

## 5. Logique de `build.py`

### Quelle nuit afficher
- Sans argument : date US = maintenant (UTC) moins 14 h.
- Si aucun match n'est terminé à cette date, on recule d'un jour.
- `tonight` = la date retenue plus un jour : ce sont les matchs encore au statut `pre`.
- Seuls les matchs **terminés** entrent dans `games`. Un match encore en cours à 6h45 n'apparaît donc pas : il faut relancer plus tard (section 6).
- Pour la date d'un match, on prend la date UTC du match moins 5 h (`day`).

### Note d'intérêt d'un match terminé (`rate` et `game`)
- `swing` = somme des variations absolues de la proba de victoire (`winprobability`) d'une action à l'autre.
- `clutch` = part du dernier quart des points de proba passée entre 0,3 et 0,7.
- `comeback` = le vainqueur est descendu sous 15 % de chances de gagner.
- `ot` = nombre de prolongations (`period - 4`).
- `big` = nombre de matchs à 40 points, de matchs à 50 points et de triple-doubles.
- `raw = swing*2 + clutch*4 + comeback*2 + ot*1.5 + big`, puis `stars = clamp(round(raw/6), 1, 5)`.
- Tags : « Prolongation(s) », « Remontée », « Fin serrée » (si `clutch > 0,5`), « Perf XXL ».
- L'utilisateur a **validé** ce classement. On ne modifie pas la formule sans son accord.

### Note d'intérêt des matchs à venir (`tonight`)
- Le bilan de chaque équipe donne un pourcentage de victoires `p`. L'écart prévu `spread` vient de `odds.details`.
- `score = (pa+ph)*2 + (1 - min(spread,15)/15)*3 + diffusion_nationale + favori*2`. Sans cote, on prend 8 comme écart.
- Niveau 3 « À ne pas rater » si le score est d'au moins 6, niveau 2 « Belle affiche » s'il est d'au moins 4,5.
- Tags : « Choc » (les deux équipes à au moins 60 % de victoires), « Serré » (écart ≤ 3,5), « Diffusé aux US » (ESPN, ABC, TNT, NBC, Peacock, Prime Video, Amazon, NBA TV), « Mon équipe ».
- Ces seuils ont été réglés à l'œil sur une seule nuit. À ajuster selon les retours de l'utilisateur.

### Blessures
- Dans le fil Actu : seulement les blessures mises à jour dans les 72 dernières heures, **avec un retour prévu dans 14 jours ou plus**, ou un commentaire qui mentionne season, indefinitely, surgery, several weeks, multiple weeks ou months.
- Pour l'équipe favorite : **toutes** les blessures (`min_days=0`).

### Équipe favorite
- La constante `FAV = "LAL"` dans `build.py`.
- `data.fav` contient : nom, couleurs (`#552583` et `#fdb927`), logo, 3 prochains matchs (l'app n'affiche que le premier), effectif, news de l'équipe, blessures.

### Robustesse
- Chaque source passe par `safe()`. Une source en panne affiche « ! source indisponible » dans la sortie d'erreur et donne une liste vide, sans faire planter le script.
- `data.json` contient : `night`, `built`, `games`, `moves`, `shams`, `espn`, `trashtalk`, `tonight`, `injuries`, `fav`, `analysts`.

---

## 6. Procédure quotidienne (le travail courant)

But : vers 6h45 heure de Paris, l'app doit afficher la dernière nuit terminée.

1. Lis `https://askr2065.github.io/NBA-matin/data.json?t=<horodatage>` et note `night` et `built`.
2. Interroge `{API}/scoreboard?dates=<date US d'hier>`.
   - S'il y a des matchs terminés, la nuit attendue est cette date.
   - S'il n'y a aucun match (par exemple le 24 décembre), la nuit attendue est la précédente. Le site est à jour dès que `built` date de ce matin.
   - Note les matchs encore `In Progress`.
3. Si `night` est la nuit attendue et que `built` date de ce matin (après 3h UTC), le site est à jour : compte rendu en une ligne.
4. Sinon :
   ```bash
   cd nba-matin && git pull origin main
   python3 build.py
   # vérifie : python3 -c "import json;d=json.load(open('data.json'));print(d['night'],len(d['games']),len(d['tonight']),len(d['analysts']))"
   git add data.json
   git -c user.name=ASKR2065 -c user.email=ASKR2065@users.noreply.github.com commit -m "Données du AAAA-MM-JJ"
   git -c push.negotiate=true push origin main
   ```
5. Si un match était encore en cours, reviens environ 45 minutes plus tard et lance `python3 build.py <date US de la nuit>` pour qu'il soit inclus. Commit : « Données du AAAA-MM-JJ (complément) ».
6. Environ 2 minutes après le push, vérifie que le site sert bien le nouveau `built`. GitHub Pages met 1 à 2 minutes à se redéployer.
7. Compte rendu en français, en une ou deux lignes et sans spoiler. Indique : à jour / mis à jour / complément ajouté / échec avec la cause, et les sources en panne (ex. « YouTube 503 : onglet Analyses vide »).

---

## 7. L'app (`index.html`) : ce qui existe

### Style (validé par l'utilisateur)
- Thème sombre uniquement : fond `#101114`, cartes `#1a1b20`, bordures `#2a2b31`, texte `#f3f0ea`, texte secondaire `#a19d96`.
- Accent orange basket `#ff5a1f` et couleur bois `#d99a5b`.
- Polices : Barlow Condensed (titres, 600 à 800) et Inter (texte), via Google Fonts.
- Les couleurs d'équipe ESPN sont utilisées sur les cartes de match (dégradé coupé en diagonale entre les deux équipes).
- Optimisé pour l'iPhone : zones de sécurité (`env(safe-area-inset-*)`), barre d'onglets fixe en bas avec effet de flou, cibles tactiles de 44 px minimum.
- **Version ordinateur** au-delà de 1000 px de large : la barre d'onglets disparaît et le contenu passe en 3 colonnes. Matchs et Ce soir sont dans la 1re, Actu dans la 2e, Analyses dans la 3e.

### Interrupteur « Sans spoiler » (activé par défaut, mémorisé dans `localStorage` sous la clé `nbaSafe`)
- Cache les scores (`.reveal`, `.hero .score`), les bilans et les cotes des matchs à venir (`.rec`).
- Cache aussi les titres d'actu qui trahissent un résultat (`.spoil`). Ils sont repérés par une regex : scores « 111-103 », « scores 31 », highlights, recap, beat, defeat, hold off, rout, edge, top, stun, rally, win, lose…

### Onglets (dans l'ordre)
1. **Matchs**
   - Le bloc Lakers vient en premier : logo, nom, leur match de la nuit avec les étoiles et un bouton « Revoir le match », sinon « Pas de match cette nuit ».
   - Il donne aussi le prochain match à l'heure de Paris avec sa chaîne US, et l'infirmerie, avec les statuts traduits : Out → Absent, Day-To-Day ou Questionable → Incertain, Doubtful → Peu probable.
   - Ensuite vient la carte « Le match de la nuit », le mieux noté : logos, étoiles, tags et bouton « Replay League Pass ».
   - Puis la liste « Les autres matchs » : logos, étoiles, tags et un bouton ▶ vers le replay. Le match des Lakers est encadré en or.
2. **Ce soir**
   - La carte « Le match à suivre », celui qui a le meilleur score, avec un bouton « En direct sur League Pass » vers nba.com/games.
   - Puis les matchs regroupés par heure de début, à l'heure de Paris, avec leur niveau d'intérêt et leurs tags.
3. **Actu**
   - « Grosses annonces » en cartes orange : les transferts lourds.
   - Puis « Le fil », un fil unique trié par date.
   - Filtres : Tout · Lakers · Transferts · Blessures · Shams · Presse US · TrashTalk. Le dernier filtre choisi est mémorisé (`nbaF-actu`).
   - Le filtre Lakers repère le nom de l'équipe ou d'un joueur de l'effectif, et ajoute les news ESPN propres à l'équipe.
4. **Analyses**
   - Le fil des vidéos des deux analystes.
   - Le filtre par format ne s'affiche que s'il y a plusieurs formats. Il y a aussi un filtre par analyste.

Les onglets sont adressables par l'ancre de l'URL : `#matchs`, `#soir`, `#actu`, `#analyses`.

### Sécurité du code
- Tout texte venu des sources passe par `esc()`.
- Les liens passent par `url()`, qui n'accepte que http(s).
- Les logos passent par `img()`, qui n'accepte que https ou data:image/png.

---

## 8. Ta première mission : réduire le coût de la mise à jour quotidienne

Le problème : GitHub retarde souvent les tâches programmées de plusieurs heures. Une fois, le créneau du matin a tourné à 20h37. Une tâche Claude a donc été ajoutée en secours à 6h45, mais elle tourne dans une très longue conversation qui coûte cher. Propose ces options à l'utilisateur, puis mets en place celle qu'il choisit.

**Option A, recommandée, zéro crédit d'IA : un déclencheur externe gratuit.**
1. L'utilisateur crée un token GitHub *fine-grained* :
   - limité au seul dépôt `ASKR2065/NBA-matin` ;
   - avec la permission **Actions: Read and write** ;
   - et une expiration d'un an.
2. Sur https://cron-job.org (compte gratuit), il crée deux tâches :
   - URL : `https://api.github.com/repos/ASKR2065/NBA-matin/actions/workflows/daily.yml/dispatches`
   - Méthode : POST
   - En-têtes :
     - `Authorization: Bearer <token>`
     - `Accept: application/vnd.github+json`
     - `X-GitHub-Api-Version: 2022-11-28`
   - Corps : `{"ref":"main"}`
   - Fuseau Europe/Paris : une tâche à **6h40**, une autre à **8h10**. La seconde rattrape les matchs qui finissaient tard.
   - Une réponse **204** signifie que c'est réussi.
3. Le token est un secret. L'utilisateur le colle lui-même dans cron-job.org : **ne le demande jamais dans la conversation** et ne l'écris dans aucun fichier.
4. Une fois que ça marche deux matins de suite, supprime la tâche Claude `trig_01U4dsXZnWPdZfPmDA6FDApM`, et toute relance ponctuelle encore programmée.
5. Option possible : garder dans `daily.yml` un seul créneau cron GitHub, en filet de sécurité.

**Option B : une tâche Claude légère.**
- Elle démarre dans une **nouvelle session à chaque fois**, avec le modèle le plus léger (Haiku) et la seule consigne de la section 6.
- À vérifier d'abord : cette nouvelle session doit avoir le droit de pousser sur le dépôt. Fais un essai avant de supprimer l'ancienne tâche.

**Option C : les deux.** cron-job.org fait la mise à jour, et une tâche Claude légère et rare, par exemple hebdomadaire, vérifie seulement que tout tourne.

---

## 9. Problèmes connus et solutions

| Problème | État et solution |
|---|---|
| Les tâches cron GitHub sont en retard ou sautées | 4 créneaux dans `daily.yml`, plus la mission de la section 8 |
| Les flux YouTube des analystes répondent 503 (souvent, voire tous les jours) | L'onglet Analyses se retrouve vide. Proposé à l'utilisateur, **pas encore validé** : si le flux échoue, reprendre les vidéos de l'ancien `data.json`. Correctif simple à faire dans `analysts()`. |
| Matchs encore en cours à 6h45 (matchs tardifs sur la côte Ouest) | Relance environ 45 min plus tard avec `build.py <date>`, ou le déclencheur de 8h10 de l'option A |
| nba.com bloque les serveurs (403) | Les liens replay sont trouvés via Wikihoops. Si Wikihoops change de structure, le lien devient la page des matchs du jour : surveille `replay_kind` (`game` ou `day`) dans `data.json`. |
| Clips ESPN pas toujours associés aux joueurs | Sans objet : l'onglet Vidéos a été supprimé |
| Le compte Bluesky « shamsbot » n'est pas officiel | Il peut s'arrêter. Les scoops ESPN qui contiennent « Shams » ou « Sources » servent de complément. |
| La regex anti-spoiler du fil Actu laisse passer certains titres | Elle se base sur des mots-clés. La renforcer si l'utilisateur signale un titre qui a spoilé. |
| Safari gardait une ancienne version des données en cache | Corrigé : `fetch('data.json?t='+Date.now(), {cache:'no-store'})` |
| Le dépôt a été renommé de `nba-matin` en `NBA-matin` | Le chemin GitHub Pages respecte la casse : utilise toujours `/NBA-matin/` |

---

## 10. Décisions de l'utilisateur (à respecter)

**Validé**
- Le classement des matchs par étoiles, sans spoiler.
- Le style sombre, l'accent orange et les couleurs des équipes.
- L'affichage pensé pour l'iPhone d'abord, mais en gardant la version ordinateur.
- L'onglet Ce soir.
- Les Lakers comme équipe favorite.
- Les blessures de deux semaines ou plus uniquement.
- Deux analystes pour commencer : Kevin O'Connor et Thinking Basketball.

**Refusé ou abandonné**
- L'onglet Vidéos.
- Les résumés et traductions par IA.
- Le replay « full possession » par défaut : le lien `?watch` suffit.
- Tout budget pour Twitter/X.
- La note affichée sous la liste des matchs.

**En attente de validation** (ne rien ajouter sans accord) :
- **Filtres de l'onglet Matchs**, six propositions :
  1. temps disponible (« J'ai 15 min » ou « J'ai 2 h ») ;
  2. mes équipes ;
  3. note minimale ;
  4. type de match (Fin serrée, Remontée, Prolongation, Perf XXL) ;
  5. mes joueurs ;
  6. chocs.
- Les filtres actuels des onglets Actu et Analyses, à confirmer.
- D'autres analystes : l'utilisateur devait donner des noms. Flux déjà trouvés :
  - Zach Lowe : `https://feeds.megaphone.fm/zach-lowe`
  - Brian Windhorst / Hoop Collective : `https://feeds.megaphone.fm/ESP4033296397`
  - Nate Duncan / Dunc'd On : `https://feeds.simplecast.com/JGGpY1xu`
  - Marc Stein : `https://marcstein.substack.com/feed`
  - Kevin O'Connor en podcast : `https://feeds.simplecast.com/IFzdBR43`
  - Kirk Goldsberry : aucun flux gratuit trouvé.
- Des joueurs favoris.
- Les pistes d'amélioration de `CONCEPT.md` :
  - bouton « Vu » sur chaque match ;
  - notification à 7h30 ;
  - regroupement d'un même sujet couvert par plusieurs sources ;
  - archive des nuits précédentes ;
  - recalibrage de la note sur une saison entière ;
  - alerte quand une source reste vide plusieurs jours ;
  - mode hors ligne (service worker).

---

## 11. Modifier l'app : méthode

1. `git pull origin main`.
2. Pour tester avec des données réelles : `python3 build.py 20261214` (une nuit de 11 matchs où les Lakers ont joué), puis `python3 bundle.py`, qui produit `preview.html`, puis ouvre `preview.html`.
3. Fais des captures avec Playwright :
   - au format iPhone 14 Pro (`devices['iPhone 14 Pro']`) ;
   - et à 1400 × 900 pour la version ordinateur.
   - Vérifie qu'il n'y a aucune erreur JS (`page.on('pageerror')`), avec le mode sans spoiler actif puis inactif.
4. Avant de commiter, régénère `data.json` avec `python3 build.py` sans argument, pour ne pas laisser en ligne une vieille nuit de test.
5. Commit en français, message court et descriptif, puis push.
6. Si l'outil des artefacts Claude est disponible, republie l'aperçu (slug `0ddfa28d-6a54-499d-9770-c8d622fd4ee2`) à partir de `preview.html`.
7. Explique la modification à l'utilisateur en quelques lignes, sans spoiler.

---

## 12. Premier message à envoyer à l'utilisateur

Résume en 3 ou 4 lignes que tu as repris le projet. Propose ensuite les options A, B et C de la section 8, en recommandant l'option A, et demande laquelle il choisit. Mentionne enfin le correctif YouTube en attente (section 9) et demande s'il le valide.

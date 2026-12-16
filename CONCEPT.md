# NBA Matin — piste de travail

Une page web à ouvrir dans Safari chaque matin, ajoutée à l'écran d'accueil de l'iPhone pour qu'elle s'ouvre comme une app.
Elle montre les matchs de la nuit, classés sans spoiler, et l'actu NBA du jour.

## 1. Les matchs de la nuit, sans spoiler (comme wikihoops)
- Une carte par match : logos, étoiles, quelques tags (« fin serrée », « prolongation », « remontée », « perf XXL »). **Aucun score affiché.**
- Bouton « ▶ Replay » qui ouvre la page du match sur nba.com, où le League Pass donne le replay complet ou condensé.
- Un bouton « Révéler » par match pour ceux qui veulent voir le score.
- **Différence avec wikihoops** : wikihoops s'appuie sur les votes des internautes. Ici la note est calculée à partir des données ESPN :
  - suspense : les variations de la probabilité de victoire au fil du match ;
  - fin serrée : le temps passé entre 30 et 70 % de chances dans le dernier quart ;
  - remontée : le vainqueur est descendu sous 15 % de chances à un moment ;
  - prolongations ;
  - performances individuelles : 40 ou 50 points, triple-double.
- Plus tard : un bonus pour mes équipes et joueurs préférés, et les débuts de rookies.

Le prototype `excitement.py` fonctionne déjà. Sortie pour la nuit du 14 décembre :
```
★★★★★  Nets @ Pistons        remontée, fin serrée
★★★★   Warriors @ Grizzlies  perf XXL
...
★      Wizards @ Celtics
```

## 2. L'actu du matin, sans payer Twitter
Les tweets de Twitter ne sont pas récupérés directement : on prend les mêmes infos ailleurs, gratuitement. Tout ce qui suit a été testé le 15/12.

| Besoin | Source gratuite | Résultat du test |
|---|---|---|
| Scoops de Shams | Compte Bluesky `shamsbot.bsky.social`, qui recopie ses tweets en temps réel | ✅ actif. Compte non officiel, il peut s'arrêter |
| Scoops de Shams (complément) | Fil de news ESPN (Shams est chez ESPN) | ✅ |
| Transferts, signatures, coachs renvoyés | API ESPN `transactions` | ✅ (ex. : « Fired head coach Doug Christie ») |
| Blessures | API ESPN `injuries` | ✅ |
| Grosses perfs | Feuilles de match ESPN, détection automatique (40 pts, triple-double…) | ✅ |
| Actu en français | Flux RSS de TrashTalk | ✅ |
| Autres insiders | Bluesky : Chris Haynes, Michael Scotto… (peu actifs) ; Substack de Marc Stein (RSS) | ✅ |
| Ce qui buzze | Reddit r/nba | ❌ bloqué en accès direct, à revoir |

**Mesurer l'importance sans compter les retweets** : on regroupe les infos par sujet. Un sujet repris par 4 ou 5 sources (ESPN, Shams, TrashTalk, Stein…) passe en « Grosse annonce ».
On peut ajouter des mots-clés à fort poids : *trade, out for season, ACL, fired, signs max*.

## 2 bis. Vidéos
- **Clips ESPN par match** : l'API en donne 5 à 10 par match, avec le nom du joueur dans le titre (ex. : « Ausar Thompson rocks the rim… »). On les rattache directement aux grosses perfs détectées.
  ⚠️ Lecture des vidéos depuis la France à vérifier.
- **Chaîne YouTube officielle de la NBA** : elle publie chaque matin les vidéos « [Joueur] 45 PTS Full Highlights ». Pour les retrouver par nom de joueur, il faut une clé gratuite de l'API YouTube.
- **Replay League Pass** sur nba.com : un bouton par match.
- ⚠️ Les titres de ces vidéos donnent le résultat ou les stats. L'écran est donc coupé en deux :
  - **Zone sans spoiler** : étoiles et bouton replay.
  - **Zone « Déjà vu / je veux savoir »** : scores, perfs et vidéos.

## 2 ter. Analyses de spécialistes américains
Le principe : pour chaque analyste, on suit son flux (Substack, podcast, YouTube). Claude produit chaque matin un **résumé de 3 lignes en français** de ses nouveautés, avec le lien. Pour les vidéos YouTube, le résumé se fait à partir des sous-titres.

Pré-liste d'analystes, à valider :
| Analyste | Spécialité | Format accessible |
|---|---|---|
| Zach Lowe | Tactique, la référence | Podcast (RSS) |
| Kevin O'Connor | Jeunes joueurs, draft, trade | YouTube, podcast |
| Thinking Basketball (Ben Taylor) | Analyse vidéo pointue | YouTube |
| Kirk Goldsberry | Shot charts, data | ESPN |
| Brian Windhorst | Coulisses de la ligue | Podcast Hoop Collective |
| Marc Stein, Jake Fischer | Marché des transferts | Substack (RSS) ✅ |
| Dunc'd On (Nate Duncan) | Analyse cap et salaires | Podcast |
| John Hollinger | Analyse statistique | The Athletic, payant ❌ |

**Coût** : les résumés par Claude demandent une clé API Anthropic, environ quelques centimes par jour.
Autre option : les faire générer par une tâche planifiée Claude Code.

## 3. Architecture proposée (gratuite, sans serveur)
```
GitHub Actions (cron vers 7h, heure de Paris)
  └─ script Python : matchs + notes + news (+ résumé IA)
       └─ écrit data/today.json
GitHub Pages : index.html + manifest (PWA) qui lit today.json
iPhone : Safari → Partager → « Sur l'écran d'accueil »
```
- Les matchs se jouent la nuit, heure française : à 7h ils sont tous terminés.
- Option : une notification push le matin (« 2 matchs 5★ cette nuit »), possible avec les PWA sur iOS 16.4 et plus.

## Filtres

### Onglet Actu (en place, à valider)
- Le bloc « Grosses annonces » reste toujours visible en haut.
- En dessous, un fil unique trié par heure, avec les filtres : **Tout · Transferts · Blessures · Shams · Presse US · TrashTalk**.
- Le dernier filtre choisi est mémorisé.
- Le classement en Transferts ou Blessures se fait par mots-clés (trade, sign, injury, ACL…).

### Onglet Analyses (en place, à valider)
- Deux rangées de filtres qui se combinent :
  - **Format** : Tout · Podcasts · Vidéos · Articles.
  - **Analyste** : Tous · Zach Lowe · Kevin O'Connor · Thinking Basketball · Brian Windhorst · Nate Duncan · Marc Stein.
- Possible ensuite : un filtre **Thème** (Tactique, Transferts, Data, Coulisses, Contrats), déjà présent dans les données.

### Onglet Matchs (propositions, rien d'ajouté)
1. **Durée disponible** : « J'ai 15 min » ne montre que les 5★ avec le résumé ; « J'ai 2 h » montre le meilleur replay complet.
2. **Mes équipes** : en mettre en avant ou ne garder que celles-ci (équipes favorites mémorisées).
3. **Note minimale** : ★★★★ et plus, ou tout.
4. **Type de match** : Fin serrée · Remontée · Prolongation · Perf XXL (avec les tags déjà calculés).
5. **Joueurs à suivre** : les matchs où joue un joueur favori (Wemby, Flagg…), même sans grosse note.
6. **Affiches** : les matchs entre équipes du top 6, le choc de la nuit.

## Analystes branchés
| Analyste | Flux | Format |
|---|---|---|
| Zach Lowe | feeds.megaphone.fm/zach-lowe | Podcast |
| Kevin O'Connor | YouTube UCEjQ_ehQdvbYHYUNAVzC5vA | Vidéo |
| Thinking Basketball | YouTube UC3HPbvB6f58X_7SMIp6OPYw | Vidéo |
| Brian Windhorst | Hoop Collective (megaphone ESP4033296397) | Podcast |
| Nate Duncan | Dunc'd On (simplecast JGGpY1xu) | Podcast |
| Marc Stein | marcstein.substack.com/feed | Article |
| Kirk Goldsberry | pas encore de flux gratuit trouvé | — |

## Pistes pour optimiser l'app
- **Fiabilité** : chaque source peut tomber sans casser l'app. Ajouter une alerte (issue GitHub) quand une source renvoie zéro résultat deux jours de suite.
- **Rapidité** : l'app ne charge qu'un `data.json`. Ajouter un service worker pour un affichage instantané hors ligne, et un pré-chargement des logos.
- **Traduction et résumé par Claude** :
  - les annonces ESPN en jargon (« Acquired F… ») deviennent « Les Pelicans récupèrent Michael Porter Jr. contre Trey Murphy III et Jordan Poole » ;
  - un résumé de 3 lignes par podcast ;
  - une « Une du matin » en 5 phrases.
- **Dédoublonnage** : regrouper un même sujet couvert par Shams, ESPN et TrashTalk en une seule carte, avec le nombre de sources.
- **Blessures** : ne garder que les joueurs importants (temps de jeu > 25 min) ; sinon elles inondent le fil.
- **Note des matchs** :
  - recalibrer sur une saison entière d'historique ;
  - pondérer par l'enjeu (classement, Coupe NBA, playoffs) et par les rivalités.
- **Suivi « vu / pas vu »** : cocher un match regardé ; il descend dans la liste et ses spoilers se libèrent pour lui seul.
- **Notification** à 7h30 : « 2 matchs 5★ cette nuit » (notifications web sur iOS 16.4+, une fois l'app installée).
- **Version ordinateur** : déjà en 3 colonnes au-delà de 1000 px ; ajouter les raccourcis clavier (1-4 pour les onglets) et un lecteur vidéo intégré en panneau.
- **Historique** : une archive par date (`data/2026-12-14.json`) pour retrouver un bon match manqué les jours précédents.

## À valider
1. Le style (sombre, accent orange, couleurs des équipes) : validé dans l'ensemble, détails à affiner.
2. ~~Sources X~~ : réglé avec Bluesky, ESPN et les flux RSS.
3. Les filtres de l'onglet Actu (voir plus haut).
4. Les filtres de l'onglet Analyses (voir plus haut).
5. Les filtres de l'onglet Matchs : choisir parmi les 6 propositions.
6. Les analystes : la liste ci-dessus, plus les noms que tu ajouteras.
7. Les résumés et traductions par Claude : oui ou non (clé API Anthropic, quelques centimes par jour).
8. Les équipes et joueurs favoris.
9. Le replay « full possession » par défaut : envoyer un lien partagé depuis l'app NBA.

## Décisions du 16/12
- Onglet Vidéos supprimé (remplaçant à choisir).
- Pas de résumés ni de traductions par Claude.
- Pas de replay « full possession » par défaut : le lien `?watch` suffit.
- Blessures du fil Actu : seulement les absences de 2 semaines ou plus (date de retour ESPN, ou mention « season », « surgery »…).
- Analystes : Kevin O'Connor et Thinking Basketball pour commencer.
- Équipe favorite : Lakers (`FAV` dans build.py). Elle apporte :
  - un bloc en tête de l'onglet Matchs : son match de la nuit sans spoiler, le prochain match à l'heure de Paris, l'infirmerie complète ;
  - un filtre « Lakers » dans l'onglet Actu (news ESPN de l'équipe + articles qui citent l'équipe ou un joueur de l'effectif).
- En mode sans spoiler, les titres qui donnent un score ou un résultat (« 111-103 », « beat », « highlights »…) sont masqués dans le fil Actu.

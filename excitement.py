"""Prototype : note d'intérêt sans spoiler des matchs NBA de la nuit (données ESPN)."""
import json, sys, urllib.request

API = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
get = lambda u: json.load(urllib.request.urlopen(u, timeout=20))

def score_game(ev):
    s = get(f"{API}/summary?event={ev['id']}")
    wp = [p["homeWinPercentage"] for p in s.get("winprobability", [])]
    n = len(wp) or 1
    # 1) Suspense : somme des variations de proba de victoire (Excitement Index)
    swing = sum(abs(b - a) for a, b in zip(wp, wp[1:]))
    # 2) Fin serrée : part du dernier quart passée entre 30 % et 70 %
    last = wp[int(n * 0.75):] or [0.5]
    clutch = sum(0.3 <= x <= 0.7 for x in last) / len(last)
    # 3) Remontée : le vainqueur est descendu sous 15 %
    home_won = wp[-1] > 0.5 if wp else True
    low = min(wp if home_won else [1 - x for x in wp]) if wp else 0.5
    comeback = low < 0.15
    # 4) Prolongation(s)
    periods = ev["status"].get("period", 4)
    ot = max(0, periods - 4)
    # 5) Perfs individuelles (40 pts, triple-double…)
    perf = 0
    for team in s["boxscore"].get("players", []):
        st = team["statistics"][0]; keys = st["keys"]
        for a in st["athletes"]:
            v = dict(zip(keys, a.get("stats", [])))
            pts = int(v.get("points", 0) or 0)
            dbl = sum(int(v.get(k, 0) or 0) >= 10 for k in ("points", "rebounds", "assists", "steals", "blocks"))
            perf += (pts >= 40) + (pts >= 50) + (dbl >= 3)
    raw = swing * 2 + clutch * 4 + comeback * 2 + ot * 1.5 + perf * 1
    stars = max(1, min(5, round(raw / 6)))
    c = ev["competitions"][0]["competitors"]
    away = next(t for t in c if t["homeAway"] == "away")["team"]
    home = next(t for t in c if t["homeAway"] == "home")["team"]
    return dict(match=f"{away['displayName']} @ {home['displayName']}", note=round(raw, 1), etoiles=stars,
                tags=[t for t, ok in [("prolongation", ot), ("remontée", comeback), ("fin serrée", clutch > .5), ("perf XXL", perf)] if ok],
                replay=f"https://www.nba.com/games?date={ev['date'][:10]}")

date = sys.argv[1] if len(sys.argv) > 1 else None
events = get(f"{API}/scoreboard" + (f"?dates={date}" if date else ""))["events"]
games = sorted((score_game(e) for e in events if e["status"]["type"]["completed"]), key=lambda g: -g["note"])
for g in games:
    print(f"{'★' * g['etoiles']:<5} {g['note']:>5}  {g['match']:<50} {', '.join(g['tags'])}")

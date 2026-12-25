"""Construit data.json : matchs de la nuit (notés sans spoiler), perfs, vidéos, actu.

Usage : python3 build.py [AAAAMMJJ]   (par défaut : la veille, heure US)
"""
import json, re, sys, urllib.parse, base64, html, datetime as dt, urllib.request
import xml.etree.ElementTree as ET

API = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
UA = {"User-Agent": "nba-matin/0.1"}


def get(url, raw=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        b = r.read()
    return b if raw else json.loads(b)


def safe(f, default):
    try:
        return f()
    except Exception as e:  # une source en panne ne doit pas tout casser
        print("  ! source indisponible :", e, file=sys.stderr)
        return default


# ---------- Matchs ----------
def team(c):
    t = c["team"]
    return dict(abbr=t["abbreviation"], name=t["shortDisplayName"], full=t.get("displayName", ""), city=t.get("location", ""),
                color="#" + t.get("color", "333333"), alt="#" + t.get("alternateColor", "999999"),
                logo=t.get("logo", ""), score=int(c.get("score", 0) or 0))


def rate(ev, s):
    wp = [p["homeWinPercentage"] for p in s.get("winprobability", [])]
    n = len(wp) or 1
    swing = sum(abs(b - a) for a, b in zip(wp, wp[1:]))
    last = wp[int(n * 0.75):] or [0.5]
    clutch = sum(0.3 <= x <= 0.7 for x in last) / len(last)
    home_won = wp[-1] > 0.5 if wp else True
    low = min(wp if home_won else [1 - x for x in wp]) if wp else 0.5
    comeback = low < 0.15
    ot = max(0, ev["status"].get("period", 4) - 4)
    return swing, clutch, comeback, ot


def perfs_of(s):
    out = []
    for tm in s["boxscore"].get("players", []):
        abbr = tm["team"]["abbreviation"]
        st = tm["statistics"][0]
        for a in st["athletes"]:
            v = dict(zip(st["keys"], a.get("stats", [])))
            n = lambda k: int(v.get(k, 0) or 0)
            pts, reb, ast, stl, blk = n("points"), n("rebounds"), n("assists"), n("steals"), n("blocks")
            dbl = sum(x >= 10 for x in (pts, reb, ast, stl, blk))
            if pts >= 35 or dbl >= 3 or (pts >= 25 and (reb >= 15 or ast >= 13)):
                kind = "Triple-double" if dbl >= 3 else ("50 points" if pts >= 50 else ("40 points" if pts >= 40 else "Grosse soirée"))
                line = f"{pts} pts · {reb} reb · {ast} ast" + (f" · {blk} ctr" if blk >= 4 else "")
                out.append(dict(player=a["athlete"]["displayName"], last=a["athlete"]["displayName"].split()[-1] if a["athlete"]["displayName"].split()[-1] not in ("Jr.","Sr.","II","III","IV") else a["athlete"]["displayName"].split()[-2],
                                team=abbr, kind=kind, line=line, pts=pts, weight=pts + 15 * (dbl >= 3)))
    return out


def game(ev):
    s = get(f"{API}/summary?event={ev['id']}")
    swing, clutch, comeback, ot = rate(ev, s)
    perfs = perfs_of(s)
    big = sum((p["pts"] >= 40) + (p["pts"] >= 50) + (p["kind"] == "Triple-double") for p in perfs)
    raw = swing * 2 + clutch * 4 + comeback * 2 + ot * 1.5 + big
    c = ev["competitions"][0]["competitors"]
    away, home = (team(next(x for x in c if x["homeAway"] == k)) for k in ("away", "home"))
    clips = [dict(title=v.get("headline", ""), url=v.get("links", {}).get("web", {}).get("href", ""),
                  dur=v.get("duration", 0)) for v in s.get("videos", [])]
    hl = next((v for v in clips if "Highlights" in v["title"]), None)
    for p in perfs:  # rattache un clip à la perf si le nom apparaît
        p["clip"] = next((v["url"] for v in clips if p["player"] in v["title"] or p["last"] in v["title"]), None)
        q = urllib.parse.quote_plus(f'{p["player"]} highlights {away["name"]} vs {home["name"]}')
        p["yt"] = f"https://www.youtube.com/results?search_query={q}"
    tags = [t for t, ok in [(f"Prolongation{'s' if ot > 1 else ''}", ot), ("Remontée", comeback),
                            ("Fin serrée", clutch > .5), ("Perf XXL", big)] if ok]
    day = (dt.datetime.fromisoformat(ev["date"].replace("Z", "+00:00")) - dt.timedelta(hours=5)).strftime("%Y-%m-%d")
    replay = replay_link(away, home, day)
    return dict(id=ev["id"], away=away, home=home, note=round(raw, 1),
                stars=max(1, min(5, round(raw / 6))), tags=tags, ot=ot,
                replay=replay[0], replay_kind=replay[1],
                highlights=hl["url"] if hl else None,
                clips=[v for v in clips if v is not hl][:4], perfs=perfs)


# ---------- Lien replay nba.com / app NBA ----------
# Sur iPhone, un lien nba.com ouvre directement l'app NBA si elle est installée.
# Lien « ?watch » : ouvre directement le lecteur League Pass du match.
SCHEDULE = None


def nba_schedule():
    global SCHEDULE
    if SCHEDULE is None:
        SCHEDULE = {}  # en cas d'échec, on ne réessaie pas pour chaque match
        d = get("https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json")
        SCHEDULE = {}
        for day in d["leagueSchedule"]["gameDates"]:
            for g in day["games"]:
                key = (g["gameDateEst"][:10], g["awayTeam"]["teamTricode"], g["homeTeam"]["teamTricode"])
                SCHEDULE[key] = g["gameId"]
    return SCHEDULE


# Codes ESPN -> codes NBA quand ils diffèrent
TRI = {"GS": "GSW", "NY": "NYK", "NO": "NOP", "SA": "SAS", "UTAH": "UTA", "WSH": "WAS"}


def wikihoops_link(a, h, day):
    """Wikihoops affiche le lien League Pass officiel sur la page vidéo de chaque match."""
    page = get(f"https://wikihoops.com/games/{day}/{a}-{h}/video/", raw=True).decode("utf-8", "ignore")
    m = re.search(r"nba\.com/game/[a-z]+-vs-[a-z]+-\d{10}", page)
    return "https://www." + m.group(0) if m else None


def replay_link(away, home, day):
    a, h = TRI.get(away["abbr"], away["abbr"]), TRI.get(home["abbr"], home["abbr"])
    try:  # 1) calendrier officiel nba.com (marche si nba.com ne bloque pas le serveur)
        gid = nba_schedule()[(day, a, h)]
        return f"https://www.nba.com/game/{a.lower()}-vs-{h.lower()}-{gid}?watch", "game"
    except Exception:
        pass
    try:  # 2) wikihoops
        u = wikihoops_link(a, h, day)
        if u:
            return u + "?watch", "game"
    except Exception:
        pass
    return f"https://www.nba.com/games?date={day}", "day"  # 3) secours


# ---------- Ce soir : la prochaine nuit ----------
NATIONAL = re.compile(r"^(ESPN|ABC|TNT|NBC|Peacock|Prime Video|Amazon|NBA TV)$", re.I)


def pct(rec):
    try:
        w, l = map(int, rec.split("-")[:2])
        return w / max(1, w + l)
    except Exception:
        return 0.5


def next_games(day):
    """Premier jour après la nuit affichée qui a des matchs à venir (Noël, jours sans match…)."""
    d0 = dt.datetime.strptime(day, "%Y%m%d")
    for k in range(1, 5):
        d = (d0 + dt.timedelta(days=k)).strftime("%Y%m%d")
        games = tonight(d)
        if games:
            return games
    return []


def tonight(day):
    events = get(f"{API}/scoreboard?dates={day}")["events"]
    out = []
    for e in events:
        if e["status"]["type"]["state"] != "pre":
            continue
        c = e["competitions"][0]
        teams = {}
        for x in c["competitors"]:
            t = team(x)
            t["record"] = next((r.get("summary") for r in x.get("records", [])), "")
            teams[x["homeAway"]] = t
        tv = [n for b in c.get("broadcasts", []) for n in b.get("names", [])]
        national = [n for n in tv if NATIONAL.match(n)]
        spread = None
        odds = (c.get("odds") or [{}])[0]
        m = re.search(r"-?(\d+(?:\.\d+)?)", odds.get("details", "") or "")
        if m:
            spread = float(m.group(1))
        pa, ph = pct(teams["away"]["record"]), pct(teams["home"]["record"])
        fav = FAV in (teams["away"]["abbr"], teams["home"]["abbr"])
        close = spread is not None and spread <= 3.5
        clash = min(pa, ph) >= 0.6
        score = (pa + ph) * 2 + (1 - min(spread if spread is not None else 8, 15) / 15) * 3 + bool(national) + fav * 2
        tags = [t for t, ok in [("Choc", clash), ("Serré", close), ("Diffusé aux US", national), ("Mon équipe", fav)] if ok]
        out.append(dict(date=e["date"], away=teams["away"], home=teams["home"], tv=national or tv[:1],
                        spread=odds.get("details", ""), score=round(score, 2), tags=tags,
                        level=3 if score >= 6 else 2 if score >= 4.5 else 1))
    return sorted(out, key=lambda g: g["date"])


# ---------- Actu ----------
def transactions():
    d = get(f"{API}/transactions")
    since = dt.date.today() - dt.timedelta(days=4)
    out = []
    for t in d.get("transactions", []):
        day = t.get("date", "")[:10]
        if day and dt.date.fromisoformat(day) >= since:
            desc = t.get("description", "")
            heavy = bool(re.search(r"Acquired|Fired|Traded|extension|max", desc, re.I))
            out.append(dict(date=day, team=t.get("team", {}).get("abbreviation", ""), text=desc, heavy=heavy))
    return sorted(out, key=lambda x: (not x["heavy"], x["date"]), reverse=False)[:8]


def espn_news():
    d = get(f"{API}/news?limit=12")
    return [dict(title=a["headline"], text=a.get("description", ""), date=a.get("published", "")[:16],
                 url=a.get("links", {}).get("web", {}).get("href", ""),
                 shams="Shams" in a["headline"] or "Sources" in a["headline"]) for a in d["articles"]]


def bluesky(handle, n=6):
    d = get(f"https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed?actor={handle}&limit=20&filter=posts_no_replies")
    out, seen = [], set()
    for it in d.get("feed", []):
        txt = it["post"]["record"].get("text", "")
        if txt.startswith(("RT @", "🔁", "Reposted")) or "reason" in it or txt in seen:
            continue
        seen.add(txt)
        rk = it["post"]["uri"].rsplit("/", 1)[-1]
        out.append(dict(text=txt, date=it["post"]["record"].get("createdAt", "")[:16],
                        url=f"https://bsky.app/profile/{handle}/post/{rk}"))
    return out[:n]


def rss(url, n=6):
    root = ET.fromstring(get(url, raw=True))
    out = []
    for i in root.iter("item"):
        desc = re.sub("<[^>]+>", "", i.findtext("description") or "")
        out.append(dict(title=html.unescape(i.findtext("title") or ""), url=i.findtext("link") or "",
                        text=html.unescape(desc).strip()[:220], date=i.findtext("pubDate") or ""))
    return out[:n]


LONG = re.compile(r"season|indefinitely|surgery|several weeks|multiple weeks|months", re.I)


def long_injuries(team_abbr=None, hours=72, min_days=14):
    """Blessures d'au moins deux semaines. Sans équipe : seulement les nouvelles (mises à jour récentes)."""
    d = get(f"{API}/injuries")
    now = dt.datetime.now(dt.timezone.utc)
    out = []
    for t in d.get("injuries", []):
        for i in t.get("injuries", []):
            abbr = i["athlete"].get("team", {}).get("abbreviation") or ""
            if team_abbr and team_abbr not in (abbr, "") and team_abbr.lower() not in t.get("displayName", "").lower():
                continue
            when = dt.datetime.fromisoformat(i.get("date", "1970-01-01T00:00Z").replace("Z", "+00:00"))
            if not team_abbr and when < now - dt.timedelta(hours=hours):
                continue
            ret = (i.get("details") or {}).get("returnDate")
            days = (dt.date.fromisoformat(ret) - now.date()).days if ret else None
            if min_days == 0 or (days is not None and days >= min_days) or LONG.search(i.get("shortComment", "")):
                out.append(dict(player=i["athlete"]["displayName"], team=t.get("displayName", ""),
                                status=i.get("status", ""), text=i.get("shortComment", ""),
                                date=i.get("date", "")[:16], ret=ret or ""))
    return sorted(out, key=lambda x: x["date"], reverse=True)


# ---------- Équipe favorite ----------
FAV = "LAL"  # Lakers


def favorite():
    base = f"{API}/teams/{FAV.lower()}"
    t = get(base)["team"]
    now = dt.datetime.now(dt.timezone.utc)
    nxt = []
    for e in get(f"{base}/schedule").get("events", []):
        when = dt.datetime.fromisoformat(e["date"].replace("Z", "+00:00"))
        if when > now and len(nxt) < 3:
            c = e["competitions"][0]
            opp = next(x for x in c["competitors"] if x["team"]["abbreviation"] != t["abbreviation"])
            nxt.append(dict(date=e["date"], home=opp["homeAway"] == "away", opp=opp["team"]["displayName"],
                            opp_abbr=opp["team"]["abbreviation"],
                            tv=[b.get("media", {}).get("shortName", "") for b in c.get("broadcasts", [])][:2]))
    roster = [a["displayName"] for a in get(f"{base}/roster").get("athletes", [])]
    news = [dict(title=a["headline"], text=a.get("description", ""), date=a.get("published", "")[:16],
                 url=a.get("links", {}).get("web", {}).get("href", ""))
            for a in safe(lambda: get(f"{API}/news?team={t['id']}&limit=8")["articles"], [])]
    return dict(abbr=t["abbreviation"], name=t["displayName"], short=t["shortDisplayName"],
                color="#" + t.get("color", "552583"), alt="#" + t.get("alternateColor", "fdb927"),
                logo=next((l["href"] for l in t.get("logos", [])), ""), next=nxt, roster=roster, news=news,
                injuries=safe(lambda: long_injuries(t["abbreviation"], min_days=0), []))  # toutes, pour son équipe


# Analystes : flux gratuits (podcasts RSS, YouTube, Substack)
ANALYSTS = [
    dict(name="Kevin O'Connor", show="The Kevin O'Connor Show", fmt="video", themes=["Jeunes", "Transferts"],
         feed="https://www.youtube.com/feeds/videos.xml?channel_id=UCEjQ_ehQdvbYHYUNAVzC5vA"),
    dict(name="Thinking Basketball", show="Ben Taylor", fmt="video", themes=["Tactique", "Data"],
         feed="https://www.youtube.com/feeds/videos.xml?channel_id=UC3HPbvB6f58X_7SMIp6OPYw"),
]
ATOM = "{http://www.w3.org/2005/Atom}"
MEDIA = "{http://search.yahoo.com/mrss/}"
ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"


def analyst_feed(a, n=3):
    root = ET.fromstring(get(a["feed"], raw=True))
    out = []
    if root.tag == ATOM + "feed":  # YouTube
        for e in root.findall(ATOM + "entry")[:n]:
            desc = e.findtext(f"{MEDIA}group/{MEDIA}description") or ""
            out.append(dict(title=e.findtext(ATOM + "title"), url=e.find(ATOM + "link").get("href"),
                            date=e.findtext(ATOM + "published", "")[:16], text=desc[:240]))
    else:
        for i in list(root.iter("item"))[:n]:
            desc = html.unescape(re.sub("<[^>]+>", " ", i.findtext("description") or ""))
            date = i.findtext("pubDate") or ""
            try:
                date = dt.datetime.strptime(date[:25].strip(), "%a, %d %b %Y %H:%M:%S").strftime("%Y-%m-%dT%H:%M")
            except ValueError:
                pass
            out.append(dict(title=html.unescape(i.findtext("title") or ""), url=i.findtext("link") or "",
                            date=date, text=re.sub(r"\s+", " ", desc).strip()[:240],
                            dur=i.findtext(ITUNES + "duration") or ""))
    for o in out:
        o.update(name=a["name"], show=a["show"], fmt=a["fmt"], themes=a["themes"])
    return out


def analysts():
    items = []
    for a in ANALYSTS:
        items += safe(lambda: analyst_feed(a), [])
    return sorted(items, key=lambda x: x["date"], reverse=True)


def main():
    if len(sys.argv) > 1:
        day = sys.argv[1]
    else:  # la nuit dernière = la date US d'hier
        day = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=14)).strftime("%Y%m%d")
    events = get(f"{API}/scoreboard?dates={day}")["events"]
    for _ in range(4):  # nuit sans match ou pas encore jouée : on recule jusqu'à trouver une nuit terminée
        if len(sys.argv) > 1 or any(e["status"]["type"]["completed"] for e in events):
            break
        day = (dt.datetime.strptime(day, "%Y%m%d") - dt.timedelta(days=1)).strftime("%Y%m%d")
        events = get(f"{API}/scoreboard?dates={day}")["events"]
    games = sorted((game(e) for e in events if e["status"]["type"]["completed"]), key=lambda g: -g["note"])
    data = dict(
        night=f"{day[:4]}-{day[4:6]}-{day[6:]}",
        built=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        games=games,
        moves=safe(transactions, []),
        shams=safe(lambda: bluesky("shamsbot.bsky.social"), []),
        espn=safe(espn_news, []),
        trashtalk=safe(lambda: rss("https://trashtalk.co/feed/"), []),
        tonight=safe(lambda: next_games(day), []),
        injuries=safe(long_injuries, []),
        fav=safe(favorite, None),
        analysts=analysts(),
    )
    json.dump(data, open("data.json", "w"), ensure_ascii=False, indent=1)
    print(f"{len(games)} matchs, {len(data['moves'])} mouvements, {len(data['shams'])} posts Shams, "
          f"{len(data['espn'])} news ESPN, {len(data['trashtalk'])} TrashTalk")


if __name__ == "__main__":
    main()

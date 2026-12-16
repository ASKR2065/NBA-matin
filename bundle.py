"""Fabrique preview.html autonome (données + logos intégrés) pour l'aperçu Claude."""
import json, base64, urllib.request
d = json.load(open("data.json"))
cache = {}
for g in d["games"]:
    for t in (g["away"], g["home"]):
        a = t["abbr"].lower()
        if a not in cache:
            u = f"https://a.espncdn.com/combiner/i?img=/i/teamlogos/nba/500/{a}.png&h=160&w=160"
            try:
                cache[a] = "data:image/png;base64," + base64.b64encode(urllib.request.urlopen(u, timeout=20).read()).decode()
            except Exception:
                cache[a] = ""
        t["logo"] = cache[a]
if d.get("fav"):
    t = d["fav"]; a = t["abbr"].lower()
    if a not in cache:
        u = f"https://a.espncdn.com/combiner/i?img=/i/teamlogos/nba/500/{a}.png&h=160&w=160"
        try:
            cache[a] = "data:image/png;base64," + base64.b64encode(urllib.request.urlopen(u, timeout=20).read()).decode()
        except Exception:
            cache[a] = ""
    t["logo"] = cache[a]
blob = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
html = open("index.html").read().replace("<script>\n{", f"<script>window.DATA={blob};</script>\n<script>\n{{", 1)
open("preview.html", "w").write(html)
print(len(html) // 1024, "Ko")

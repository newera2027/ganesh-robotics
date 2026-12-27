import html, json, os, re, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

# ---- Your settings ----
NAME = "Ganesh Robotics"
PHONE = "9442621823"
SITE = "https://newera2027.github.io/ganesh-robotics/"
SUBSCRIBE_URL = ""   # paste your follow.it page link here
GOOGLE_VERIFY = ""   # paste the code from Google Search Console here

NEWS = {
 "Google News": "https://news.google.com/rss/search?q=artificial+intelligence+when:1d&hl=en-IN&gl=IN&ceid=IN:en",
 "TechCrunch": "https://techcrunch.com/category/artificial-intelligence/feed/",
 "MIT Technology Review": "https://www.technologyreview.com/topic/artificial-intelligence/feed",
 "IEEE Spectrum": "https://spectrum.ieee.org/feeds/topic/robotics.rss",
}
VIDEOS = "https://www.youtube.com/feeds/videos.xml?channel_id=UC7vVhkEfw4nOGp8TyDk7RcQ"  # Boston Dynamics
e = html.escape

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "GaneshRobotics/1.0 (" + SITE + ")"})
    return urllib.request.urlopen(req, timeout=30).read()

def entries(url, limit):
    out = []
    try:
        root = ET.fromstring(get(url))
        for el in root.iter():
            el.tag = el.tag.split("}")[-1]
        for it in [x for x in root.iter() if x.tag in ("item", "entry")][:limit]:
            link = it.find("link")
            href = (link.get("href") or link.text or "") if link is not None else ""
            title = (it.findtext("title") or "").strip()
            if title and href.startswith("http"):
                out.append((title, href.strip(), it.findtext("videoId")))
    except Exception as err:
        print("Skipped", url, err)
    return out

def images():
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search",
        "gsrsearch": "humanoid robot filetype:bitmap filew:>1900", "gsrnamespace": 6, "gsrlimit": 9,
        "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 1920})
    try:
        pages = json.loads(get("https://commons.wikimedia.org/w/api.php?" + q))["query"]["pages"].values()
        out = []
        for p in pages:
            i = p["imageinfo"][0]; m = i.get("extmetadata", {})
            who = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "Wikimedia Commons"))
            lic = m.get("LicenseShortName", {}).get("value", "")
            out.append((i["thumburl"], i["descriptionurl"], html.unescape(who).strip()[:60] + " " + lic))
        return out
    except Exception as err:
        print("Skipped images", err)
        return []

news = [(s, t, l) for s, u in NEWS.items() for t, l, _ in entries(u, 8)]
if not news:
    raise SystemExit("No news fetched; keeping the previous site")
vids = [v for v in entries(VIDEOS, 6) if v[2]]
pics = images()
now = datetime.now(timezone(timedelta(hours=5, minutes=30)))

sections = ""
for source in NEWS:
    rows = "".join(f'<li><a href="{e(l)}">{e(t)}</a></li>' for s, t, l in news if s == source)
    if rows:
        sections += f"<article><h3>{e(source)}</h3><ul>{rows}</ul></article>"
gallery = "".join(f'<figure><a href="{e(p)}"><img src="{e(u)}" alt="Robot photograph" loading="lazy"></a><figcaption>{e(c)}</figcaption></figure>' for u, p, c in pics)
videos = "".join(f'<figure><iframe src="https://www.youtube.com/embed/{e(v)}" title="{e(t)}" allowfullscreen loading="lazy"></iframe><figcaption>{e(t)}</figcaption></figure>' for t, _, v in vids)
hero = f"linear-gradient(90deg,#071a2bee,#071a2b66),url('{pics[0][0]}')" if pics else "none"
sub = f'<a class="btn" href="{e(SUBSCRIBE_URL)}">Get daily email updates</a>' if SUBSCRIBE_URL else '<a class="btn" href="feed.xml">Follow the news feed</a>'
verify = f'<meta name="google-site-verification" content="{e(GOOGLE_VERIFY)}">' if GOOGLE_VERIFY else ""
desc = "Ganesh Robotics publishes daily artificial intelligence and robotics news from around the world, with photos and videos."

page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{NAME} | Daily AI and robotics news</title><meta name="description" content="{desc}">{verify}
<link rel="alternate" type="application/rss+xml" href="feed.xml">
<link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600&family=Instrument+Sans&display=swap" rel="stylesheet">
<style>
body{{margin:0;background:#eef2f4;color:#071a2b;font:17px/1.6 'Instrument Sans',sans-serif}}
h1,h2,h3{{font-family:'Chakra Petch',sans-serif;line-height:1.15}}
header{{background:#071a2b {hero} center/cover;color:#fff;padding:14vh 6vw}}
h1{{font-size:clamp(2.6rem,8vw,5.5rem);margin:0}}
a{{color:#075a8c}} .btn{{display:inline-block;background:#ffb000;color:#071a2b;padding:12px 20px;text-decoration:none;font-weight:700}}
main{{padding:2vh 6vw}} .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr));gap:24px}}
article{{border-top:4px solid #ffb000}} figure{{margin:0}} img,iframe{{width:100%;aspect-ratio:16/9;object-fit:cover;border:0}}
figcaption{{font-size:13px}} footer{{background:#071a2b;color:#fff;padding:32px 6vw}} footer a{{color:#ffb000}}
</style></head><body>
<header><h1>{NAME}</h1><p>AI and robotics news from around the world, updated {now:%d %B %Y}.</p>{sub}</header>
<main><h2>Today's news</h2><div class="grid">{sections}</div>
<h2>Videos</h2><div class="grid">{videos}</div>
<h2>Photos</h2><div class="grid">{gallery}</div></main>
<footer><p>{NAME}<br>Contact: <a href="tel:+91{PHONE}">+91 {PHONE}</a></p><p>Headlines link to their original publishers.</p></footer>
</body></html>"""

os.makedirs("site", exist_ok=True)
def save(name, text):
    with open("site/" + name, "w", encoding="utf-8") as f:
        f.write(text)
items = "".join(f"<item><title>{e(t)}</title><link>{e(l)}</link><guid>{e(l)}</guid><description>{e(s)}</description></item>" for s, t, l in news)
save("index.html", page)
save("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{NAME}</title><link>{SITE}</link><description>{desc}</description>{items}</channel></rss>')
save("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{SITE}</loc><lastmod>{now:%Y-%m-%d}</lastmod></url></urlset>')

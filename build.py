#!/usr/bin/env python3
"""يبني الموقع من data/games.json و config.json. التشغيل: python3 build.py"""
import json, html, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent
C = json.loads((ROOT/"config.json").read_text(encoding="utf-8"))
GAMES = json.loads((ROOT/"data/games.json").read_text(encoding="utf-8"))
BASE = C["base_url"].rstrip("/")
E = html.escape
NAME, MAIL = E(C["site_name"]), E(C["contact_email"])

def ad(slot):
    """ضع كود Adsterra داخل ads/<slot>.html وسيظهر تلقائياً."""
    f = ROOT/"ads"/f"{slot}.html"
    code = f.read_text(encoding="utf-8").strip() if f.exists() else ""
    return f'<div class="ad" data-slot="{slot}">{code}</div>'

def gated_ads():
    """Ad scripts kept inert in a <template>; app.js activates them after the consent check."""
    code = "".join((ROOT/"ads"/f"{n}.html").read_text(encoding="utf-8")
                   for n in ("popunder", "socialbar") if (ROOT/"ads"/f"{n}.html").exists())
    return f'<template id="ads">{code}</template>'

def contact(prefix):
    return f'{prefix} <a href="mailto:{MAIL}">{MAIL}</a>' if MAIL else ""

def page(path, title, desc, body, extra=""):
    url = BASE + "/" + path
    out = ROOT/path/"index.html" if path else ROOT/"index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    social = "".join(f'<a href="{E(C[k])}" rel="noopener">{label}</a>'
                     for k, label in (("youtube_url","YouTube"),("telegram_url","Telegram")) if C.get(k))
    out.write_text(f"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(url)}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(url)}">
<meta property="og:type" content="website">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
{extra}{ad("head")}
</head>
<body>
<header><div class="wrap"><a class="logo" href="/">Play<b>Vane</b></a>
<nav><a href="/">Home</a><a href="/about/">About</a></nav></div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<p><a href="/privacy/">Privacy Policy</a><a href="/terms/">Terms of Use</a><a href="/dmca/">Copyright</a>{social}</p>
<p>{NAME} is an independent guide. We do not host game files, and every download link goes to an official source. Game names and trademarks belong to their owners.</p>
</div></footer>
<div id="cookie" hidden><span>We use cookies to run the site and show ads. <a href="/privacy/">Details</a></span><button type="button" data-c="1">Accept</button><button type="button" data-c="0" class="no">Reject</button></div>
{gated_ads()}
<script src="/assets/app.js" defer></script>
{ad("body-end")}
</body>
</html>
""".replace('<div class="ad" data-slot="head"></div>\n', '\n'), encoding="utf-8")

def cover(g, eager=False):
    inner = (f'<img src="{E(g["image"])}" alt="{E(g["name"])}" {"" if eager else "loading=lazy"}>'
             if g.get("image") else E(g["name"]))
    return f'<div class="cover" style="--h:{int(g["hue"])}">{inner}</div>'

def gallery(g):
    shots = g.get("screenshots") or []
    if not shots:
        return ""
    return "<h2>Screenshots</h2><div class=\"shots\">" + "".join(
        f'<img src="{E(u)}" alt="{E(g["name"])} screenshot" loading="lazy">' for u in shots[:4]) + "</div>"

def card(g):
    s = f'{g["name"]} {g["genre"]}'
    return (f'<a class="card" href="/games/{g["slug"]}/" data-genre="{E(g["genre"])}" data-search="{E(s)}">{cover(g)}'
            f'<div class="body"><h3>{E(g["name"])}</h3><p>{E(g["summary"])}</p></div></a>')

def li(items): return "".join(f"<li>{E(i)}</li>" for i in items)

def build_games():
    for g in GAMES:
        url = E(g["official_url"])
        platforms = "".join(f'<span class="tag">{E(p)}</span>' for p in g["platforms"])
        related = [x for x in GAMES if x["slug"] != g["slug"]]
        related.sort(key=lambda x: x["genre"] != g["genre"])
        credit = ('<p class="sub">Game data from <a href="https://www.freetogame.com/" rel="noopener">FreeToGame.com</a></p>'
                  if g.get("source") == "freetogame" or "freetogame.com" in g.get("image", "") else "")
        ld = json.dumps({"@context":"https://schema.org","@type":"VideoGame","name":g["name"],"genre":g["genre"],
                         "description":g["summary"],"url":f'{BASE}/games/{g["slug"]}/'}, ensure_ascii=False).replace("<","\\u003c")
        body = f"""<article>
{cover(g, True)}
<h1>{E(g["name"])}</h1>
<p><span class="tag">{E(g["genre"])}</span><span class="tag">Free to play</span>{platforms}</p>
<p>{E(g["summary"])}</p>
<a class="btn" href="{url}" target="_blank" rel="noopener nofollow">Download from the official source</a>
{ad("game-top")}
<h2>About the game</h2>{"".join(f"<p>{E(p)}</p>" for p in g["about"])}
{gallery(g)}
<h2>Key features</h2><ul>{li(g["features"])}</ul>
<h2>How to download</h2>
<ol><li>Open <a href="{url}" target="_blank" rel="noopener nofollow">{E(g["official_source"])}</a>.</li>
<li>Choose your platform and check the system requirements listed there.</li>
<li>Create an account if asked, then install the launcher or the game.</li>
<li>Update the game and start playing. Never download it from unofficial sites.</li></ol>
{ad("game-middle")}
<h2>Beginner tips</h2><ul>{li(g["tips"])}</ul>
<h2>FAQ</h2>
<p><b>Is it free?</b><br>The core game is free to play. Optional in-game purchases may be available.</p>
<p><b>Do I need an internet connection?</b><br>Yes, you need to be online to play with others.</p>
{credit}
</article>
<h2>You might also like</h2><div class="grid">{"".join(card(x) for x in related[:4])}</div>"""
        page(f'games/{g["slug"]}/', f'{g["name"]} Download (Official) & Beginner Tips | {C["site_name"]}',
             g["summary"], body, f'<script type="application/ld+json">{ld}</script>\n')

def build_home():
    genres = list(dict.fromkeys(g["genre"] for g in GAMES))
    chips = '<button type="button" data-genre="" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" data-genre="{E(x)}" aria-pressed="false">{E(x)}</button>' for x in genres)
    body = f"""<section class="hero"><h1>Find your next free game</h1>
<p class="sub">Game info, beginner tips and official download links.</p>
<input id="q" class="search" type="search" placeholder="Type a game name…" aria-label="Search games" autocomplete="off">
<div class="chips">{chips}</div></section>
{ad("home-top")}
<div class="grid">{"".join(card(g) for g in GAMES)}</div>
<p id="empty" hidden>No game matches that name. Try another one.</p>
{ad("home-bottom")}"""
    page("", f'{C["site_name"]} | Free Games & Official Download Links',
         "A guide to free-to-play games: info, beginner tips and official download links.", body)

LEGAL = {
"privacy": ("Privacy Policy", f"""
<p>Last updated: {E(C["updated"])}. This policy explains how the {NAME} website and its publishing tool handle data.</p>
<h2>What we collect</h2><p>You do not need an account, and we do not ask for your name or other personal details on the site. Our hosting provider logs standard technical data such as IP address and browser type for security and operation. If you email us, we use your address only to reply.</p>
<h2>Local storage and cookies</h2><p>Your browser stores your choice to hide the cookie notice. Advertising partners may set their own cookies.</p>
<h2>Advertising</h2><p>We show ads from Adsterra and its partners, including pop-under ads and floating "social bar" ads. They may use cookies or similar identifiers and collect data such as IP address and device type to deliver and measure ads and to prevent fraud. See the <a href="https://adsterra.com/privacy-policy/" rel="noopener">Adsterra Privacy Policy</a>.</p>
<p>Visitors whose device is set to a European time zone are asked before these ads load. <button type="button" id="reset-consent" class="link">Change my ad choice</button></p>
<h2>Third-party services</h2><p>The site uses Google Fonts and links to external websites that have their own policies.</p>
<h2>Use of YouTube API Services</h2>
<p>Our publishing tool uses YouTube API Services to upload videos to the {NAME} channel and manage their data. It is used only by the channel owner and does not let visitors sign in with their accounts.</p>
<p>Data used: an OAuth token for our own channel, and the IDs, titles and status of published videos. The token is stored as an encrypted secret on our automation platform. We do not sell this data or share it with advertisers. It is deleted when the tool is shut down or access is revoked.</p>
<p>By using these services you are subject to the <a href="https://www.youtube.com/t/terms" rel="noopener">YouTube Terms of Service</a> and the <a href="https://policies.google.com/privacy" rel="noopener">Google Privacy Policy</a>. Access can be revoked on the <a href="https://myaccount.google.com/permissions" rel="noopener">Google account permissions page</a>.</p>
<h2>Children</h2><p>The site is not directed at children under 13, and we do not knowingly collect their data.</p>
<h2>Your rights</h2><p>Depending on where you live (for example the EEA, the UK or California), you may have the right to access, correct or delete your personal data, or to object to its processing. {contact("Contact")} We may update this policy and will post the new date here.</p>"""),
"terms": ("Terms of Use", f"""
<p>By using {NAME} you agree to these terms.</p>
<h2>The service</h2><p>We provide information about games and links to their official sources. We do not host or distribute game files, and we do not represent their publishers.</p>
<h2>Accuracy</h2><p>AI tools may help us write some text. Prices, platforms and requirements can change, so check the official source.</p>
<h2>Liability</h2><p>Downloading software and using external sites is subject to their terms and is at your own risk.</p>
<h2>Acceptable use</h2><p>You may not use the site to harm it or its visitors, or to generate artificial traffic or ad clicks.</p>"""),
"about": ("About", f"""<p>{NAME} is a guide to free-to-play games. For each game we collect a clear overview, its main features, tips for getting started and the official download link.</p>
<p>We never publish pirated games or modified files.</p>"""),
"dmca": ("Copyright", f"""<p>Game names, trademarks and materials belong to their owners and are mentioned for identification only.</p>
<p>If you are a rights holder and want content changed or removed, {contact("email")} with your name and role, the content URL, proof of ownership and a statement that the information is accurate. We review every request promptly.</p>"""),
}

def main():
    shutil.rmtree(ROOT/"games", ignore_errors=True)
    shutil.rmtree(ROOT/"contact", ignore_errors=True)
    build_home(); build_games()
    for slug, (title, body) in LEGAL.items():
        page(f"{slug}/", f'{title} | {C["site_name"]}', title, f"<article><h1>{title}</h1>{body}</article>")
    page("notfound_tmp/", "Page not found", "404", '<section class="hero"><h1>Page not found</h1><p><a class="btn" href="/">Find a game</a></p></section>')
    (ROOT/"notfound_tmp/index.html").replace(ROOT/"404.html"); (ROOT/"notfound_tmp").rmdir()
    paths = [""] + [f"games/{g['slug']}/" for g in GAMES] + [f"{s}/" for s in LEGAL]
    (ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{E(BASE)}/{p}</loc></url>\n" for p in paths) + "</urlset>\n", encoding="utf-8")
    (ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    if not MAIL:
        print("تنبيه: أضف contact_email في config.json (مطلوب لطلبات الخصوصية وحقوق الملكية)")
    print(f"تم: {len(GAMES)} لعبة")

if __name__ == "__main__":
    main()

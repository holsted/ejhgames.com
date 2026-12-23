"""Write index.html, 404.html and each game's page. To add a game, add it to
GAMES, then run: python3 tools/make_pages.py"""
import os
from html import escape
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = "https://ejhgames.com"

# keys: (keyboard keys, what they do). pad: (key code, label) for phones.
GAMES = [
    {"slug": "runny-runny", "title": "Blobby’s Adventure", "color": "tomato", "theme": "#ee5238", "n": 1,
     "line": "Dodge your way through the jungle, the desert and the lava.",
     "alt": "Blobby, a red square in a top hat, next to a gold trophy and a volcano",
     "keys": [(["W", "A", "S", "D"], "or arrows to move"), (["P"], "pause"), (["R"], "retry")],
     "pad": [("KeyP", "Pause"), ("KeyR", "Retry")]},
    {"slug": "runny-runny-2", "title": "Blobby’s Adventure 2", "color": "yolk", "theme": "#ffc629", "n": 2,
     "line": "Explore four lands and take on the Werewolf King.",
     "alt": "Blobby facing the Werewolf King under a full moon, with a castle behind them",
     "keys": [(["W", "A", "S", "D"], "or arrows to move"), (["Space"], "swing"), (["E"], "talk and choose"),
              (["J"], "jump, once you have the boots"), (["Q"], "switch weapon"), (["1", "to", "5"], "power-ups"), (["P"], "pause and save")],
     "pad": [("Space", "Swing"), ("KeyE", "Talk"), ("KeyJ", "Jump"), ("KeyQ", "Weapon"), ("KeyP", "Pause"), ("KeyS", "Save")]},
]


def head(title, desc, path, theme):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="{theme}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/assets/share.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.png">
<link rel="preload" href="/assets/fonts/gasoek-one.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css">
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "ae282806e55c469b8199415069ecfece"}}'></script><!-- End Cloudflare Web Analytics -->
</head>
"""


def write(path, text):
    path = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


slabs = "".join(f"""
    <li><a class="slab {g['color']}" href="/{g['slug']}/">
      <img src="/assets/shots/{g['n']}-title.webp" data-loop="/assets/shots/loop-{g['n']}.webp" width="960" height="720" alt="{g['alt']}">
      <div class="slab-label">
        <div><h2>{g['title']}</h2><p>{g['line']}</p></div>
        <svg class="play" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="12" fill="#14213f"/><path d="M18 13v22l18-11z" fill="#fff"/></svg>
      </div>
    </a></li>""" for g in GAMES)
desc = "Free games to play in your browser. Nothing to install."
write("index.html", head("EJH Games", desc, "/", "#93d9bc") + f"""<body>
<main class="home">
  <header class="masthead">
    <h1>EJH Games</h1>
    <p>Pick a game and play it right here. Nothing to install.</p>
  </header>
  <ul class="games">{slabs}
  </ul>
</main>
<script src="/assets/home.js" defer></script>
</body>
</html>
""")

ARROWS = [("ArrowUp", "Up", "▲"), ("ArrowLeft", "Left", "◀"), ("ArrowRight", "Right", "▶"), ("ArrowDown", "Down", "▼")]
for g in GAMES:
    keys = "".join("<li>" + "".join(f"<kbd>{k}</kbd>" if k != "to" else "to " for k in ks) + f" {what}</li>" for ks, what in g["keys"])
    dirs = "".join(f'<button type="button" data-code="{c}" aria-label="{n}">{t}&#xFE0E;</button>' for c, n, t in ARROWS)
    acts = "".join(f'<button type="button" data-code="{c}">{escape(t)}</button>' for c, t in g["pad"])
    write(f"{g['slug']}/index.html", head(f"{g['title']} | EJH Games", g["line"], f"/{g['slug']}/", g["theme"]) + f"""<body class="room {g['color']}">
<nav class="bar"><a href="/">EJH Games</a><button type="button" id="fullscreen">Full screen</button></nav>
<div class="screen"><iframe src="play/" title="{g['title']}" allow="autoplay; fullscreen; gamepad"></iframe></div>
<div class="pad"><div class="dirs">{dirs}</div><div class="acts">{acts}</div></div>
<h1>{g['title']}</h1>
<ul class="keys">{keys}</ul>
<script src="/assets/game.js" defer></script>
</body>
</html>
""")

write("404.html", head("Page not found | EJH Games", desc, "/404.html", "#93d9bc") + """<body>
<main class="lost"><h1>Nothing here</h1><p>That page doesn’t exist. <a href="/">See the games</a></p></main>
</body>
</html>
""")

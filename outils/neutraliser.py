#!/usr/bin/env python3
"""Transforme une copie du site quiypense.org en préprod inoffensive (preprod.quiypense.org).

Usage : python3 outils/neutraliser.py <dossier _site> <branche> <commit court>

- toutes les adresses https://quiypense.org deviennent https://preprod.quiypense.org (liens, partage, PWA, canonical) ;
- aucune copie vers l'étude (Apps Script), aucun appel n8n ni relais Intentions, pas de Google Analytics ;
- anti-robot Cloudflare en clé de test (toujours valide) ;
- noindex sur chaque page, robots.txt fermé, bandeau « Préprod » en bas de chaque page.
Le script échoue si une adresse de production reste dans la copie : la préprod ne part pas.
"""
import pathlib, re, sys, html

racine, branche, commit = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
PROD, PREPROD = "https://quiypense.org", "https://preprod.quiypense.org"
MORT = "data:,preprod"   # fetch vers une adresse data: échoue tout de suite, sans réseau ; les appels sont déjà dans des try/catch

REMPLACEMENTS = [
    (re.compile(r'(const ETUDE_URL = )"[^"]*"'), r'\1""'),          # ETUDE_URL vide : le site saute l'envoi (« !ETUDE_URL »)
    (re.compile(r'(const INTENTIONS_URL = )"[^"]*"'), r'\1""'),     # vide : le site simule { ok: true }
    (re.compile(r'https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec'), MORT),
    (re.compile(r'https://charlusminus\.app\.n8n\.cloud/webhook/[A-Za-z0-9_-]+'), MORT),
    (re.compile(r'https://quiypense-mcp\.quiypense-mcp\.workers\.dev/intentions'), MORT),
    (re.compile(r'https://www\.googletagmanager\.com/gtag/js'), "data:text/javascript,//"),  # gtag.js remplacé par un commentaire vide, la suite (?id=…) est commentée
    (re.compile(r'0x4AAAAAAE-qa9jJxGWCyc5B'), "1x00000000000000000000AA"),                 # clé de test Cloudflare, toujours validée
    (re.compile(re.escape(PROD) + r'(?![A-Za-z0-9.-])'), PREPROD),
]
INTERDITS = ["script.google.com/macros", "n8n.cloud/webhook", "googletagmanager.com/gtag", "workers.dev/intentions",
             "0x4AAAAAAE-qa9jJxGWCyc5B"]

meta = '<meta name="robots" content="noindex, nofollow">'
b = html.escape(branche)
bandeau = ('<div id="bandeau-preprod" style="position:fixed;left:0;right:0;bottom:0;z-index:2147483647;'
           'background:#1d1d1b;color:#fff;font:13px/1.4 system-ui,sans-serif;padding:6px 12px;text-align:center;opacity:.92;pointer-events:none">'
           f'Préprod : branche <b>{b}</b>, commit {html.escape(commit)}. Rien n\'est envoyé à l\'étude, à n8n ni à Google Analytics.</div>')

TEXTE = {".html", ".js", ".css", ".json", ".webmanifest", ".xml", ".txt", ".svg"}
n = 0
for f in racine.rglob("*"):
    if not f.is_file() or f.suffix not in TEXTE:
        continue
    t = f.read_text(encoding="utf-8", errors="surrogateescape")
    avant = t
    for motif, rempl in REMPLACEMENTS:
        t = motif.sub(rempl, t)
    if f.suffix == ".html":
        t = re.sub(r'<meta name="robots"[^>]*>\s*', "", t)
        t = re.sub(r"(<head[^>]*>)", r"\1" + meta, t, count=1)
        t = re.sub(r"</body>", bandeau + "</body>", t, count=1)
    if t != avant:
        f.write_text(t, encoding="utf-8", errors="surrogateescape"); n += 1

(racine / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
(racine / "CNAME").write_text("preprod.quiypense.org\n", encoding="utf-8")
for f in racine.glob("*.txt"):          # clé IndexNow : la préprod ne se signale à aucun moteur
    if re.fullmatch(r"[0-9a-f]{32}\.txt", f.name):
        f.unlink()

fuites = []
for f in racine.rglob("*"):
    if f.is_file() and f.suffix in TEXTE:
        t = f.read_text(encoding="utf-8", errors="surrogateescape")
        for i in INTERDITS:
            if i in t: fuites.append(f"{f.relative_to(racine)} : {i}")
        if re.search(re.escape(PROD) + r'(?![A-Za-z0-9.-])', t): fuites.append(f"{f.relative_to(racine)} : {PROD}")
if fuites:
    print("Adresses de production restées dans la préprod :"); print("\n".join(fuites[:50])); sys.exit(1)
print(f"OK : {n} fichiers neutralisés, aucune adresse de production restante.")

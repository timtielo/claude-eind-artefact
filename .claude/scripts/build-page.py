#!/usr/bin/env python3
"""Bouw een invulpagina uit een JSON-beschrijving.

Gebruik:
    python3 build-page.py <data.json> <uitvoer.html> [--artefact]

De skill /eind-artefact bouwt hierop: de afsluiting van een werksessie. Het
schema staat in .claude/skills/eind-artefact/references/paginaschema.md. Dit
script bevat alleen de opmaak; wat erin gaat bepaalt de skill.

Een item is 'status' (Gedaan / Mee bezig / Nog niet / Vervalt, de default) of
'kies' (genummerde opties A t/m E met een advies-label). Beide gebruiken
hetzelfde knop- en opslagmechanisme, dus alles eronder werkt voor allebei.

Met --artefact komt er geen eigen documentschil om de pagina (geen doctype,
html, head of body): de Artifact-publicatie plakt die er zelf om, en een
tweede schil breekt de pagina. Het favicon gaat daar als emoji mee in de
Artifact-call, niet als <link rel="icon">.
"""
import json, html, pathlib, sys

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
VLAGGEN = {a for a in sys.argv[1:] if a.startswith("--")}
ARTEFACT = "--artefact" in VLAGGEN

if len(ARGS) != 2 or (VLAGGEN - {"--artefact"}):
    sys.exit("gebruik: build-page.py <data.json> <uitvoer.html> [--artefact]")

DATA = json.loads(pathlib.Path(ARGS[0]).read_text())
FAV = DATA.get("favicon", "")
SECTIES = DATA["secties"]
VRAGEN = [(q["vraag"], q["toelichting"]) for q in DATA.get("vragen", [])]
DATUM_LABEL = DATA.get("datumLabel", "")
KOP = DATA.get("kop", "Wat er open staat")
LEDE = DATA.get("lede", "")
STORAGE = DATA.get("storageKey", "sessie")
BESTANDSNAAM = DATA.get("downloadNaam", "antwoorden.md")
EYEBROW = DATA.get("eyebrow", "Eind-artefact &middot; sessie")
KOPIE_KOP = DATA.get("kopieKop", "Antwoorden")
LETTERS = "ABCDE"


def kies_html(it):
    """Opties A t/m E. Maximaal vijf: meer keuzes maakt de vraag niet scherper."""
    opties = it["opties"][:5]
    knoppen = []
    for n, o in enumerate(opties):
        tekst = o["tekst"] if isinstance(o, dict) else o
        advies = isinstance(o, dict) and o.get("advies")
        knoppen.append(
            f'<button type="button" class="opt kop-optie{" advies" if advies else ""}" '
            f'data-v="{LETTERS[n]}" data-label="{html.escape(tekst, quote=True)}">'
            f'<span class="letter">{LETTERS[n]}</span>'
            f'<span class="otxt">{html.escape(tekst)}</span>'
            f'{"<span class=advies-l>advies</span>" if advies else ""}</button>')
    return f'<div class="seg opties" role="group" aria-label="Keuze">{"".join(knoppen)}</div>'


def status_html():
    return """<div class="seg" role="group" aria-label="Status">
            <button type="button" class="opt" data-v="gedaan">Gedaan</button>
            <button type="button" class="opt" data-v="bezig">Mee bezig</button>
            <button type="button" class="opt" data-v="open">Nog niet</button>
            <button type="button" class="opt" data-v="vervalt">Vervalt</button>
          </div>"""


def item_html(m, idx, it):
    key = f"{m['id']}-{idx}"
    kies = it.get("soort") == "kies"
    ctx = f'<div class="ctx">{it["ctx"]}</div>' if it.get("ctx") else ""
    klassen = "item" + (" zwaar" if it.get("zwaar") else "") + (" kies" if kies else "")
    plaats = it.get("placeholder") or ("Toelichting, of iets anders" if kies
                                       else "Opmerking, wat je erover kwijt wilt")
    return f"""
      <li class="{klassen}" data-key="{key}">
        <div class="itop">
          <span class="bullet"></span>
          <div class="ibody">
            <p class="ttl">{html.escape(it['t'])}</p>
            {ctx}
          </div>
        </div>
        <div class="ctrl">
          {kies_html(it) if kies else status_html()}
          <textarea class="note" rows="3" placeholder="{html.escape(plaats, quote=True)}"></textarea>
        </div>
      </li>"""


def doc_html(m):
    """Een document dat beoordeeld moet worden staat voluit op de pagina, niet als pad."""
    if not m.get("doc"):
        return ""
    kop = html.escape(m.get("docKop", "Ter beoordeling"))
    return f'<div class="docblok"><span class="dkop">{kop}</span><div class="dtekst">{m["doc"]}</div></div>'


def tabel_html(m):
    t = m.get("tabel")
    if not t:
        return ""
    kop = t.get("kop", [])
    koppen = "".join(f"<th>{html.escape(k)}</th>" for k in kop)
    # data-label draagt de kolomkop mee, zodat de tabel op een telefoon kan stapelen tot
    # gelabelde blokken in plaats van zijwaarts uit beeld te lopen.
    def cel(i, c):
        label = f' data-label="{html.escape(kop[i])}"' if i < len(kop) else ""
        return f"<td{label}>{c}</td>"
    rijen = "".join("<tr>" + "".join(cel(i, c) for i, c in enumerate(r)) + "</tr>"
                    for r in t.get("rijen", []))
    return (f'<div class="tblwrap"><table class="tbl">'
            f'{f"<thead><tr>{koppen}</tr></thead>" if koppen else ""}<tbody>{rijen}</tbody></table></div>')


def secnote_html(m):
    """Onder elke sectie een veld, ook waar geen vraag staat. Er mag nergens een
    plek zijn waar de lezer wel iets kwijt wil en niet kan."""
    if not m.get("notitie"):
        return ""
    return (f'<div class="secnote-wrap"><label class="snkop" for="sn-{m["id"]}">'
            f'{html.escape(m["notitie"])}</label>'
            f'<textarea class="note secnote" id="sn-{m["id"]}" rows="2" '
            f'data-key="sectie-{m["id"]}" data-titel="{html.escape(m["titel"], quote=True)}" '
            f'placeholder="{html.escape(m.get("notitiePlaceholder", "Alleen als er iets niet klopt"), quote=True)}">'
            f'</textarea></div>')


secties = []
for m in SECTIES:
    items = "".join(item_html(m, i, it) for i, it in enumerate(m.get("items", [])))
    link = (f'<a class="nlink" href="{m["url"]}" target="_blank" rel="noopener">{html.escape(m.get("linkTekst","Bron"))} &rarr;</a>'
            if m.get("url") else "")
    meta = f'<p class="meta">{m["meta"]}</p>' if m.get("meta") else ""
    intro = f'<p class="intro">{m["intro"]}</p>' if m.get("intro") else ""
    lijst = f'<ol class="items">{items}</ol>' if items else ""
    secties.append(f"""
    <section class="meet" id="{m['id']}">
      <header class="mhead">
        <div>
          <h2>{html.escape(m['titel'])}</h2>
          {meta}
        </div>
        {link}
      </header>
      {intro}
      {doc_html(m)}
      {tabel_html(m)}
      {lijst}
      {secnote_html(m)}
    </section>""")

nav_html = ""
if DATA.get("nav"):
    schakels = "".join(
        f'<a href="{n["url"]}"{"" if n["url"].startswith("#") else " target=_blank rel=noopener"}>'
        f'{html.escape(n["tekst"])}{"" if n["url"].startswith("#") else " &nearr;"}</a>'
        for n in DATA["nav"])
    nav_html = f'<nav class="kruis">{schakels}</nav>'

vragen_html = "".join(
    f'<li><p class="qt">{html.escape(q)}</p><p class="qd">{d}</p>'
    f'<textarea class="note qnote" rows="2" data-key="vraag-{i}" placeholder="Jouw antwoord"></textarea></li>'
    for i, (q, d) in enumerate(VRAGEN))

total = sum(len(m.get("items", [])) for m in SECTIES)

# Geen open vragen? Dan geen leeg kader. Kop telt zichzelf, want "vijf dingen" bij twee vragen
# is precies het soort detail dat de pagina ongeloofwaardig maakt.
TELWOORD = {1: "Eén ding", 2: "Twee dingen", 3: "Drie dingen", 4: "Vier dingen",
            5: "Vijf dingen", 6: "Zes dingen", 7: "Zeven dingen", 8: "Acht dingen"}
if VRAGEN:
    # "Eén ding die" is fout Nederlands; enkelvoud krijgt 'dat'.
    relatief = "dat" if len(VRAGEN) == 1 else "die"
    kop_vragen = DATA.get("vragenTitel") or (
        f"{TELWOORD.get(len(VRAGEN), str(len(VRAGEN)) + ' dingen')} "
        f"{relatief} ik zelf niet kan uitzoeken")
    sub_vragen = DATA.get("vragenSub") or (
        "Tegenstrijdigheden en gaten die ik tegenkwam bij het kruisen. "
        "Zonder jouw antwoord kies ik hier niets.")
    vragenblok = f"""<section class="qs">
    <h2>{html.escape(kop_vragen)}</h2>
    <p class="sub">{sub_vragen}</p>
    <ol>{vragen_html}</ol>
  </section>"""
else:
    vragenblok = ""

SCHIL_OPEN = """<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>__TABTITEL__</title>
<link rel="icon" href="__FAV__">
</head>
<body>
"""
SCHIL_SLUIT = """
</body>
</html>"""

# In artefact-modus blijft alleen de <title> over: de publicatie leest die als
# naam van de pagina, de rest van de schil komt van haar.
TITEL_ALLEEN = """<title>__TABTITEL__</title>
"""

DOC = """<style>
:root{
  --navy:#0b2027; --orange:#e96020; --orange-deep:#bf4c0e; --teal:#70a9a1;
  --steel:#40798c; --sage:#cfd7c7; --cream:#f6f1d1; --paper:#fbfaf7;
  --ink:#0b2027; --muted:#5d6b70; --line:#e3e1da; --white:#fff;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{
  margin:0; background:var(--paper); color:var(--ink);
  font-family:'Rubik',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;
  font-size:16px; line-height:1.6; font-weight:300;
}
.wrap{max-width:900px; margin:0 auto; padding:28px 20px 120px}

/* kop */
.top{border-bottom:3px solid var(--navy); padding-bottom:22px; margin-bottom:8px}
.eyebrow{font-size:12px; letter-spacing:.16em; text-transform:uppercase; color:var(--orange-deep); font-weight:600; margin:0 0 8px}
h1{font-size:clamp(26px,5vw,38px); line-height:1.15; margin:0 0 10px; font-weight:600; letter-spacing:-.01em}
.lede{margin:0; color:var(--muted); max-width:62ch}
.lede b{color:var(--ink); font-weight:500}

/* voortgang */
.bar{position:sticky; top:0; z-index:20; background:var(--paper); padding:14px 0 12px; margin-bottom:22px;
     border-bottom:1px solid var(--line); display:flex; gap:14px; align-items:center; flex-wrap:wrap}
.track{flex:1 1 200px; height:8px; background:var(--line); border-radius:99px; overflow:hidden; min-width:140px}
.fill{height:100%; width:0; background:var(--teal); border-radius:99px; transition:width .25s ease}
.count{font-size:13px; color:var(--muted); font-variant-numeric:tabular-nums; white-space:nowrap}
.count b{color:var(--ink); font-weight:600}

/* meeting */
.meet{margin:0 0 34px; background:var(--white); border:1px solid var(--line); border-radius:14px; overflow:hidden}
.mhead{display:flex; gap:16px; justify-content:space-between; align-items:flex-start; flex-wrap:wrap;
       padding:20px 22px 14px; background:var(--navy); color:#fff}
.mhead h2{margin:0 0 4px; font-size:21px; font-weight:600; letter-spacing:-.01em}
.meta{margin:0; font-size:13px; color:#b9c6cb; line-height:1.5}
.met{color:#8fa3aa}
.nlink{font-size:13px; color:var(--cream); text-decoration:none; border-bottom:1px solid rgba(246,241,209,.4); white-space:nowrap; padding-bottom:1px}
.nlink:hover{border-bottom-color:var(--cream)}
.intro{margin:0; padding:16px 22px; background:var(--cream); font-size:14.5px; color:#3d4a4f; border-bottom:1px solid var(--line)}
.intro code{background:rgba(11,32,39,.08); padding:1px 5px; border-radius:4px; font-size:12.5px;
            font-family:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,monospace}

/* items */
.items{list-style:none; margin:0; padding:0; counter-reset:it}
.item{padding:18px 22px; border-bottom:1px solid var(--line)}
.item:last-child{border-bottom:0}
.item.zwaar{background:#fff9f5; box-shadow:inset 3px 0 0 var(--orange)}
.itop{display:flex; gap:12px; align-items:flex-start}
.bullet{counter-increment:it; flex:0 0 24px; height:24px; border-radius:50%; background:var(--navy); color:#fff;
        font-size:12px; font-weight:600; display:grid; place-items:center; margin-top:2px}
.bullet::before{content:counter(it)}
.item.zwaar .bullet{background:var(--orange)}
.ibody{flex:1 1 auto; min-width:0}
.ttl{margin:0; font-size:16px; font-weight:500; line-height:1.45}
.ctx{margin:9px 0 0; font-size:14px; color:var(--muted); background:#f4f5f2; border-left:3px solid var(--sage);
     padding:10px 13px; border-radius:0 8px 8px 0}
.item.zwaar .ctx{background:#fff; border-left-color:var(--orange)}
.ctx b{color:var(--ink); font-weight:500}
.ctx code{background:rgba(11,32,39,.07); padding:1px 5px; border-radius:4px; font-size:12.5px;
          font-family:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,monospace; word-break:break-all}

/* bediening */
.ctrl{margin:13px 0 0 36px; display:flex; flex-direction:column; gap:9px; align-items:stretch}
.seg{display:flex; flex-wrap:wrap; gap:6px}
.opt{font:inherit; font-size:13px; font-weight:400; padding:7px 13px; border-radius:99px; cursor:pointer;
     border:1px solid var(--line); background:var(--white); color:var(--muted); transition:all .12s ease}
.opt:hover{border-color:var(--steel); color:var(--ink)}
.opt[aria-pressed="true"]{color:#fff; border-color:transparent; font-weight:500}
.opt[data-v="gedaan"][aria-pressed="true"]{background:#2f7d5f}
.opt[data-v="bezig"][aria-pressed="true"]{background:var(--steel)}
.opt[data-v="open"][aria-pressed="true"]{background:var(--orange-deep)}
.opt[data-v="vervalt"][aria-pressed="true"]{background:#7b8489}
.note{width:100%; min-width:0; font:inherit; font-size:14px; line-height:1.5; padding:8px 11px;
      border:1px solid var(--line); border-radius:8px; background:var(--white); color:var(--ink);
      resize:vertical; overflow:auto; min-height:74px; max-height:340px; display:block}
.note:focus{outline:2px solid var(--steel); outline-offset:-1px; border-color:transparent}
.note::placeholder{color:#9aa5a9}

/* keuzevraag A t/m E */
.item.kies .bullet{background:var(--steel)}
.opties{flex-direction:column; gap:6px}
.kop-optie{display:flex; align-items:flex-start; gap:11px; width:100%; text-align:left;
  border-radius:9px; padding:10px 13px; font-size:14px; line-height:1.45}
.kop-optie .letter{flex:0 0 auto; font-family:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,monospace;
  font-size:12px; font-weight:600; color:#35606f}
/* basis 0, niet auto: anders wrapt de tekst onder de letter zodra de regel krap wordt */
.kop-optie .otxt{flex:1 1 0; min-width:0}
.kop-optie .advies-l{flex:0 0 auto; margin-left:auto; font-size:11px; letter-spacing:.08em;
  text-transform:uppercase; color:var(--orange-deep); font-weight:600}
.kop-optie[aria-pressed="true"]{background:var(--navy); color:#fff}
.kop-optie[aria-pressed="true"] .letter{color:var(--cream)}
.kop-optie[aria-pressed="true"] .advies-l{color:var(--cream)}

/* document ter beoordeling, voluit op de pagina */
.docblok{margin:0 22px 4px; padding:16px 18px; background:var(--paper); border:1px solid var(--line);
  border-radius:10px}
.dkop{display:block; font-size:11.5px; letter-spacing:.14em; text-transform:uppercase;
  color:var(--orange-deep); font-weight:600; margin-bottom:9px}
.dtekst{white-space:pre-wrap; font-size:14.5px; line-height:1.62; color:#3d4a4f; user-select:all}
.dtekst b{color:var(--ink); font-weight:500}

/* tabel, o.a. de aannames */
.tblwrap{margin:0 22px 4px; overflow-x:auto}
.tbl{width:100%; border-collapse:collapse; font-size:14px; min-width:340px}
.tbl th{text-align:left; font-size:11.5px; letter-spacing:.08em; text-transform:uppercase;
  color:var(--muted); font-weight:600; padding:9px 12px; background:#f4f5f2; border-bottom:1px solid var(--line)}
.tbl td{padding:11px 12px; border-bottom:1px solid var(--line); color:var(--muted); vertical-align:top}
.tbl tr:last-child td{border-bottom:0}
.tbl td:first-child{color:var(--ink); font-weight:500; width:34%}
.tbl code{background:rgba(11,32,39,.07); padding:1px 5px; border-radius:4px; font-size:12.5px;
  font-family:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,monospace}

/* sectiebreed notitieveld */
.secnote-wrap{padding:16px 22px 20px; border-top:1px solid var(--line); background:#fcfcfa}
.meet > .secnote-wrap:first-of-type{border-top:0}
.snkop{display:block; font-size:11.5px; letter-spacing:.08em; text-transform:uppercase;
  color:var(--muted); font-weight:600; margin-bottom:8px}
.secnote{min-height:56px}

/* kruisverwijzingen naar andere lopende pagina's */
.kruis{display:flex; flex-wrap:wrap; gap:8px; margin:16px 0 0}
.kruis a{font-size:13px; text-decoration:none; color:var(--muted); background:var(--white);
  border:1px solid var(--line); border-radius:99px; padding:6px 13px; white-space:nowrap}
.kruis a:hover{border-color:var(--steel); color:var(--ink)}

/* zelf toevoegen */
.add{background:var(--white); border:1px solid var(--line); border-radius:14px; padding:20px 22px; margin:0 0 30px}
.add h2{margin:0 0 4px; font-size:20px; font-weight:600}
.add .sub{margin:0 0 14px; font-size:14px; color:var(--muted); max-width:62ch}
.addrow{display:flex; gap:8px; flex-wrap:wrap}
.addrow input{flex:1 1 260px; min-width:0; font:inherit; font-size:15px; padding:10px 12px;
  border:1px solid var(--line); border-radius:9px; background:var(--paper); color:var(--ink)}
.addrow input:focus{outline:2px solid var(--steel); outline-offset:-1px; border-color:transparent}
.addbtn{font:inherit; font-size:14px; font-weight:500; padding:10px 18px; border-radius:9px; cursor:pointer;
  border:1px solid var(--orange-deep); background:var(--orange-deep); color:#fff}
.addbtn:hover{background:var(--orange)}
.eigen{list-style:none; margin:14px 0 0; padding:0}
.eigen:empty{margin:0}
.eigen li{display:flex; gap:10px; align-items:flex-start; padding:11px 0; border-top:1px solid var(--line)}
.eigen .etxt{flex:1 1 auto; min-width:0; font-size:15px; line-height:1.45; word-break:break-word}
.eigen .del{flex:0 0 auto; font:inherit; font-size:13px; padding:4px 10px; border-radius:99px; cursor:pointer;
  border:1px solid var(--line); background:var(--white); color:var(--muted)}
.eigen .del:hover{border-color:var(--orange-deep); color:var(--orange-deep)}
.eigen .mark{flex:0 0 8px; height:8px; border-radius:50%; background:var(--orange); margin-top:8px}

/* vragen */
.qs{background:var(--navy); color:#fff; border-radius:14px; padding:22px; margin:0 0 30px}
.qs h2{margin:0 0 6px; font-size:20px; font-weight:600}
.qs .sub{margin:0 0 18px; font-size:14px; color:#b9c6cb; max-width:60ch}
.qs ol{margin:0; padding:0 0 0 20px}
.qs li{margin:0 0 18px}
.qs li:last-child{margin-bottom:0}
.qt{margin:0 0 3px; font-weight:500; font-size:15.5px}
.qd{margin:0 0 9px; font-size:14px; color:#b9c6cb}
.qnote{background:rgba(255,255,255,.07); border-color:rgba(255,255,255,.22); color:#fff; min-height:86px}
.qnote::placeholder{color:#8fa3aa}
.qnote:focus{outline-color:var(--cream)}

/* antwoorden als tekst, terugval als de clipboard-API dichtzit */
.uitvoer{background:var(--white); border:1px solid var(--line); border-radius:14px;
  padding:20px 22px; margin:0 0 30px}
.uitvoer h2{margin:0 0 4px; font-size:20px; font-weight:600}
.uitvoer .sub{margin:0 0 14px; font-size:14px; color:var(--muted); max-width:62ch}
.uitvoertekst{width:100%; font-family:'JetBrains Mono',ui-monospace,SFMono-Regular,Menlo,monospace;
  font-size:13px; line-height:1.55; padding:12px 14px; border:1px solid var(--line);
  border-radius:9px; background:var(--paper); color:var(--ink); resize:vertical;
  -webkit-user-select:all; user-select:all}

/* voet */
.foot{position:fixed; left:0; right:0; bottom:0; background:var(--white); border-top:1px solid var(--line);
      padding:12px 20px; display:flex; gap:10px; justify-content:center; align-items:center; flex-wrap:wrap;
      box-shadow:0 -3px 16px rgba(11,32,39,.07); z-index:30}
.btn{font:inherit; font-size:14px; font-weight:500; padding:11px 18px; border-radius:9px; cursor:pointer; border:1px solid var(--navy);
     background:var(--navy); color:#fff; transition:all .12s ease}
.btn:hover{background:#16323c}
.btn.sec{background:var(--white); color:var(--navy)}
.btn.sec:hover{background:var(--cream)}
.saved{font-size:13px; color:var(--muted); flex-basis:100%; text-align:center; margin:0}
@media (max-width:520px){
  .wrap{padding:20px 15px 200px}
  .ctrl{margin-left:0}
  .opt{padding:8px 12px}
  .docblok,.tblwrap{margin-left:15px; margin-right:15px}
  /* Drie kolommen proza passen niet op 375px. Zijwaarts scrollen verbergt de laatste kolom
     zonder dat je het ziet, dus stapelen we elke rij tot een blok met de kop als label. */
  .tblwrap{overflow-x:visible}
  .tbl{min-width:0}
  .tbl thead{position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0 0 0 0); white-space:nowrap}
  .tbl tr{display:block; padding:14px 0; border-bottom:1px solid var(--line)}
  .tbl tr:last-child{border-bottom:0}
  .tbl td{display:block; padding:0 0 10px; border-bottom:0; width:auto}
  .tbl td:last-child{padding-bottom:0}
  .tbl td:first-child{width:auto; font-size:15px}
  .tbl td[data-label]:not(:first-child)::before{
    content:attr(data-label); display:block; font-size:10.5px; letter-spacing:.08em;
    text-transform:uppercase; color:var(--orange-deep); font-weight:600; margin:0 0 3px}
  .kop-optie .advies-l{margin-left:0; flex-basis:100%; padding-left:23px}
  .kop-optie{flex-wrap:wrap}
  .foot{padding:9px 12px; gap:7px}
  .btn{font-size:13px; padding:10px 12px; flex:1 1 0; min-width:0}
  #copy{flex:1 1 100%}
  .saved{font-size:11.5px; line-height:1.35}
}
@media print{.bar,.foot{display:none} .meet{break-inside:avoid}}
</style>

<div class="wrap">

  <div class="top">
    <p class="eyebrow">__EYEBROW__</p>
    <h1>__KOP__</h1>
    <p class="lede">__LEDE__</p>
    __NAV__
  </div>

  <div class="bar">
    <div class="track"><div class="fill" id="fill"></div></div>
    <p class="count"><b id="done">0</b> van <b>__TOTAL__</b> beantwoord</p>
  </div>

  __SECTIES__

  <section class="add">
    <h2>Zelf toevoegen</h2>
    <p class="sub">Wat ik niet heb kunnen zien. Typ het en druk op Enter, het gaat mee in dezelfde kopie of download als de rest.</p>
    <div class="addrow">
      <input type="text" id="addinput" placeholder="Bijvoorbeeld: Harun nabellen over de DNS" autocomplete="off">
      <button type="button" class="addbtn" id="addbtn">Toevoegen</button>
    </div>
    <ul class="eigen" id="eigen"></ul>
  </section>

  __VRAGENBLOK__

  <section class="uitvoer" id="uitvoerblok" hidden>
    <h2>Je antwoorden als tekst</h2>
    <p class="sub">Werkt de kopieerknop niet (dat gebeurt op een telefoon en in een
    ingesloten pagina), houd dan dit veld ingedrukt, kies Alles selecteren en kopieer.</p>
    <textarea class="uitvoertekst" id="uitvoertekst" rows="12" readonly></textarea>
  </section>

</div>

<div class="foot">
  <button class="btn" id="copy">Kopieer alles voor Claude</button>
  <button class="btn sec" id="show">Toon als tekst</button>
  <button class="btn sec" id="dl">Download</button>
  <button class="btn sec" id="clr">Wissen</button>
  <p class="saved" id="status">Je antwoorden worden automatisch bewaard in deze browser.</p>
</div>

<script>
(function(){
  var KEY='__STORAGE__';
  var state=JSON.parse(localStorage.getItem(KEY)||'{}');
  var items=[].slice.call(document.querySelectorAll('.item'));
  var notes=[].slice.call(document.querySelectorAll('.note'));

  function grow(t){
    // Leeg veld: geen inline hoogte, dan bepaalt rows/CSS het en kan er niets vastlopen.
    if(!t.value){ t.style.height=''; return; }
    // Breedte 0 betekent dat de layout nog niet staat; meten levert dan onzin op.
    if(t.getBoundingClientRect().width < 40){ t.style.height=''; return; }
    t.style.height='auto';
    t.style.height = Math.min(t.scrollHeight, 340)+'px';
  }
  function growAll(){ document.querySelectorAll('.note').forEach(grow); }
  function save(){ localStorage.setItem(KEY, JSON.stringify(state)); tally(); }
  // Beantwoord = een status/keuze OF een ingevulde opmerking. Wie een punt uitschrijft in het
  // notitieveld heeft het beantwoord, ook zonder op een knop te drukken.
  function beantwoord(key){
    var s=state[key];
    return !!(s && (s.v || (s.n||'').trim()));
  }
  function tally(){
    var n=items.filter(function(li){ return beantwoord(li.dataset.key); }).length;
    document.getElementById('done').textContent=n;
    document.getElementById('fill').style.width=(items.length? n/items.length*100:0)+'%';
  }

  items.forEach(function(li){
    var k=li.dataset.key, st=state[k]||{};
    li.querySelectorAll('.opt').forEach(function(b){
      b.setAttribute('aria-pressed', String(st.v===b.dataset.v));
      b.addEventListener('click', function(){
        var cur=(state[k]||{}).v;
        state[k]=state[k]||{};
        state[k].v = (cur===b.dataset.v) ? '' : b.dataset.v;
        li.querySelectorAll('.opt').forEach(function(x){
          x.setAttribute('aria-pressed', String(state[k].v===x.dataset.v));
        });
        save();
      });
    });
    var ta=li.querySelector('.note');
    if(st.n){ ta.value=st.n; }
    grow(ta);
    ta.addEventListener('input', function(){
      state[k]=state[k]||{}; state[k].n=ta.value; grow(ta); save();
    });
  });

  document.querySelectorAll('.qnote, .secnote').forEach(function(ta){
    var k=ta.dataset.key;
    if(state[k] && state[k].n){ ta.value=state[k].n; }
    grow(ta);
    ta.addEventListener('input', function(){
      state[k]=state[k]||{}; state[k].n=ta.value; grow(ta); save();
    });
  });

  // Eigen punten. Aparte sleutel in dezelfde state, zodat ze meegaan in kopie en download.
  var lijst=document.getElementById('eigen');
  var invoer=document.getElementById('addinput');
  function eigen(){ return state.__eigen || (state.__eigen=[]); }
  function toonEigen(){
    lijst.innerHTML='';
    eigen().forEach(function(tekst, i){
      var li=document.createElement('li');
      var mark=document.createElement('span'); mark.className='mark';
      var sp=document.createElement('span'); sp.className='etxt'; sp.textContent=tekst;
      var del=document.createElement('button');
      del.type='button'; del.className='del'; del.textContent='Weg';
      del.setAttribute('aria-label','Verwijder: '+tekst);
      del.addEventListener('click', function(){ eigen().splice(i,1); save(); toonEigen(); });
      li.appendChild(mark); li.appendChild(sp); li.appendChild(del);
      lijst.appendChild(li);
    });
  }
  function voegToe(){
    var v=invoer.value.trim();
    if(!v) return;
    eigen().push(v); invoer.value=''; save(); toonEigen();
    flash('Toegevoegd. Staat onderaan bij je eigen punten.');
  }
  document.getElementById('addbtn').addEventListener('click', voegToe);
  invoer.addEventListener('keydown', function(e){
    if(e.key==='Enter'){ e.preventDefault(); voegToe(); }
  });
  toonEigen();

  var LABEL={gedaan:'GEDAAN',bezig:'MEE BEZIG',open:'NOG NIET',vervalt:'VERVALT'};
  var overgeslagen=0;
  function build(){
    overgeslagen=0;
    var out=['# __KOPIEKOP__','','Bron: __BRON__',''];
    document.querySelectorAll('.meet').forEach(function(sec){
      // Regels eerst verzamelen: een sectie waar niets is ingevuld hoort helemaal
      // weg te blijven, niet als lege kop in de kopie te staan.
      var regels=[];
      sec.querySelectorAll('.item').forEach(function(li){
        var s=state[li.dataset.key]||{};
        if(!s.v && !(s.n||'').trim()){ overgeslagen++; return; }
        if(li.classList.contains('kies')){
          var b=s.v ? li.querySelector('.opt[data-v="'+s.v+'"]') : null;
          regels.push('- '+li.querySelector('.ttl').textContent.trim());
          regels.push('      keuze: '+(s.v ? s.v+' \\u2014 '+(b?b.dataset.label:'') : 'geen keuze'));
        } else {
          regels.push('- ['+(LABEL[s.v]||'GEEN STATUS')+'] '+li.querySelector('.ttl').textContent.trim());
        }
        if((s.n||'').trim()) regels.push('      opmerking: '+s.n.trim());
      });
      var sn=sec.querySelector('.secnote');
      if(sn){
        var sv=((state[sn.dataset.key]||{}).n||'').trim();
        if(sv) regels.push('- opmerking bij '+sn.dataset.titel+': '+sv);
      }
      if(!regels.length) return;
      var m=sec.querySelector('.meta');
      var suffix = m ? ' ('+m.textContent.split('\\u00b7')[0].trim()+')' : '';
      out.push('## '+sec.querySelector('h2').textContent.trim()+suffix,'');
      out.push.apply(out, regels);
      out.push('');
    });
    var qs=[];
    document.querySelectorAll('.qs li').forEach(function(li){
      var ta=li.querySelector('.qnote'), s=state[ta.dataset.key]||{};
      if((s.n||'').trim()) qs.push('- '+li.querySelector('.qt').textContent.trim()+'\\n      '+s.n.trim());
    });
    if(qs.length){ out.push('## Antwoorden op de open vragen','', qs.join('\\n'), ''); }
    if(eigen().length){
      out.push('## Zelf toegevoegd','');
      eigen().forEach(function(t){ out.push('- '+t); });
      out.push('');
    }
    return out.join('\\n');
  }

  function flash(msg){
    var s=document.getElementById('status'), old=s.textContent;
    s.textContent=msg;
    setTimeout(function(){ s.textContent=old; }, 2600);
  }

  // Melden hoeveel er is overgeslagen, anders denk je klaar te zijn terwijl je dat niet bent.
  function klaarmelding(){
    return overgeslagen
      ? 'Gekopieerd \\u2014 ' + overgeslagen + (overgeslagen===1 ? ' punt' : ' punten') + ' nog niet ingevuld.'
      : 'Gekopieerd, alles ingevuld. Plak het in Claude en ik verwerk het.';
  }

  // Terugval: in een ingesloten pagina en op een telefoon weigert de clipboard-API
  // vaak stil. Dan zetten we de tekst zichtbaar neer zodat hij met de hand mee kan.
  function toonTekst(txt, melding){
    var blok=document.getElementById('uitvoerblok');
    var veld=document.getElementById('uitvoertekst');
    veld.value = txt || build();
    blok.hidden=false;
    blok.scrollIntoView({behavior:'smooth', block:'start'});
    try{ veld.focus(); veld.setSelectionRange(0, veld.value.length); }catch(e){}
    if(melding) flash(melding);
  }

  document.getElementById('show').addEventListener('click', function(){
    toonTekst(null, 'Hieronder staat je tekst, houd hem ingedrukt om te kopieren.');
  });

  document.getElementById('copy').addEventListener('click', function(){
    var txt=build();
    var poging = (navigator.clipboard && navigator.clipboard.writeText)
      ? navigator.clipboard.writeText(txt)
      : Promise.reject();
    poging.then(function(){
      flash(klaarmelding());
    }, function(){
      var t=document.createElement('textarea');
      t.value=txt; document.body.appendChild(t); t.select();
      var gelukt=false;
      try{ gelukt=document.execCommand('copy'); }catch(e){}
      document.body.removeChild(t);
      if(gelukt){ flash(klaarmelding()); }
      else { toonTekst(txt, 'Kopieren mag hier niet, pak de tekst hieronder.'); }
    });
  });

  document.getElementById('dl').addEventListener('click', function(){
    var b=new Blob([build()],{type:'text/markdown'});
    var a=document.createElement('a');
    a.href=URL.createObjectURL(b);
    a.download='__DOWNLOAD__';
    a.click(); URL.revokeObjectURL(a.href);
    flash('Opgeslagen in je Downloads.');
  });

  document.getElementById('clr').addEventListener('click', function(){
    if(!confirm('Alle antwoorden op deze pagina wissen?')) return;
    state={}; localStorage.removeItem(KEY); location.reload();
  });

  tally();
  growAll();
  window.addEventListener('load', growAll);
  var rt; window.addEventListener('resize', function(){ clearTimeout(rt); rt=setTimeout(growAll,120); });
})();
</script>"""


romp = (TITEL_ALLEEN + DOC) if ARTEFACT else (SCHIL_OPEN + DOC + SCHIL_SLUIT)

out = (romp.replace("__FAV__", FAV)
          .replace("__SECTIES__", "".join(secties))
          .replace("__VRAGENBLOK__", vragenblok)
          .replace("__EYEBROW__", EYEBROW)
          .replace("__NAV__", nav_html)
          .replace("__KOPIEKOP__", KOPIE_KOP)
          .replace("__TABTITEL__", html.escape(DATA.get("tabTitel") or (KOP + " " + DATUM_LABEL).strip()))
          .replace("__KOP__", html.escape(KOP))
          .replace("__LEDE__", LEDE)
          .replace("__STORAGE__", STORAGE)
          .replace("__DOWNLOAD__", BESTANDSNAAM)
          # Een artefact opent op de telefoon; het lokale pad zegt daar niets.
          .replace("__BRON__", DATA.get("bron")
                   or (pathlib.Path(ARGS[1]).name if ARTEFACT else ARGS[1]))
          .replace("__TOTAL__", str(total)))

p = pathlib.Path(ARGS[1])
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(out)
modus = "artefact (zonder documentschil)" if ARTEFACT else "losse pagina"
print(f"geschreven: {p} | {len(out)} bytes | {total} actiepunten | "
      f"{len(SECTIES)} secties | {modus}")

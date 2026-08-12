---
name: eind-artefact
description: Sluit een sessie af met één invulpagina in plaats van een lap tekst in de chat — wat er gedaan is, wat er open staat, keuzevragen met A t/m E en een advies, en de aannames die ik zelf heb ingevuld. Gebruik wanneer een run meer dan twee open vragen oplevert of een besluit dat de gebruiker moet nemen, en bij "sluit deze sessie af", "maak er een pagina van", "/eind-artefact", "zet je vragen op een pagina".
---

# Eind-artefact

De chat is een werkbank, geen opleverkanaal. Wat een hand, klik of besluit van de
gebruiker nodig heeft gaat naar één pagina die hij in één keer doorloopt en in één keer
terugplakt. Daarna kan ik weer lang door zonder hem.

## Wanneer

Vuur bij **meer dan twee open vragen, of één besluit dat de gebruiker moet nemen**.
Zonder open vraag heeft hij geen invulpagina nodig, dan is een korte samenvatting in de
chat beter en sneller.

Niet vuren bij: een losse vraag, een one-liner, verkenning zonder uitkomst, of werk dat
volledig reversibel was en geen besluit openliet.

Draaien er meerdere pagina's op één dag, geef elke pagina dan een eigen `storageKey` —
antwoorden staan per sleutel in de browser, dus dezelfde sleutel wist de eerdere
antwoorden.

## Wat er altijd op staat

1. **Wat er gedaan is** — feitelijk, met bestandsnamen en aantallen.
2. **Wat er open staat** — inclusief wat niet af is gekomen, en waarom.
3. **Elke vraag die ik heb** — met een keuze A t/m E en mijn advies erbij, plus een
   invulveld.
4. **Aannames, zwijgen is akkoord** — een tabel met wat ik zelf heb ingevuld, **het
   controlepunt waaraan je ziet dat het mis is**, en wat terugdraaien kost. Zie
   hieronder; dit is de ontsnapping voor alles wat geen vraag hoeft te zijn.
5. **Links naar andere lopende pagina's**, bovenin, via `nav`.

## Vragen filteren

Zet een vraag alleen op de pagina als het antwoord verandert wát ik bouw. Kan ik het
redelijk zelf beslissen: doe dat, en zet het onder de aannames. Vier scherpe vragen
leveren meer op dan zeventien.

**Toets eerst of de vraag nog openstaat.** Een punt dat uit een oudere notitie, een
takenlijst of een eerdere sessie komt, is geschreven op een moment dat het klopte — niet
noodzakelijk nu. Vraagt het punt om een code-wijziging, lees dan de code en `git log`
vóór je het voorlegt; gaat het over een externe stand (een instelling in een dashboard,
een factuurstatus, een verstuurd bericht), lees dan de bron. Een rij op een lijst is geen
bewijs dat iets nog moet gebeuren, en een vraag over voltooid werk kost de gebruiker
evenveel tijd als een echte.

Keuzes krijgen maximaal vijf opties (A t/m E) en **altijd** een `advies` op de aanbevolen
optie, zodat hij vaak alleen "eens" hoeft te zeggen. De letters zijn er zodat hij kan
antwoorden met "A, C, en bij D de tweede" zonder de vraag over te tikken.

## Aannames krijgen een controlepunt

Drie kolommen, in deze volgorde: **wat ik aannam**, **waaraan je ziet dat het mis is**,
**wat terugdraaien kost**. De middelste is de belangrijkste en wordt er het vaakst
weggelaten.

Een aanname zonder controlepunt vraagt de gebruiker om af te gaan op mijn oordeel. Mét
controlepunt kan hij in één blik zelf toetsen of het klopt, en merkt het systeem het
later ook als niemand kijkt.

**Een controlepunt is waarneembaar en weerlegbaar.** Het noemt een plek, een getal of een
gebeurtenis:

| Wel | Niet |
|---|---|
| "De klant reageert met 'ik heb niks ontvangen' — dan ging de mail naar het verkeerde adres." | "Als het niet klopt hoor ik het wel." |
| "Er staat over twee weken nog steeds €0,00 spend in het advertentieaccount." | "Mogelijk werkt dit niet." |
| "De volgende belronde meldt hem opnieuw als ongebeld." | "Controleer of dit juist is." |
| "`git log` toont geen commit op dat bestand vóór morgen." | "Dit zou fout kunnen zijn." |

Bij een **onomkeerbare** aanname (een verstuurde mail, een bericht dat je niet kunt
terugtrekken) is het controlepunt juist belangrijker, niet minder: terugdraaien kan niet,
dus vroeg weten is het enige wat overblijft. Zeg dan expliciet **"niet terug te draaien"**
in de derde kolom in plaats van een teruggeef-instructie te verzinnen.

Zit er geen zinnig controlepunt op, dan is het waarschijnlijk geen aanname maar een
besluit — zet het dan als keuzevraag hierboven, niet in de tabel.

## Harde regels

- **Moet de gebruiker een document beoordelen, dan staat dat document ín de pagina.**
  Voluit, via `doc`. Een mail die hij accordeert, een tekst die onder zijn naam de deur
  uitgaat: inline. Niet als pad naar een bestand dat hij elders moet openen, want dan kan
  hij de vraag niet beantwoorden zonder de pagina te verlaten.
- **Onder elke sectie een notitieveld** (`notitie`), ook waar ik geen vraag heb. Er mag
  nergens een plek zijn waar hij wel iets kwijt wil en niet kan.
- **Verzin geen cijfers.** Een streepje met "nog niet gemeten" is beter dan een plausibel
  getal. Meet het, of laat het leeg.
- **Zet er alleen op wat van hem is.** Wat ik zelf heb afgehandeld hoort in de
  chatsamenvatting, niet op de pagina; anders wordt het een verslag in plaats van een
  vraag.
- **Bekijk de pagina voor je hem oplevert.** CSS die stil faalt zie je nergens anders.

## Bouwen

Schrijf de JSON volgens [`references/paginaschema.md`](references/paginaschema.md) en
draai:

```bash
python3 .claude/scripts/build-page.py \
  sessies/<datum>-<slug>.json \
  sessies/<datum>-<slug>.html
```

Het script bevat de opmaak (licht thema), de JSON bevat de inhoud. Rebranden is de tokens
in `:root` aanpassen, niet de pagina.

Sluit af met `open <absoluut pad>` zodat de pagina in zijn browser staat — een pad noemen
is niet genoeg. Het chatbericht eronder is kort: waar het over gaat en wat je van hem
nodig hebt. Nooit de inhoud van de pagina herhalen.

## Op zijn telefoon (alleen op verzoek)

Het lokale bestand is vanaf een telefoon niet te bereiken. Vraagt hij er expliciet om
("zet hem op mijn telefoon", "publiceer als artefact", "ik wil hem mobiel zien"),
publiceer de pagina dan als **privé Artifact**. Nooit uit jezelf: publiceren is
onomkeerbaar, ook als de pagina privé begint.

```bash
python3 .claude/scripts/build-page.py \
  sessies/<datum>-<slug>.json \
  sessies/<datum>-<slug>-artefact.html --artefact
```

`--artefact` laat de documentschil weg (geen doctype, `html`, `head` of `body`), want de
publicatie plakt die er zelf om en een tweede schil breekt de pagina. Publiceer daarna met
`Artifact({ file_path, favicon, description, title })`. Het favicon gaat als emoji mee in
die call, niet als `<link rel="icon">`.

Twee dingen om te weten:

- **De kopieerknop kan in een ingesloten pagina geweigerd worden.** Daarom staat er een
  knop **Toon als tekst** die de antwoorden in een veld zet dat hij met de hand kan
  kopiëren, en valt de kopieerknop daar zelf op terug. Noem die knop in je bericht als je
  een artefact oplevert.
- **Antwoorden staan per URL.** Vult hij eerst de lokale pagina in en publiceer je daarna,
  dan begint het artefact leeg. Publiceer dus vóór hij begint, of accepteer dat hij één
  van de twee gebruikt.

## Outputs

- `sessies/<datum>-<slug>.json` — de inhoud, herbouwbaar.
- `sessies/<datum>-<slug>.html` — de pagina die hij invult.
- `…-artefact.html` — alleen wanneer hij om de mobiele versie vroeg.

## Antwoorden verwerken

Hij kopieert of downloadt zijn antwoorden en plakt ze terug. Verwerk ze aan het begin van
de volgende run:

- Een keuze (`keuze: B — …`) voer je uit zoals gekozen.
- `NOG NIET` of `MEE BEZIG` met een datum, naam of bedrag eraan wordt een rij op de
  takenlijst met een datum erbij, niet een losse gedachte in de chat.
- `VERVALT` laat je vallen.
- Punten onder `## Zelf toegevoegd` behandel je als nieuw werk, net als een antwoord.
- Het antwoordbestand gaat daarna naar een archiefmap, niet de prullenbak: het is de
  vastlegging van wat hij besloot.

## Verificatie

- De pagina bouwt zonder fout en het aantal secties en items klopt met de JSON.
- Bekeken op **375 én 1280 px**, geen horizontale scroll.
- Eén keuze aangeklikt, pagina herladen, antwoord staat er nog (localStorage werkt).
- De kopieerknop levert de gekozen letters mét optietekst, en meldt hoeveel punten nog
  open staan.
- `storageKey` is uniek; geen andere pagina van vandaag gebruikt dezelfde.
- Bij `--artefact`: het bestand bevat geen `<!doctype>`, `html`, `head` of `body`, wél een
  `<title>`.

## Red-gate

De pagina is lokaal en verlaat de machine niet. Naar buiten brengen is onomkeerbaar en
gaat per keer langs de gebruiker: een privé Artifact alleen wanneer hij erom vraagt, een
publieke URL of een mail alleen na expliciete go. Zet nooit secrets, `.env`-waarden of
tokens in een `doc`-blok — een pagina die je later publiceert neemt ze mee.

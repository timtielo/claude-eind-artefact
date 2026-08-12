# Eind-artefact

Een skill voor [Claude Code](https://claude.com/claude-code) die een werksessie afsluit met
**één invulpagina** in plaats van een lap tekst in de chat.

Het probleem: aan het eind van een lange sessie krijg je een samenvatting van twintig regels,
met daarin verstopt vier dingen die jouw beslissing nodig hebben. Die scroll je weg, of je
beantwoordt er twee van. De volgende sessie begint met dezelfde vragen.

De pagina draait dat om. Claude zet er alleen op wat van jou is:

- **wat er gedaan is**, feitelijk, met bestandsnamen en aantallen
- **wat er open staat**, inclusief wat niet af kwam en waarom
- **elke vraag als keuze A t/m E met een advies erbij**, zodat je meestal alleen "eens" hoeft
  te klikken
- **de aannames die Claude zelf invulde**, elk met het controlepunt waaraan je ziet dat het
  mis is en wat terugdraaien kost. Zwijgen is akkoord

Je klikt de pagina door, drukt op **Kopieer antwoorden**, plakt dat blok terug in de chat, en
Claude gaat verder. Antwoorden staan in je browser (localStorage), dus je kunt de pagina
sluiten en later afmaken.

## Eerst kijken

```bash
git clone https://github.com/timtielo/claude-eind-artefact.git
open claude-eind-artefact/voorbeeld/voorbeeld.html
```

Dat is een ingevulde voorbeeldpagina met verzonnen inhoud. Klik wat aan, druk op **Kopieer
antwoorden** en kijk wat er op je klembord staat. Dan weet je binnen tien seconden of dit
iets voor je is.

## Installeren

Vanuit de map van je eigen project:

```bash
mkdir -p .claude/skills .claude/scripts sessies
cp -r /pad/naar/claude-eind-artefact/.claude/skills/eind-artefact .claude/skills/
cp /pad/naar/claude-eind-artefact/.claude/scripts/build-page.py .claude/scripts/
```

Vereisten: `python3` en Claude Code. Geen pip-packages, geen internet. De pagina is één
HTML-bestand zonder externe verzoeken, dus wat erop staat blijft op je machine.

## Gebruiken

Zeg tegen Claude: **"sluit deze sessie af"** of `/eind-artefact`. Hij schrijft de JSON, draait
het script en opent de pagina in je browser.

Met de hand kan ook:

```bash
python3 .claude/scripts/build-page.py sessies/2026-08-12-demo.json sessies/2026-08-12-demo.html
open sessies/2026-08-12-demo.html
```

## Wat er in zit

| Bestand | Wat het is |
|---|---|
| [`.claude/skills/eind-artefact/SKILL.md`](.claude/skills/eind-artefact/SKILL.md) | de skill: wanneer vuren, wat er op de pagina hoort, hoe vragen te filteren, wanneer iets een aanname is in plaats van een vraag |
| [`.claude/skills/eind-artefact/references/paginaschema.md`](.claude/skills/eind-artefact/references/paginaschema.md) | het JSON-schema, veld voor veld, met de regels eromheen |
| [`.claude/scripts/build-page.py`](.claude/scripts/build-page.py) | bouwt de JSON naar HTML. Bevat de opmaak; de JSON bevat de inhoud |
| [`voorbeeld/`](voorbeeld/) | een gebouwde voorbeeldpagina plus de JSON ernaast |

## Twee dingen die het verschil maken

**Aannames krijgen een controlepunt.** Drie kolommen: wat Claude aannam, *waaraan je ziet dat
het mis is*, en wat terugdraaien kost. Die middelste is het punt. Een aanname zonder
controlepunt vraagt je om af te gaan op zijn oordeel; mét controlepunt toets je het in één
blik zelf. Bij iets onomkeerbaars staat er letterlijk "niet terug te draaien", want dan is
vroeg opmerken het enige wat je hebt.

**Vragen worden gefilterd.** Alleen wat écht verandert wát er gebouwd wordt komt op de pagina.
De rest beslist Claude zelf en landt in de aannametabel. Vier scherpe vragen leveren meer op
dan zeventien beleefde.

## Aanpassen

- **Kleuren:** de tokens in `:root` bovenin `build-page.py` (zoek op `--navy`). Dat is de hele
  huisstijl; de rest van de pagina gebruikt die variabelen.
- **Favicon:** het veld `favicon` in de JSON, als data-URI. Weglaten mag.
- **Waar de pagina's landen:** in de skill staat `sessies/`. Vervang dat pad in `SKILL.md` als
  je ze ergens anders wil; het script schrijft overal.

Het thema is licht en de pagina is getest op 375 en 1280 px zonder horizontale scroll. Bouw je
hem om, check dat dan opnieuw.

## Verwachtingen

Dit komt uit mijn eigen setup en is geen product. Het werkt hier goed, en misschien bij jou
ook. Ik houd het bij zolang ik het zelf gebruik, maar er is geen support en geen roadmap. Fork
'm gerust en maak 'm van jezelf.

## Licentie

MIT, zie [LICENSE](LICENSE).

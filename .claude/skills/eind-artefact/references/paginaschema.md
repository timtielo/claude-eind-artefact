# Paginaschema voor `.claude/scripts/build-page.py`

Het schema achter [`/eind-artefact`](../SKILL.md). Een sectie is wat je ervan maakt: een
gedaan-blok, een lijst open punten, een document ter beoordeling, een aannametabel. Het script
kent het onderscheid niet.

Het script bevat de opmaak, deze JSON bevat de inhoud. Alle tekstvelden met `_html` in de
beschrijving mogen HTML bevatten (`<b>`, `<i>`, `<br>`, `<code>`); de rest wordt geëscaped.

```jsonc
{
  "datumLabel": "· 12 augustus 2026",     // achter de <title>
  "tabTitel": "Sessie 12 augustus",       // optioneel; de <title> zelf.
                                          // Default is "<kop> <datumLabel>", en dat wordt in een
                                          // browsertab vaak afgekapt. Zet 'm kort bij een lange kop.
  "kop": "Wat er open staat na deze sessie",
  "lede": "…",                            // _html, de alinea onder de kop
  "eyebrow": "Eind-artefact &middot; sessie",  // optioneel, _html; default "Eind-artefact · sessie"
  "storageKey": "sessie-2026-08-12",      // uniek per pagina, anders delen twee pagina's hun antwoorden
  "downloadNaam": "antwoorden-2026-08-12.md",
  "kopieKop": "Antwoorden 12 augustus",   // optioneel, de H1 van de gekopieerde tekst
  "favicon": "data:image/png;base64,…",   // optioneel, je eigen logo; genegeerd met --artefact
  "bron": "sessie 12-08",                 // optioneel; de bronregel in de gekopieerde tekst,
                                          // default het uitvoerpad (of alleen de bestandsnaam
                                          // met --artefact, want een pad zegt niets op een telefoon)

  "nav": [                                // optioneel; pillen onder de lede
    { "tekst": "Vorige pagina", "url": "…" },            // externe url krijgt een pijl en target=_blank
    { "tekst": "Aannames", "url": "#aannames" }          // begint met # → interne sprong, geen pijl
  ],

  "secties": [
    {
      "id": "campagne-x",                 // kebab, uniek; wordt de sleutel per item
      "titel": "Campagne X",
      "meta": "di 12 augustus &middot; 3 wijzigingen …",  // optioneel, _html, subtitel onder de kop
      "url": "https://…",                    // optioneel; weglaten = geen link in de kop
      "linkTekst": "Bron openen",            // optioneel, default "Bron"
      "intro": "…",                       // optioneel, _html, wat hij moet weten vóór de lijst

      "doc": "Hoi …,\n\n…",                // optioneel, _html; document dat hij moet beoordelen,
                                          // voluit op de pagina. Regelafbrekingen blijven staan.
      "docKop": "Concept antwoord",           // optioneel, default "Ter beoordeling"

      "tabel": {                          // optioneel; o.a. het aannames-blok
        "kop": ["Wat ik aannam", "Waaraan je ziet dat het mis is", "Terugdraaien"],  // optioneel
        "rijen": [["Licht thema aangehouden",
                   "Een screenshot komt donker terug uit de review.",
                   "Vier tokens in <code>:root</code>."]]        // cellen zijn _html
      },

      "items": [                          // optioneel; een sectie mag ook alleen doc/tabel zijn
        {
          "t": "Netwerkcirkels uitwerken: 10 namen…",   // platte tekst, het punt zelf
          "ctx": "…",                     // _html of null; wat ik erover weet uit andere bronnen
          "zwaar": true,                  // optioneel; oranje accent, voor tegenspraak of tijdsdruk
          "placeholder": "…"              // optioneel; tekst in het notitieveld
        },
        {
          "t": "Wanneer moet de pagina vuren?",
          "soort": "kies",                // keuzevraag i.p.v. de vier statusknoppen
          "opties": [                     // maximaal 5, worden A t/m E; meer wordt afgekapt
            { "tekst": "Meer dan twee open vragen.", "advies": true },
            { "tekst": "Elke substantiële run." },
            "Alleen op verzoek."           // een string mag ook, dat is een optie zonder advies
          ]
        }
      ],

      "notitie": "Opmerkingen",           // optioneel; sectiebreed veld onderaan de sectie
      "notitiePlaceholder": "…"           // optioneel, default "Alleen als er iets niet klopt"
    }
  ],

  "vragenTitel": "Twee dingen die ik zelf niet kan uitzoeken",  // optioneel, telt zichzelf
  "vragenSub": "…",                       // optioneel, _html
  "vragen": [
    { "vraag": "Campagne X: afsluiten of doorbouwen?", "toelichting": "…" }  // toelichting is _html
  ]
}
```

## Twee soorten item

| `soort` | Bediening | Kopieert als |
|---|---|---|
| weggelaten (default) | Gedaan / Mee bezig / Nog niet / Vervalt | `- [GEDAAN] <punt>` |
| `"kies"` | opties A t/m E, één keuze, advies-label | `- <punt>` + `keuze: B — <optietekst>` |

Beide gebruiken hetzelfde knop- en opslagmechanisme, dus voortgangsteller, localStorage, kopie en
download werken voor allebei. Ze mogen in dezelfde sectie door elkaar staan.

## Vaste blokken die het script zelf toevoegt

- **"Zelf toevoegen"** staat op elke pagina, boven de vragen. Hij typt er een regel, drukt Enter,
  en het punt gaat mee in dezelfde kopie/download onder `## Zelf toegevoegd`. Niets in de JSON
  nodig. Verwerk die punten bij de volgende run net als `NOG NIET`-antwoorden: op de takenlijst
  met een datum als er een datum, naam of bedrag aan hangt.
- **Het vragenblok verdwijnt** als `vragen` leeg of afwezig is — geen leeg kader.
  Laat `vragenTitel` weg en de kop telt zichzelf ("Twee dingen die ik zelf niet kan uitzoeken");
  zet 'm alleen als je een andere formulering wil.
- **Secties zonder ingevuld antwoord vallen weg uit de kopie.** Een aannames- of documentsectie
  zonder opmerking levert geen lege kop op in de tekst die hij terugplakt.
- **De kopieerknop meldt wat nog open staat** ("Gekopieerd — 3 punten nog niet ingevuld"), zodat
  hij niet denkt dat hij klaar is als hij dat niet is.
- **Een ingevulde opmerking telt als antwoord**, ook zonder aangeklikte status of keuze — voor de
  voortgangsbalk, de teller én de kopieermelding, die alle drie dezelfde regel gebruiken. Wie een
  punt uitschrijft in plaats van een knop te kiezen heeft het beantwoord.
- **"Toon als tekst"** zet de antwoorden in een selecteerbaar veld. De kopieerknop valt hier zelf
  op terug wanneer de clipboard-API weigert, wat op een telefoon en in een ingesloten pagina
  (privé Artifact) gebeurt. Zonder die terugval is de pagina daar onbruikbaar.

## Twee uitvoermodi

| Commando | Levert |
|---|---|
| `build-page.py <json> <html>` | volledige pagina met doctype, `head` en favicon; voor lokaal openen |
| `build-page.py <json> <html> --artefact` | alleen `<title>` plus de inhoud, zonder documentschil; voor publicatie als privé Artifact, die haar eigen schil eromheen plakt |

Een tweede documentschil breekt de pagina, dus gebruik `--artefact` uitsluitend voor publicatie en
de gewone modus voor alles wat hij lokaal opent.

## Regels

- **`storageKey` moet uniek zijn per pagina.** Twee pagina's met dezelfde sleutel delen hun
  antwoorden in de browser, en dan overschrijft de nieuwe de oude.
- **`id` per sectie moet stabiel blijven** zolang je dezelfde pagina herbouwt. De sleutel per
  item is `<id>-<index>`; wijzigt de volgorde, dan verschuiven zijn al ingevulde antwoorden.
  Voeg nieuwe punten dus achteraan toe, verwijder er geen uit het midden.
- **Altijd een `advies` op één optie.** Zonder advies moet hij de hele afweging zelf maken, en dan
  had de vraag beter een aanname kunnen zijn.
- **Maximaal vijf opties.** Meer keuzes maken de vraag niet scherper; het script kapt af op vijf.
- **`zwaar` spaarzaam gebruiken.** Vier van de twintig is veel; alles markeren is niets markeren.
- **`url` mag weg.** Een sweep- of aannames-sectie heeft vaak geen bron om naar te linken; dan
  vervalt de link in de kop vanzelf.
- **`ctx` mag leeg (`null`).** Een punt waar je niets over weet is beter dan een punt met een
  bedachte context.
- `t` en de optieteksten worden geëscaped, dus geen HTML daarin. `ctx`, `intro`, `lede`, `doc`,
  `meta`, `eyebrow`, de tabelcellen en `toelichting` niet, dus daar geen ongecontroleerde invoer
  in plakken.

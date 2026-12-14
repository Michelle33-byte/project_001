# Oefenproject data-engineering

Een klein oefenproject waarin ik de keten van bron naar rapportage oefen in Databricks, volgens de Medallion-architectuur (Bronze, Silver, Gold), met een sterschema als eindresultaat en een Power BI-rapport erbovenop.

> **De data is volledig synthetisch (nep) en bevat geen persoonsgegevens.**

## Wat dit project laat zien
- Data ruw bewaren (Bronze) en opschonen, typeren en controleren (Silver)
- Een dimensioneel model (Kimball) bouwen voor rapportage (Gold)
- Datakwaliteitscontroles die het notebook stoppen als iets niet klopt
- Notebooks die opnieuw gedraaid kunnen worden zonder dubbele data
- Werken met Git en een duidelijke projectstructuur

## De keten
```
generate_data.py -> CSV -> Bronze -> Silver -> Gold -> Power BI
   (nepdata)               (ruw)    (schoon)  (sterschema) (rapport)
```

## De data
`generate_data.py` maakt 5.000 nep-afspraken (datum, locatie, type zorg, duur in minuten, medewerkercode). Er zitten bewust fouten in: lege en negatieve duren en 40 dubbele rijen, zodat de Silver-stap iets te doen heeft.

## Projectstructuur
```
project_001/
├─ generate_data.py     maakt de synthetische CSV
├─ data/                de CSV (klein, synthetisch)
├─ notebook/
│   ├─ 01_bronze.py     CSV inlezen, laadtijd en bron toevoegen, opslaan als Delta
│   ├─ 02_silver.py     typeren, ontdubbelen, controleren, afgekeurde rijen apart
│   └─ 03_gold.py       sterschema: 1 feitentabel en 4 dimensies
├─ docs/                screenshots
└─ README.md
```

## Het datamodel (Gold)
**Grain:** één rij in de feitentabel is één afspraak.

| Tabel | Inhoud |
|---|---|
| `gold_fact_afspraak` | afspraak_id, sleutels naar de dimensies, duur_minuten |
| `gold_dim_datum` | alle dagen van het jaar met jaar, kwartaal, maand, week, weekend |
| `gold_dim_locatie` | locaties met een surrogate key |
| `gold_dim_type_zorg` | soorten zorg met een surrogate key |
| `gold_dim_medewerker` | medewerkercodes met een surrogate key |

## Hoe draai je het?
1. Draai `python generate_data.py` (vereist pandas) om de CSV te maken.
2. Maak een gratis Databricks Free Edition-account.
3. Upload de CSV naar het volume `workspace.default.raw`
   (het volume wordt aangemaakt in `01_bronze.py`).
4. Importeer de notebooks en draai ze in volgorde: Bronze, Silver, Gold.

## Keuzes en beperkingen
- **Bronze bewaart alles als tekst, ongewijzigd**, met laadtijd en bronnaam.
  Zo heb ik altijd het origineel. Datatypes zet ik pas in Silver goed.
- **Herstartbaar:** tabellen worden overschreven (`overwrite`), dus opnieuw
  draaien geeft geen dubbele data.
- **Ontdubbelen op `afspraak_id`**, de sleutel van één afspraak.
- **Rijen zonder geldige duur worden niet weggegooid** maar apart bewaard
  met een reden (`silver_afspraken_afgekeurd`).
- **Controles met `assert`:** de aantallen kloppen, de sleutel is uniek,
  verplichte velden zijn gevuld, en elke sleutel in de feitentabel bestaat
  in zijn dimensie (referentiële integriteit).
- **Beperking surrogate keys:** de nummers worden bij elke run opnieuw
  uitgedeeld. In een echte omgeving bewaar je ze en voeg je alleen nieuwe
  toe (met `MERGE`), zodat sleutels stabiel blijven.
- **Beperking volledig laden:** elke run verwerkt alle data. Incrementeel
  laden is een volgende stap.
- **Beperking Free Edition:** beperkte toegang tot internet, dus de CSV wordt
  handmatig geüpload in plaats van via een API opgehaald.

## Status
- [x] Nepdata genereren
- [x] Bronze
- [x] Silver
- [x] Gold: sterschema
- [ ] Power BI-rapport (in uitvoering)
- [ ] Incrementeel laden met MERGE
- [ ] Eigen Conda-omgeving vastleggen (`environment.yml`)

## Wat ik hiervan leer
Ik bouw de basis van data engineering weer op na mijn opleiding. Dit project helpt me het Medallion-principe, Delta-tabellen, dimensioneel modelleren en datakwaliteit te oefenen, en werken met Git.
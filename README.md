# Oefenproject data-engineering

Een klein oefenproject om de keten van bron naar rapportage te oefenen in Databricks, volgens de Medallion-architectuur (Bronze, Silver, Gold) met een sterschema als eindresultaat.

> **De data is volledig synthetisch (nep) en bevat geen persoonsgegevens.**

## wat dit project laat zien
- Data inlezen en ruw bewaren (Bronze)
- Data opschonen, typeren en controleren (Silver)
- Een dimensioneel model bouwen voor rapportage (Gold, nog te doen)
- Werken met Git en een duidelijke projectstructuur

## de keten
```
generate_data.py  ->  CSV  ->  Bronze  ->  Silver  ->  Gold
 (nepdata)                     (ruw)      (schoon)    (sterschema)
```

## de data
`generate_data.py` maakt 5.000 nep-afspraken (datum, locatie, type zorg,
duur, medewerkercode). Er zitten bewust fouten in: lege en negatieve
duren en dubbele rijen, zodat de Silver-stap iets te doen heeft.

## projectstructuur
```
project_001/
├─ generate_data.py     maakt de synthetische CSV
├─ data/                de CSV (klein, synthetisch)
├─ notebook/
│   ├─ 01_bronze.py     CSV inlezen, laadtijd en bron toevoegen, opslaan als Delta
│   └─ 02_silver.py     typeren, ontdubbelen, controleren, afgekeurde rijen apart
└─ README.md
```

## hoe draai je het?
1. Draai `python generate_data.py` (vereist pandas) om de CSV te maken.
2. Maak een gratis Databricks Free Edition-account.
3. Upload de CSV in een volume (`workspace.default.raw`).
4. Importeer de notebooks en draai ze in volgorde: eerst Bronze, dan Silver.

## keuzes en beperkingen
- **Bronze bewaart alles als tekst, ongewijzigd** (met laadtijd en bronnaam),
  zodat ik altijd het origineel heb. Datatypes zet ik pas in Silver goed.
- **Herstartbaar:** tabellen worden overschreven (`overwrite`), zodat opnieuw
  draaien geen dubbele data geeft.
- **Ontdubbelen op `afspraak_id`**, omdat dit de sleutel van één afspraak is.
- **Rijen zonder geldige duur worden niet weggegooid** maar apart bewaard
  met een reden, zodat zichtbaar blijft wat er mis was.
- **Controles** met `assert`: aantallen kloppen, sleutel is uniek, verplichte
  velden zijn gevuld.
- Beperking: Free Edition heeft beperkte toegang tot internet, dus de data
  wordt handmatig geüpload in plaats van via een API opgehaald.

## status
- [x] Nepdata genereren
- [x] Bronze
- [x] Silver (in uitvoering)
- [ ] Gold: sterschema met feitentabel en dimensies
- [ ] Datakwaliteitschecks uitbreiden
- [ ] Koppeling met Power BI

## wat ik hiervan leer
Dit project is mijn manier om de basis van data engineering weer op te
bouwen na mijn opleiding: het Medallion-principe, Delta-tabellen,
dataopschoning en werken met Git.
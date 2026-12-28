# PARC ENGIN — suivi opérationnel du parc d'engins

> **Phrase de décision (proposition à valider par le propriétaire du rapport) :**
> pour les équipes qui suivent le parc au quotidien, décider où agir en premier
> quand un engin devient indisponible, en maintenance ou proposé au rebut, à
> partir de l'état courant du parc, relu à chaque actualisation. C'est un
> dashboard **opérationnel** : il répond à « où en est le parc, où agir, quel
> engin », pas à une analyse historique ni à un pilotage exécutif. La page
> Overview donne la vue d'ensemble qui précède l'action.

**Grain du modèle :** une ligne de `Parc_Engins` représente un engin, identifié
par son numéro de parc (`Title`), dans son état courant. Il n'y a pas
d'historique : chaque actualisation écrase l'état précédent.

Documentation : [modèle et rapport](docs/POWER_BI_MODEL_AND_REPORT.md) ·
[dictionnaire de KPI](docs/DICTIONNAIRE_KPI.md) ·
[proposition historique et modèle en étoile](docs/PROPOSITION_HISTORIQUE_ETOILE.md)

---

# Equipment Data Consolidation (script Python)

A Python utility for consolidating equipment inventory, rental, and demand
spreadsheets into a structured workbook for reporting.

## Main update

The consolidation now includes `equipment_register.xlsx` in addition to the
inventory and rental workbooks:

- Imports `General equipment`, `Rail vehicles`, and `Special equipment`.
- Normalizes equipment identifiers and status values.
- Gives the detailed equipment register priority when an identifier exists in
  more than one source.
- Removes duplicate equipment identifiers case-insensitively.
- Writes `PARC`, `LOCATIONS`, `BESOINS`, `REFERENTIELS`, and `INFO` sheets.

## What it does

- Reads configured spreadsheet sources.
- Normalizes equipment identifiers, statuses, and text values.
- Combines inventory records and removes duplicate identifiers.
- Produces a workbook with inventory, rentals, needs, and reference lists.

## Setup

Use Python 3.10 or later, then install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Input data

This repository intentionally contains no source spreadsheets, generated
reports, or organization-specific configuration. The consolidation script
expects input workbooks under a local `Data` directory. Adapt its file names,
worksheet names, and column mappings to your own data before running it.

The default input names are:

- `inventory_and_needs.xlsx`
- `rental_tracking.xlsx`
- `equipment_register.xlsx`

Keep operational data local and do not commit it to a public repository.

## Power Platform assets

- `power_app/` contains the exported YAML source for the Power Apps screens.
- `power_bi_project/` is reserved for the Power BI project source files.

## Run

```powershell
python construire_source_parc_engins.py
```

The generated workbook is written beside the script.


## Power BI

Le projet PBIP et la documentation de préparation du modèle sont disponibles dans `power_bi_project/` et `docs/POWER_BI_MODEL_AND_REPORT.md`.


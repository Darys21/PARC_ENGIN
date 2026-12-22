# Equipment Data Consolidation

A Python utility for consolidating equipment inventory, rental, and demand
spreadsheets into a structured workbook for reporting.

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

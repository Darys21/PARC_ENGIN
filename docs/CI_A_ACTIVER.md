# CI à activer manuellement

Le fichier `.github/workflows/ci.yml` n'a pas pu être poussé par l'outil
GitHub de l'agent (permission workflows absente, refus 403 à la création de
l'arbre). Pour activer la CI, créer ce fichier dans GitHub avec le contenu
ci-dessous, ou le pousser depuis un poste avec les droits workflows.

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Installer les dépendances épinglées
        run: python -m pip install -r requirements.txt
      - name: Tests de réconciliation (données synthétiques)
        run: python -m unittest discover -s tests -v
      - name: Hygiène TMDL (avertissement, non bloquant)
        run: python tools/check_tmdl_hygiene.py
```

En attendant, les mêmes commandes se lancent en local :

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python tools/check_tmdl_hygiene.py
```

Le contrôle d'hygiène TMDL est en avertissement seulement : il signale les
URL codées en dur, les mesures sans dossier d'affichage et les paramètres de
source absents, sans faire échouer le build. Sur la branche de la PR cadrage
et paramétrage, il ne signale rien ; sur main avant merge de cette PR, il
signale l'URL en dur et les paramètres absents, ce qui est le comportement
attendu.

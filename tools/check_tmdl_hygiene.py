#!/usr/bin/env python3
"""Contrôle d'hygiène TMDL, en avertissement seulement.

Vérifie trois règles simples sur le modèle sémantique PBIP, sans Power BI
Desktop ni service externe :

1. Aucune URL SharePoint codée en dur dans les partitions (les paramètres
   pUrlSharePoint et pIdListeParc sont la seule voie).
2. Chaque mesure porte un displayFolder.
3. Les paramètres de source existent dans expressions.tmdl.

Sort toujours avec le code 0 : c'est un avertissement de CI, pas un blocage.
Quand les règles auront prouvé qu'elles ne crient pas pour rien, retirer le
`sys.exit(0)` final pour les rendre bloquantes.
"""

import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
AVERTISSEMENTS = []


def avertir(message):
    AVERTISSEMENTS.append(message)
    print(f"::warning::{message}")


def main():
    fichiers_tmdl = sorted(RACINE.glob("power_bi_project/**/*.tmdl"))
    if not fichiers_tmdl:
        avertir("Aucun fichier TMDL trouvé sous power_bi_project/")
        return

    parametres_trouves = set()
    for fichier in fichiers_tmdl:
        texte = fichier.read_text(encoding="utf-8", errors="replace")
        relatif = fichier.relative_to(RACINE)

        for url in re.findall(r'https?://[^\s"\')]+', texte):
            if "example" not in url:
                avertir(f"{relatif} : URL codée en dur, passer par un paramètre")

        for nom in ("pUrlSharePoint", "pIdListeParc"):
            if re.search(rf"^expression {nom}\b", texte, re.MULTILINE):
                parametres_trouves.add(nom)

        # Chaque mesure doit porter un displayFolder dans son bloc.
        lignes = texte.splitlines()
        for i, ligne in enumerate(lignes):
            mesure = re.match(r"\s*measure (.+?) =", ligne)
            if not mesure:
                continue
            bloc = []
            for suivante in lignes[i + 1:]:
                if re.match(r"\s*(measure|column|partition) ", suivante):
                    break
                bloc.append(suivante)
            if not any("displayFolder:" in ligne_bloc for ligne_bloc in bloc):
                avertir(f"{relatif} : mesure {mesure.group(1)} sans displayFolder")

    for nom in ("pUrlSharePoint", "pIdListeParc"):
        if nom not in parametres_trouves:
            avertir(f"Paramètre {nom} absent de expressions.tmdl")

    if AVERTISSEMENTS:
        print(f"{len(AVERTISSEMENTS)} avertissement(s) d'hygiène TMDL.")
    else:
        print("Hygiène TMDL : aucune alerte.")


if __name__ == "__main__":
    main()
    sys.exit(0)

"""Tests de réconciliation hors ligne, sur données synthétiques uniquement.

Aucun fichier source réel n'est lu : les fonctions de chargement sont
remplacées par des DataFrames fictifs. Lancement :

    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import construire_source_parc_engins as script


def ligne_parc(id_engin, statut="Disponible", localisation="Site A", source="synthetique"):
    return {
        "ID_Engin": id_engin,
        "Categorie": "Categorie fictive",
        "Famille": "Famille fictive",
        "Type": "Type fictif",
        "Marque": "Marque fictive",
        "Modele": "Modele fictif",
        "Fournisseur": "Fournisseur fictif",
        "Localisation": localisation,
        "Statut": statut,
        "Date_CD_LD": None,
        "Observations": None,
        "Source": source,
    }


class TestNormalisation(unittest.TestCase):
    def test_statuts_connus(self):
        self.assertEqual(script.normaliser_statut(" disponible "), "Disponible")
        self.assertEqual(script.normaliser_statut("MAINTENANCE LD"), "Maintenance LD")
        self.assertEqual(script.normaliser_statut("propose au rebut"), "Proposé au Rébut")

    def test_statut_vide_ou_manquant(self):
        self.assertIsNone(script.normaliser_statut(""))
        self.assertIsNone(script.normaliser_statut(None))
        self.assertIsNone(script.normaliser_statut(float("nan")))

    def test_nettoyer_texte(self):
        self.assertEqual(script.nettoyer_texte("  engin   fictif "), "engin fictif")
        self.assertIsNone(script.nettoyer_texte("   "))
        self.assertIsNone(script.nettoyer_texte(None))


class TestConstructionParc(unittest.TestCase):
    def test_reconciliation_totaux_et_doublons(self):
        registre = pd.DataFrame([
            ligne_parc("ENG-001", statut="Disponible", source="registre"),
            ligne_parc("ENG-002", statut="Maintenance CD", source="registre"),
            ligne_parc("ENG-003", statut=None, localisation=None, source="registre"),
        ])
        inventaire = pd.DataFrame([
            # Même engin, casse différente : le registre détaillé doit gagner.
            ligne_parc("eng-001", statut="Indisponible", source="inventaire"),
            ligne_parc("ENG-004", statut="Disponible", source="inventaire"),
        ])
        with mock.patch.object(script, "charger_registre_equipements", return_value=registre), \
             mock.patch.object(script, "charger_inventaire", return_value=inventaire):
            parc = script.construire_parc()

        # Réconciliation : 3 + 2 lignes sources, 1 doublon retiré, 4 engins.
        self.assertEqual(len(registre) + len(inventaire) - 1, len(parc))
        self.assertEqual(parc["ID_Engin"].str.casefold().nunique(), len(parc))
        # Priorité au registre sur le doublon, statut compris.
        eng001 = parc[parc["ID_Engin"].str.casefold() == "eng-001"].iloc[0]
        self.assertEqual(eng001["Source"], "registre")
        self.assertEqual(eng001["Statut"], "Disponible")
        # Les manquants restent visibles, pas inventés.
        self.assertEqual(int(parc["Statut"].isna().sum()), 1)
        self.assertEqual(int(parc["Localisation"].isna().sum()), 1)


class TestLocationsEtBesoins(unittest.TestCase):
    def test_locations_dates_manquantes_et_propagation(self):
        brut = pd.DataFrame([
            {"Localisation": "Site A", "Equipement": "Engin fictif 1",
             "Prestataire": "Prestataire fictif", "Date Début": "2026-01-01",
             "Dte Fin": None},
            {"Localisation": None, "Equipement": "Engin fictif 2",
             "Prestataire": "Prestataire fictif", "Date Début": None,
             "Dte Fin": "2026-02-01"},
            {"Localisation": None, "Equipement": None, "Prestataire": None,
             "Date Début": None, "Dte Fin": None},
        ])
        with mock.patch.object(script, "lire_feuille", return_value=brut):
            locations = script.construire_locations()

        # La ligne entièrement vide est écartée, les dates manquantes restent.
        self.assertEqual(len(locations), 2)
        self.assertEqual(int(locations["Date_Debut"].isna().sum()), 1)
        self.assertEqual(int(locations["Date_Fin"].isna().sum()), 1)
        # Localisation propagée sur la ligne suivante du groupe.
        self.assertEqual(locations["Localisation"].tolist(), ["Site A", "Site A"])

    def test_besoins_lignes_vides_ecartees(self):
        brut = pd.DataFrame([
            {"Famille Engins": "Famille fictive", "Type": "Type fictif",
             "Nombre": 2, "Localite": "Site B"},
            {"Famille Engins": None, "Type": None, "Nombre": None, "Localite": None},
        ])
        with mock.patch.object(script, "lire_feuille", return_value=brut):
            besoins = script.construire_besoins()
        self.assertEqual(len(besoins), 1)
        self.assertEqual(besoins.iloc[0]["Localite"], "Site B")


class TestReferentielsEtColonnes(unittest.TestCase):
    def test_referentiels_sans_doublons_ni_vides(self):
        parc = pd.DataFrame([
            ligne_parc("ENG-001", statut="Disponible", localisation="Site A"),
            ligne_parc("ENG-002", statut="Disponible", localisation="Site A"),
        ])
        locations = pd.DataFrame([{
            "Localisation": "Site B", "Prestataire": "Prestataire fictif",
            "Direction": "Direction fictive",
        }])
        besoins = pd.DataFrame([{"Famille": "Famille fictive", "Localite": "Site B"}])
        ref = script.construire_referentiels(parc, locations, besoins)
        self.assertEqual(ref["Localisations"], ["Site A", "Site B"])
        self.assertIn("Disponible", ref["Statuts"])
        for valeurs in ref.values():
            self.assertEqual(len(valeurs), len(set(valeurs)))

    def test_colonne_manquante_signalee(self):
        df = pd.DataFrame([{"A": 1}])
        with self.assertRaises(SystemExit):
            script.verifier_colonnes(df, ["A", "B"], Path("fictif.xlsx"), "Onglet fictif")


if __name__ == "__main__":
    unittest.main()

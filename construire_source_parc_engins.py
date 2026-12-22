#!/usr/bin/env python3
"""Consolidate equipment inventory, rental, and demand spreadsheets."""

from pathlib import Path
from datetime import datetime
import re

try:
    import pandas as pd
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils.dataframe import dataframe_to_rows
    from openpyxl.utils import get_column_letter
except ModuleNotFoundError as exc:
    if exc.name in {"pandas", "openpyxl"}:
        raise SystemExit(
            f"Dépendance manquante : {exc.name}. "
            "Installez les dépendances avec « python -m pip install pandas openpyxl »."
        ) from exc
    raise

# ============================================================
# CONFIGURATION
# ============================================================

SCRIPT_DIR = Path(__file__).resolve().parent
BASE_DIR = SCRIPT_DIR / "Data"
OUTPUT_DIR = SCRIPT_DIR
OUTPUT_FILE = OUTPUT_DIR / "SOURCE_PARC_ENGINS.xlsx"

FICHIER_INVENTORY = BASE_DIR / "inventory_and_needs.xlsx"
FICHIER_RENTALS = BASE_DIR / "rental_tracking.xlsx"
FICHIER_EQUIPMENT_REGISTER = BASE_DIR / "equipment_register.xlsx"


def verifier_fichiers_sources():
    fichiers_manquants = [
        path.name for path in (FICHIER_INVENTORY, FICHIER_RENTALS, FICHIER_EQUIPMENT_REGISTER)
        if not path.is_file()
    ]
    if fichiers_manquants:
        liste = "\n".join(f"  - {nom}" for nom in fichiers_manquants)
        raise SystemExit(
            f"Fichier(s) source introuvable(s) dans « {BASE_DIR} » :\n{liste}"
        )


def lire_feuille(fichier, nom_feuille, header):
    with pd.ExcelFile(fichier) as classeur:
        if nom_feuille not in classeur.sheet_names:
            onglets = ", ".join(classeur.sheet_names)
            raise SystemExit(
                f"Onglet « {nom_feuille} » introuvable dans « {fichier.name} ». "
                f"Onglets disponibles : {onglets}"
            )
        return pd.read_excel(classeur, sheet_name=nom_feuille, header=header)


def verifier_colonnes(df, colonnes, fichier, nom_feuille):
    manquantes = [colonne for colonne in colonnes if colonne not in df.columns]
    if manquantes:
        liste = ", ".join(manquantes)
        raise SystemExit(
            f"Colonnes attendues absentes dans « {fichier.name} », "
            f"onglet « {nom_feuille} » : {liste}"
        )


# Mapping des statuts vers une nomenclature unique
STATUT_MAP = {
    "disponible": "Disponible",
    "indisponible": "Indisponible",
    "rebut": "Rebut",
    "proposé au rébut": "Proposé au Rébut",
    "propose au rebut": "Proposé au Rébut",
    "proposé au rebut": "Proposé au Rébut",
    "maintenance cd": "Maintenance CD",
    "maintenance ld": "Maintenance LD",
    "maintenance": "Maintenance CD",  # défaut si non précisé
}


def normaliser_statut(val):
    if pd.isna(val) or str(val).strip() == "":
        return None
    key = str(val).strip().lower()
    return STATUT_MAP.get(key, str(val).strip().title())


def nettoyer_texte(val):
    if pd.isna(val):
        return None
    s = str(val).strip()
    s = re.sub(r"\s+", " ", s)
    return s if s else None


# ============================================================
# 1. CONSTRUCTION DE LA FEUILLE PARC
# ============================================================

def charger_inventaire():
    """Load the inventory worksheet."""
    df = lire_feuille(FICHIER_INVENTORY, "Inventory", header=2)
    df = df.rename(columns={
        "Nbre": "Nbre",
        "Famille": "Famille",
        "Asset ID": "ID_Engin",
        "Constructeurs": "Marque",
        "Quantité": "Quantite",
        "Fournisseur Local": "Fournisseur",
        "Modèl": "Modele",
        "Série": "Serie",
        "Statut": "Statut",
        "Localisation": "Localisation",
        "Date CD/LD": "Date_CD_LD",
        "Description": "Observations",
    })
    verifier_colonnes(
        df,
        ["ID_Engin", "Famille", "Marque", "Modele", "Fournisseur",
        "Localisation", "Statut", "Date_CD_LD", "Observations"],
        FICHIER_INVENTORY,
        "Inventory",
    )
    df = df.dropna(subset=["ID_Engin"], how="all")
    df["ID_Engin"] = df["ID_Engin"].apply(nettoyer_texte)
    df = df[df["ID_Engin"].notna()]
    df["Famille"] = df["Famille"].apply(nettoyer_texte)
    df["Marque"] = df["Marque"].apply(nettoyer_texte)
    df["Modele"] = df["Modele"].apply(nettoyer_texte)
    df["Fournisseur"] = df["Fournisseur"].apply(nettoyer_texte)
    df["Localisation"] = df["Localisation"].apply(nettoyer_texte)
    df["Statut"] = df["Statut"].apply(normaliser_statut)
    df["Observations"] = df["Observations"].apply(nettoyer_texte)
    df["Categorie"] = "Owned equipment"
    df["Type"] = df["Famille"]  # approximation
    df["Source"] = "inventory_and_needs.xlsx - Inventory"
    return df[["ID_Engin", "Categorie", "Famille", "Type", "Marque", "Modele",
        "Fournisseur", "Localisation", "Statut", "Date_CD_LD", "Observations", "Source"]]


def charger_registre_equipements():
    """Load equipment register worksheets."""
    frames = []

    # General equipment
    df = lire_feuille(FICHIER_EQUIPMENT_REGISTER, "General equipment", header=5)
    df = df.rename(columns={
        "#": "Nbre",
        "Famille": "Categorie",
        "Type": "Type",
        "Identification ": "ID_Engin",
        "Marque": "Marque",
        "Fournisseurs": "Fournisseur",
        "Model ": "Modele",
        "Localisation": "Localisation",
        "Disponibilité": "Statut",
    })
    verifier_colonnes(
        df,
        ["Categorie", "Type", "ID_Engin", "Marque", "Fournisseur",
        "Modele", "Localisation", "Statut"],
        FICHIER_EQUIPMENT_REGISTER,
        "General equipment",
    )
    df = df.dropna(subset=["ID_Engin"], how="all")
    df["ID_Engin"] = df["ID_Engin"].apply(nettoyer_texte)
    df = df[df["ID_Engin"].notna()]
    for col in ["Categorie", "Type", "Marque", "Fournisseur", "Modele", "Localisation"]:
        if col in df.columns:
            df[col] = df[col].apply(nettoyer_texte)
    df["Statut"] = df["Statut"].apply(normaliser_statut)
    df["Famille"] = df["Type"]
    df["Date_CD_LD"] = None
    df["Observations"] = None
    df["Source"] = "equipment_register.xlsx - General equipment"
    frames.append(df[["ID_Engin", "Categorie", "Famille", "Type", "Marque", "Modele",
            "Fournisseur", "Localisation", "Statut", "Date_CD_LD", "Observations", "Source"]])

    # Rail vehicles
    df = lire_feuille(FICHIER_EQUIPMENT_REGISTER, "Rail vehicles", header=5)
    df = df.rename(columns={
        "N°": "Nbre",
        "Famille": "Categorie",
        "Type": "Type",
        "Identification ": "ID_Engin",
        "Localisation": "Localisation",
        "Disponibilité": "Statut",
    })
    verifier_colonnes(
        df,
        ["Categorie", "Type", "ID_Engin", "Localisation", "Statut"],
        FICHIER_EQUIPMENT_REGISTER,
        "Rail vehicles",
    )
    df = df.dropna(subset=["ID_Engin"], how="all")
    df["ID_Engin"] = df["ID_Engin"].apply(nettoyer_texte)
    df = df[df["ID_Engin"].notna()]
    for col in ["Categorie", "Type", "Localisation"]:
        if col in df.columns:
            df[col] = df[col].apply(nettoyer_texte)
    df["Statut"] = df["Statut"].apply(normaliser_statut)
    df["Famille"] = "Rail vehicle"
    df["Marque"] = None
    df["Modele"] = None
    df["Fournisseur"] = None
    df["Date_CD_LD"] = None
    df["Observations"] = None
    df["Source"] = "equipment_register.xlsx - Rail vehicles"
    frames.append(df[["ID_Engin", "Categorie", "Famille", "Type", "Marque", "Modele",
        "Fournisseur", "Localisation", "Statut", "Date_CD_LD", "Observations", "Source"]])

    # Special equipment
    df = lire_feuille(FICHIER_EQUIPMENT_REGISTER, "Special equipment", header=5)
    df = df.rename(columns={
        "#": "Nbre",
        "Famille": "Categorie",
        "Type": "Type",
        "Identification ": "ID_Engin",
        "Marque": "Marque",
        "Fournisseurs": "Fournisseur",
        "Model ": "Modele",
        "Localisation": "Localisation",
        "Disponibilité": "Statut",
    })
    verifier_colonnes(
        df,
        ["Categorie", "Type", "ID_Engin", "Marque", "Fournisseur",
        "Modele", "Localisation", "Statut"],
        FICHIER_EQUIPMENT_REGISTER,
        "Special equipment",
    )
    df = df.dropna(subset=["ID_Engin"], how="all")
    df["ID_Engin"] = df["ID_Engin"].apply(nettoyer_texte)
    df = df[df["ID_Engin"].notna()]
    for col in ["Categorie", "Type", "Marque", "Fournisseur", "Modele", "Localisation"]:
        if col in df.columns:
            df[col] = df[col].apply(nettoyer_texte)
    df["Statut"] = df["Statut"].apply(normaliser_statut)
    df["Famille"] = df["Type"]
    df["Date_CD_LD"] = None
    df["Observations"] = None
    df["Source"] = "equipment_register.xlsx - Special equipment"
    frames.append(df[["ID_Engin", "Categorie", "Famille", "Type", "Marque", "Modele",
        "Fournisseur", "Localisation", "Statut", "Date_CD_LD", "Observations", "Source"]])

    return pd.concat(frames, ignore_index=True)


def construire_parc():
    """Fusionne les sources parc et dédoublonne par ID_Engin (priorité au suivi détaillé)."""
    df_inventaire = charger_inventaire()
    df_registre = charger_registre_equipements()

    # Prefer the detailed register when an identifier appears in both sources.
    df = pd.concat([df_registre, df_inventaire], ignore_index=True)
    df["ID_Engin"] = df["ID_Engin"].str.strip()
    df["_id_normalise"] = df["ID_Engin"].str.casefold()
    df = df.drop_duplicates(subset=["_id_normalise"], keep="first")
    df = df.drop(columns="_id_normalise")
    df = df.sort_values(["Categorie", "Famille", "ID_Engin"]).reset_index(drop=True)
    return df


# ============================================================
# 2. CONSTRUCTION DE LA FEUILLE LOCATIONS
# ============================================================

def construire_locations():
    df = lire_feuille(FICHIER_RENTALS, "Rentals", header=2)
    # Source columns include equipment, quantity, vendor, dates, and notes.
    cols = list(df.columns)
    # On renomme de façon robuste
    rename_map = {}
    for c in cols:
        cl = str(c).lower().strip()
        if "localisation" in cl:
            rename_map[c] = "Localisation"
        elif "equipement" in cl or "équipement" in cl:
            rename_map[c] = "Equipement"
        elif cl in ("qté", "qte", "quantité", "quantite"):
            rename_map[c] = "Quantite"
        elif "prestataire" in cl:
            rename_map[c] = "Prestataire"
        elif "direction" in cl:
            rename_map[c] = "Direction"
        elif "début" in cl or "debut" in cl:
            rename_map[c] = "Date_Debut"
        elif "fin" in cl and "dte" in cl or cl == "dte fin":
            rename_map[c] = "Date_Fin"
        elif "durée" in cl or "duree" in cl or "duréé" in cl:
            rename_map[c] = "Duree"
        elif "n° da" in cl or "n da" in cl or cl == "n° da":
            rename_map[c] = "Order_Reference"
        elif "n° cde" in cl or "n cde" in cl or "commande" in cl:
            rename_map[c] = "Contract_Reference"
        elif "reçu" in cl or "recu" in cl:
            rename_map[c] = "Recu"
        elif "observation" in cl:
            rename_map[c] = "Observations"

    df = df.rename(columns=rename_map)
    if "Equipement" not in df.columns and "Prestataire" not in df.columns:
        colonnes = ", ".join(str(colonne) for colonne in df.columns)
        raise SystemExit(
            f"Aucune colonne « Equipement » ou « Prestataire » reconnue dans "
            f"« {FICHIER_RENTALS.name} », onglet « Rentals ». "
            f"En-têtes trouvés : {colonnes}"
        )

    # Si certaines colonnes manquent encore, on les crée
    expected = ["Localisation", "Equipement", "Quantite", "Prestataire", "Direction",
                "Date_Debut", "Date_Fin", "Duree", "Order_Reference", "Contract_Reference", "Recu", "Observations"]
    for col in expected:
        if col not in df.columns:
            df[col] = None

    df = df[expected]
    df = df.dropna(how="all")
    df = df[df["Equipement"].notna() | df["Prestataire"].notna()]

    for col in ["Localisation", "Equipement", "Prestataire", "Direction", "Duree", "Order_Reference", "Contract_Reference", "Recu", "Observations"]:
        df[col] = df[col].apply(nettoyer_texte)

    # Propagation de la localisation (souvent renseignée seulement sur la première ligne d'un groupe)
    df["Localisation"] = df["Localisation"].ffill()

    return df.reset_index(drop=True)


# ============================================================
# 3. CONSTRUCTION DE LA FEUILLE BESOINS
# ============================================================

def construire_besoins():
    df = lire_feuille(FICHIER_INVENTORY, "Needs", header=2)
    df = df.rename(columns={
        "Famille Engins": "Famille",
        "Type": "Type",
        "Nombre": "Nombre",
        "Localite": "Localite",
        "Demandeur": "Demandeur",
        "Durée (mois)": "Duree",
        "Projet": "Projet",
        "Observations": "Observations",
    })
    if "Famille" not in df.columns and "Type" not in df.columns:
        colonnes = ", ".join(str(colonne) for colonne in df.columns)
        raise SystemExit(
            f"Aucune colonne « Famille Engins » ou « Type » reconnue dans "
            f"« {FICHIER_INVENTORY.name} », onglet « Needs ». "
            f"En-têtes trouvés : {colonnes}"
        )
    expected = ["Famille", "Type", "Nombre", "Localite", "Demandeur", "Duree", "Projet", "Observations"]
    for col in expected:
        if col not in df.columns:
            df[col] = None
    df = df[expected]
    df = df.dropna(how="all")
    df = df[df["Famille"].notna() | df["Type"].notna()]

    for col in ["Famille", "Type", "Localite", "Demandeur", "Duree", "Projet", "Observations"]:
        df[col] = df[col].apply(nettoyer_texte)

    return df.reset_index(drop=True)


# ============================================================
# 4. REFERENTIELS
# ============================================================

def construire_referentiels(df_parc, df_loc, df_besoins):
    ref = {}

    # Statuts
    statuts = sorted(set(df_parc["Statut"].dropna().unique()) |
        {"Disponible", "Indisponible", "Maintenance CD", "Maintenance LD", "Rebut", "Proposé au Rébut"})
    ref["Statuts"] = list(statuts)

    # Localisations
    locs = set()
    for s in [df_parc["Localisation"], df_loc["Localisation"], df_besoins["Localite"]]:
        locs.update(s.dropna().astype(str).str.strip())
    ref["Localisations"] = sorted([x for x in locs if x and x.lower() != "nan"])

    # Prestataires
    prest = sorted(df_loc["Prestataire"].dropna().unique().tolist())
    ref["Prestataires"] = prest

    # Directions
    dirs = sorted(df_loc["Direction"].dropna().unique().tolist())
    ref["Directions"] = dirs

    # Familles (à partir du parc + besoins)
    fams = set()
    for s in [df_parc["Famille"], df_besoins["Famille"]]:
        fams.update(s.dropna().astype(str).str.strip())
    ref["Familles"] = sorted([x for x in fams if x and x.lower() != "nan"])

    return ref


# ============================================================
# 5. ÉCRITURE DU FICHIER EXCEL PROPRE
# ============================================================

def styler_entete(ws, nb_cols):
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(bold=True, color="FFFFFF", name="Calibri", size=11)
    thin = Border(
        left=Side(style="thin", color="B0B0B0"),
        right=Side(style="thin", color="B0B0B0"),
        top=Side(style="thin", color="B0B0B0"),
        bottom=Side(style="thin", color="B0B0B0"),
    )
    for col in range(1, nb_cols + 1):
        cell = ws.cell(1, col)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin
    ws.row_dimensions[1].height = 28


def ajuster_largeur(ws, df, min_width=10, max_width=45):
    for i, col in enumerate(df.columns, 1):
        max_len = max(
            len(str(col)),
            df[col].astype(str).str.len().max() if len(df) > 0 else 0
        )
        width = min(max(max_len + 2, min_width), max_width)
        ws.column_dimensions[get_column_letter(i)].width = width


def ecrire_dataframe(ws, df):
    for r_idx, row in enumerate(dataframe_to_rows(df, index=False, header=True), 1):
        for c_idx, value in enumerate(row, 1):
            cell = ws.cell(r_idx, c_idx, value)
            if r_idx > 1:
                cell.alignment = Alignment(vertical="center", wrap_text=True)
                cell.border = Border(
                    left=Side(style="thin", color="D9D9D9"),
                    right=Side(style="thin", color="D9D9D9"),
                    top=Side(style="thin", color="D9D9D9"),
                    bottom=Side(style="thin", color="D9D9D9"),
                )
    styler_entete(ws, len(df.columns))
    ajuster_largeur(ws, df)
    ws.auto_filter.ref = ws.dimensions
    ws.freeze_panes = "A2"


def main():
    verifier_fichiers_sources()
    print("Lecture et nettoyage des fichiers sources...")
    df_parc = construire_parc()
    df_loc = construire_locations()
    df_besoins = construire_besoins()
    referentiels = construire_referentiels(df_parc, df_loc, df_besoins)

    print(f"  PARC      : {len(df_parc)} engins")
    print(f"  LOCATIONS : {len(df_loc)} lignes")
    print(f"  BESOINS   : {len(df_besoins)} lignes")

    wb = Workbook()

    # --- PARC ---
    ws = wb.active
    ws.title = "PARC"
    ecrire_dataframe(ws, df_parc)

    # --- LOCATIONS ---
    ws = wb.create_sheet("LOCATIONS")
    ecrire_dataframe(ws, df_loc)

    # --- BESOINS ---
    ws = wb.create_sheet("BESOINS")
    ecrire_dataframe(ws, df_besoins)

    # --- REFERENTIELS ---
    ws = wb.create_sheet("REFERENTIELS")
    ws["A1"] = "Liste"
    ws["B1"] = "Valeur"
    styler_entete(ws, 2)

    row = 2
    for liste_nom, valeurs in referentiels.items():
        for v in valeurs:
            ws.cell(row, 1, liste_nom)
            ws.cell(row, 2, v)
            row += 1

    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 35
    ws.auto_filter.ref = f"A1:B{row-1}"
    ws.freeze_panes = "A2"

    # --- INFO ---
    ws = wb.create_sheet("INFO")
    ws["A1"] = "Consolidated equipment data"
    ws["A1"].font = Font(bold=True, size=14, color="1F4E79")
    ws["A3"] = "Date de génération"
    ws["B3"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    ws["A4"] = "Objectif"
    ws["B4"] = "Fichier unique partagé pour saisie et reporting (TCD, tableaux de bord)"
    ws["A6"] = "Feuilles"
    ws["B6"] = "PARC = inventaire engins propres"
    ws["B7"] = "LOCATIONS = rental tracking"
    ws["B8"] = "BESOINS = besoins de location exprimés"
    ws["B9"] = "REFERENTIELS = listes de valeurs pour cohérence et listes déroulantes"
    ws["A11"] = "Sources utilisées"
    ws["B11"] = "inventory_and_needs.xlsx"
    ws["B12"] = "rental_tracking.xlsx"
    ws["B13"] = "equipment_register.xlsx"
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 70

    # Sauvegarde
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT_FILE)
    print(f"\nFichier généré : {OUTPUT_FILE}")
    print("Structure prête pour mise à jour par les équipes et exploitation en reporting.")
    print(" vous pouvez maintenant utiliser ce fichier pour vos besoins de suivi et de reporting.")
    print("Merci de ne pas modifier les noms de feuilles ni les en-têtes de colonnes pour garantir la compatibilité avec les outils de reporting.")


if __name__ == "__main__":
    main()
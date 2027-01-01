# Dictionnaire de KPI — PARC ENGIN

Extrait des formules DAX réelles de `Parc_Engins.tmdl` (34 mesures, dossiers
01 à 07). Chaque définition décrit ce que la formule calcule, pas ce qu'on
souhaiterait qu'elle calcule. Les ambiguïtés sont signalées en fin de document
plutôt que tranchées en silence.

**Grain :** une ligne de `Parc_Engins` = un engin, identifié par `Title`
(numéro de parc), état courant uniquement.

**Périmètre commun :** sauf mention contraire, les comptages portent sur les
engins identifiés (Title non vide) dans le contexte de filtre de la page. Les
statuts sont comparés en minuscules, espaces de bord ignorés.

## 01 — Parc

| Mesure | Définition | Format |
|---|---|---|
| Total Engins | Nombre distinct de numéros de parc non vides | #,##0 |
| Taux Disponibilité | Engins Disponibles / (Total Engins − Engins Sans Statut). Les statuts non vides non reconnus restent au dénominateur | 0.0% |

## 02 — Statuts

| Mesure | Définition | Format |
|---|---|---|
| Engins Disponibles | Statut égal à « disponible » | #,##0 |
| Engins Indisponibles | Statut égal à « indisponible » | #,##0 |
| Engins Maintenance | Statut dans {maintenance, maintenance cd, maintenance ld} | #,##0 |
| Engins Proposés au Rebut | Statut dans les variantes accentuées ou non de « proposé au rebut » et « proposé au rébut » | #,##0 |
| Engins Non Disponibles | Total − Sans Statut − Disponibles. Inclut donc maintenance, rebut, indisponible **et tout statut non reconnu** | #,##0 |
| Part Non Disponibles | Engins Non Disponibles / (Total − Sans Statut) | 0.0% |
| Part Maintenance | Engins Maintenance / (Total − Sans Statut) | 0.0% |

## 03 — Qualité des données

| Mesure | Définition | Format |
|---|---|---|
| Engins Sans Statut | Engins identifiés dont le statut est vide | #,##0 |
| Engins Sans Localisation | Engins identifiés dont la localisation est vide | #,##0 |
| Doublons N° Parc | Lignes de la table − numéros de parc distincts. Compte les lignes en trop, pas le nombre de numéros dupliqués | #,##0 |
| Taux Complétude | Part des lignes avec catégorie, famille, marque, localisation et statut renseignés, sur toutes les lignes de la table | 0% |

## 04 — Actualisation

| Mesure | Définition | Format |
|---|---|---|
| Dernière Actualisation | Horodatage UTC généré au rafraîchissement (table Meta_Actualisation) | dd/mm/yyyy hh:mm |
| Actualisation Libreville | Dernière Actualisation + 1 heure fixe (UTC+1, sans heure d'été) | dd/mm/yyyy hh:mm |

## 05 — Textes (phrases de synthèse)

| Mesure | Définition |
|---|---|
| Alerte Non Disponibles | Phrase : confirmation si zéro, sinon nombre d'engins non disponibles |
| Alerte Maintenance | Phrase équivalente pour la maintenance |
| Alerte Rebut | Phrase équivalente pour les propositions de rebut |
| Alerte Qualité | Phrase : nombres d'engins sans statut et sans localisation, ou confirmation |
| Libellé Nombre Affiché | « N engin(s) affiché(s) » à partir de Total Engins, dans le contexte de filtre |

## 06 — Mise en forme conditionnelle

| Mesure | Définition |
|---|---|
| Couleur Fond Statut | Couleur de fond selon le statut sélectionné : disponible, indisponible, maintenance (contient « maintenance »), vide, autre |
| Couleur Texte Statut | Texte blanc si le statut contient « maintenance », bleu foncé sinon |

## 07 — Fiche engin (drillthrough)

Douze mesures de même patron : si un seul numéro de parc est sélectionné,
afficher la valeur du champ, ou « Non renseigné » si elle est vide ; sinon
« Sélectionnez un engin ».

Fiche N° Parc, Fiche Catégorie, Fiche Famille, Fiche Marque, Fiche Modèle,
Fiche Fournisseur, Fiche Statut, Fiche Localisation, Fiche Date CD LD,
Fiche Défauts, Fiche Actions, Fiche Observations.

## Ambiguïtés à trancher par le métier

1. **Dénominateur des taux.** Disponibilité, Part Non Disponibles et Part
   Maintenance excluent les sans-statut. Un parc mal renseigné peut donc
   afficher un bon taux. Choix défendable, mais à assumer explicitement.
2. **Statuts non reconnus.** Tout statut non vide hors nomenclature compte
   comme non disponible et reste au dénominateur, sans être visible comme
   catégorie propre. Une mesure « Engins Statut Non Reconnu » rendrait le
   problème visible au lieu de le fondre dans les non disponibles.
3. **Doublons N° Parc et lignes sans numéro.** La formule compte toutes les
   lignes, y compris celles sans Title, alors que Total Engins les exclut.
   Des lignes sans numéro gonflent donc les doublons. À aligner sur le même
   périmètre que Total Engins, ou à documenter comme voulu.
4. **Taux Complétude.** Dénominateur = toutes les lignes, y compris sans
   numéro de parc, et numérateur sans exigence sur le numéro. Une ligne
   anonyme complète compte comme complète.
5. **Fiche engin en cas de doublon.** Si deux lignes partagent le même
   numéro, SELECTEDVALUE renvoie une valeur arbitraire ou vide selon le
   champ. La fiche suppose l'unicité que Doublons N° Parc surveille.
6. **Date_CD_LD.** Texte non converti, sens métier et format non confirmés :
   la fiche l'affiche, aucune mesure ne l'exploite. Ne pas en faire un KPI
   temporel avant confirmation.
7. **Maintenance sans précision.** Le script Python normalise « maintenance »
   en « Maintenance CD » par défaut, la mesure DAX accepte aussi
   « maintenance » brut. Les deux couches ne racontent pas exactement la
   même règle ; choisir une seule couche propriétaire de la normalisation.
8. **Actualisation Libreville.** Décalage fixe d'une heure, correct pour
   Libreville, mais codé dans la mesure : si le rapport est lu depuis un
   autre fuseau, le libellé doit le dire, ce qu'il fait.

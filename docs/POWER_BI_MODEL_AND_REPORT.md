# PARC ENGIN — Modèle sémantique et conception du rapport

## État de cette livraison

Cette branche prépare le modèle sémantique et construit les trois pages PBIR avec 32 visuels : 6 sur Accueil, 16 sur Overview et 10 sur Analyse du parc. Les fichiers sources du dépôt ne contiennent pas de copie des données opérationnelles SharePoint : l'unicité réelle des numéros, les valeurs distinctes et les taux ne peuvent donc pas être calculés ni validés depuis GitHub.

Les pages comprennent des textes de présentation, des cartes KPI, des graphiques de répartition, des segments de filtre, un tableau d'inventaire et des navigateurs de pages. La structure JSON est écrite, mais l'ouverture, le rendu des visuels et les interactions doivent encore être validés dans Power BI Desktop.

## Source et périmètre

- Source actuelle : liste SharePoint `Parc_Engins`.
- Liste SharePoint ID : `43053c1f-015c-4de9-950a-134ac08417bb`.
- Les tables LOCATIONS et BESOINS ne sont pas chargées dans le modèle actuel.
- Le modèle reste en mode Import.

## Préparation Power Query

Les champs métier textuels suivants sont nettoyés en supprimant les espaces de début et de fin et en convertissant les chaînes vides en null : `Title`, `Categorie`, `Famille`, `Marque`, `Modele`, `Fournisseur`, `Localisation`, `Statut`, `Date_CD_LD`.

Les champs de commentaires (`Defauts`, `Actions_en_cours`, `Observations`) ne sont pas transformés afin de préserver leur contenu. Aucun champ n'est supprimé.

`Date_CD_LD` reste de type texte : SharePoint le définit comme texte dans le modèle actuel et son format réel n'a pas été vérifié. Ne pas le convertir avant d'avoir contrôlé les valeurs réelles.

## Mesures DAX

| Mesure | Définition |
|---|---|
| Total Engins | Nombre distinct de `Title` non vide |
| Engins Disponibles | Statut normalisé égal à Disponible |
| Engins Indisponibles | Statut normalisé égal à Indisponible |
| Engins Maintenance | Maintenance, Maintenance CD ou Maintenance LD |
| Engins Proposés au Rebut | Variantes accentuées de Proposé au rebut |
| Taux Disponibilité | Disponibles / engins ayant un statut non vide |
| Engins Sans Statut | Engins identifiés sans statut |
| Engins Sans Localisation | Engins identifiés sans localisation |
| Dernière Actualisation | Horodatage UTC généré au rafraîchissement |

### Réserve sur les statuts

Les libellés canoniques utilisés dans les mesures sont issus du dictionnaire de normalisation déjà présent dans `construire_source_parc_engins.py`. Ils constituent une hypothèse de travail, pas une preuve des valeurs actuellement configurées dans les choix SharePoint.

Avant publication, contrôler les valeurs distinctes de `Parc_Engins[Statut]` dans Power Query ou Power BI Desktop et ajuster les mesures si les libellés diffèrent. Ne pas fusionner `Indisponible`, `Maintenance` et `Proposé au rebut` : les indicateurs les distinguent.

Le taux de disponibilité utilise comme dénominateur les engins avec un statut non vide. Les valeurs non vides non reconnues restent dans le dénominateur ; cela évite de les considérer à tort comme disponibles.

## Horodatage de rafraîchissement

La table technique masquée `Meta_Actualisation` contient une ligne générée par Power Query avec `DateTimeZone.FixedUtcNow()` au rafraîchissement. La mesure `Dernière Actualisation` restitue cette date. Le rapport doit afficher le suffixe UTC ou convertir explicitement l'heure vers le fuseau local retenu.

Ne pas utiliser `MAX(Parc_Engins[Modifié])` comme date de rafraîchissement : cette colonne correspond à la dernière modification d'un élément SharePoint, pas au rafraîchissement du modèle.

## Temps et historique

- `Créé` et `Modifié` sont des métadonnées SharePoint ; elles ne décrivent pas l'historique des statuts.
- Aucune table calendrier métier ni aucun slicer temporel global n'est ajouté.
- `Date_CD_LD` reste inexploitable en analyse temporelle tant que son sens métier et son format ne sont pas confirmés.
- Une analyse historique de disponibilité nécessitera une table d'événements contenant l'identifiant de l'engin, l'ancien statut, le nouveau statut et la date du changement.

Les tables automatiques de dates déjà présentes dans le modèle sont conservées pour éviter une suppression technique non nécessaire ; leurs relations avec `Créé` et `Modifié` ne doivent pas être utilisées pour raconter une évolution opérationnelle.

## Colonnes masquées

Les métadonnées techniques SharePoint (ID interne, type de contenu, balises, informations de conformité, version, pièces jointes, utilisateurs et dates système) sont masquées dans la vue de rapport, mais conservées dans la source et le modèle.

## Charte SETRAG

- Blanc : `#FFFFFF` — fond.
- Jaune : `#F2C300` — accent et mise en évidence.
- Bleu : `#0072BC` — séries et données principales.
- Bleu foncé : `#123B5D` — titres et structure.
- Gris clair : `#F2F4F7` — surfaces secondaires.
- Gris ardoise : `#475569` — texte secondaire.

Le thème Power BI centralise ces couleurs. Utiliser principalement le bleu, réserver le jaune aux éléments mis en évidence et éviter une palette différente par visuel.

## Architecture des pages

1. **Accueil** : présentation, objectif, concepteur Joan-Yves Darys ANGUILET — Data Analyst | Data Scientist — et accès à l'Overview.
2. **Overview** : volume, statuts, disponibilité, composition, localisation et qualité des données.
3. **Analyse du parc** : recherche et tableau détaillé par numéro, catégorie, famille, marque, statut et localisation.

Les pages sont au format 16:9 (1280 × 720). Les visuels sont déjà définis dans les fichiers PBIR. Sur Analyse du parc, le segment N° Parc doit être configuré avec la recherche activée dans Power BI Desktop si elle ne l'est pas par défaut.

## Révision du design et de la disposition

Les positions des visuels ont été réorganisées sur la grille 16:9 (1280 × 720), sans modifier les champs sources ni les mesures.

### Accueil
- Bandeau supérieur : titre et navigation sur une même ligne.
- Corps en deux colonnes : présentation à gauche, objectifs à droite.
- Bloc concepteur sous la présentation.
- Mention de périmètre et de fraîcheur en pied de page.
- Pas de KPI ni de graphique sur cette page d'introduction.

### Overview
- Bandeau supérieur : titre à gauche, actualisation UTC et navigation à droite.
- Première rangée : cinq KPI prioritaires (parc total, disponibles, indisponibles, maintenance et taux de disponibilité).
- Zone centrale : composition par catégorie/famille, répartition des statuts et répartition par localisation.
- Zone basse : trois indicateurs de vigilance (proposés au rebut, sans statut, sans localisation) et une note de périmètre.
- Le KPI « Proposés au rebut » est volontairement déplacé dans la zone de vigilance pour distinguer l'état global du parc des situations qui appellent une attention particulière.

### Analyse du parc
- Bandeau supérieur avec navigation.
- Six filtres répartis sur deux rangées de trois : N° Parc, catégorie, famille, marque, statut et localisation.
- Tableau d'inventaire pleine largeur sous les filtres, avec les huit champs déjà présents.
- La recherche du segment N° Parc reste à activer/contrôler dans Power BI Desktop.

### Interactions et principes visuels
- Les graphiques de l'Overview conservent le filtrage croisé des autres visuels (`drillFilterOtherVisuals`).
- Les segments de l'Analyse filtrent le tableau d'inventaire.
- La navigation entre les pages reste assurée par les navigateurs de pages.
- Hiérarchie visuelle : bleu foncé pour les titres, bleu pour les données principales, jaune réservé à l'accent, gris pour les informations secondaires.
- Les visuels restent sur fond clair ; pas d'ombres, de dégradés ou de décorations inutiles.
- Aucun visuel cartographique, aucune fiche individuelle et aucune page d'historique n'ont été ajoutés : les tables et coordonnées nécessaires ne sont pas présentes dans la source actuelle.

Cette révision améliore la disposition et la hiérarchie. Les options de formatage avancé, le rendu des cartes/graphes, les tooltips, les interactions réelles et la recherche des segments doivent encore être vérifiés dans Power BI Desktop ; ils ne sont pas considérés comme validés par la seule modification des fichiers PBIR.

## Contrôles à effectuer dans Power BI Desktop

1. Ouvrir le fichier PBIP et vérifier l'absence d'erreur de chargement TMDL.
2. Actualiser la liste SharePoint avec les autorisations de l'utilisateur.
3. Contrôler les valeurs distinctes de Statut, Catégorie, Famille et Localisation.
4. Vérifier les doublons de Title et les champs vides.
5. Vérifier la mesure Dernière Actualisation et son affichage UTC.
6. Valider les mesures sur des lignes d'engins connues.
7. Enregistrer depuis Power BI Desktop et contrôler le diff PBIP avant publication.

Aucun test Power BI Desktop n'a été exécuté dans cette livraison.

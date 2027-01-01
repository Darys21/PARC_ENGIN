# PARC ENGIN — Modèle sémantique et conception du rapport

## État de cette livraison

Rapport PBIR de 5 pages. Les fichiers JSON respectent les schémas Microsoft. Les nouvelles formules DAX principales ont été exécutées sur le modèle ouvert dans Power BI Desktop. Le rendu visuel, les interactions et le chargement du TMDL restent à vérifier en ouvrant le projet.

## Source et périmètre

- Source actuelle : liste SharePoint `Parc_Engins`.
- Les tables LOCATIONS et BESOINS ne sont pas chargées dans le modèle actuel.
- Le modèle reste en mode Import.
- L'URL du site et l'identifiant de la liste ne sont plus codés en dur : ils
  passent par les paramètres `pUrlSharePoint` et `pIdListeParc`
  (`definition/expressions.tmdl`), livrés avec des valeurs fictives.

## Paramètres de source

Avant la première actualisation, régler les deux paramètres sur les vraies
valeurs, qui ne doivent jamais être commitées dans ce dépôt public :

1. Power BI Desktop : Transformer les données → Gérer les paramètres.
2. `pUrlSharePoint` : URL du site SharePoint qui héberge la liste.
3. `pIdListeParc` : identifiant de la liste `Parc_Engins` sur ce site.
4. Dans le service Power BI, les mêmes valeurs se règlent dans les paramètres
   du modèle sémantique, section Paramètres, avant l'actualisation planifiée.

Tant que les valeurs fictives sont en place, l'actualisation échoue : c'est
voulu, le dépôt ne contient aucune coordonnée réelle de la source.

## Préparation Power Query

Les champs métier textuels suivants sont nettoyés en supprimant les espaces de début et de fin et en convertissant les chaînes vides en null : `Title`, `Categorie`, `Famille`, `Marque`, `Modele`, `Fournisseur`, `Localisation`, `Statut`, `Date_CD_LD`.

Les champs de commentaires (`Defauts`, `Actions_en_cours`, `Observations`) ne sont pas transformés afin de préserver leur contenu. Aucun champ n'est supprimé.

`Date_CD_LD` reste de type texte : SharePoint le définit comme texte dans le modèle actuel et son format réel n'a pas été vérifié. Ne pas le convertir avant d'avoir contrôlé les valeurs réelles.

## Mesures DAX

Le dictionnaire complet des 34 mesures, avec définitions, périmètres, formats et ambiguïtés signalées, est dans [DICTIONNAIRE_KPI.md](DICTIONNAIRE_KPI.md). Le tableau ci-dessous reste le résumé des mesures principales.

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

## Pages (format 1280 × 720)

| Page | Question posée | Contenu |
|---|---|---|
| Accueil | À quoi sert le rapport ? | Titre, objectifs, concepteur, bouton vers l'Overview |
| Overview | Où en est le parc ? | 4 KPI, composition (catégorie puis famille), statuts, localisation, points d'attention |
| Priorités | Où agir ? | Disponibilité par famille, matrice localisation × statut, fiabilité des données, engins non disponibles |
| Analyse du parc | Quel engin ? | 6 filtres, réinitialisation, tableau avec statut coloré, bouton « Voir la fiche » |
| Fiche engin (masquée) | Que sait-on de lui ? | Page d'extraction (drill-through) sur le numéro de parc |

`Non disponibles` = engins avec un statut différent de `Disponible`. La maintenance en est un sous-ensemble.

Écarts avec la maquette : pas de carte géographique (aucune coordonnée), pas de photo par engin, de prochaine maintenance ni d'historique (colonnes absentes). La composition est en barres car le nombre de familles n'est pas borné.

## Mesures ajoutées

Les mesures portent leur description (`///`) dans `Parc_Engins.tmdl` : dossiers 02 à 07.

## Thème et images

`StaticResources/RegisteredResources/` contient le thème `SETRAG.json`, les icônes, ainsi que `logo.png` et `photo.png`, découpés dans la maquette. Ce sont des images provisoires, à remplacer par les fichiers officiels en gardant les mêmes noms.

## Contrôle des données au 28/12/2026

La liste chargée contient 1 seul élément (`Title` = Test).

## Contrôles à effectuer dans Power BI Desktop

1. Ouvrir le fichier PBIP et vérifier l'absence d'erreur de chargement TMDL.
2. Actualiser la liste SharePoint avec les autorisations de l'utilisateur.
3. Contrôler les valeurs distinctes de Statut, Catégorie, Famille et Localisation.
4. Vérifier les doublons de Title et les champs vides.
5. Vérifier la mesure Dernière Actualisation et son affichage UTC.
6. Valider les mesures sur des lignes d'engins connues.
7. Enregistrer depuis Power BI Desktop et contrôler le diff PBIP avant publication.

Aucun test de rendu dans Power BI Desktop n'a été effectué.

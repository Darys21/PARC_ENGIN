# Proposition — historique de statuts et modèle en étoile

Proposition de design, pas une implémentation. Elle décrit ce qu'il faudrait
pour passer du suivi d'état courant à l'analyse de disponibilité dans le
temps, et les décisions métier à trancher avant de construire.

## Point de départ

Le modèle actuel est une table plate d'état courant : une ligne par engin,
écrasée à chaque actualisation. Il répond bien à « où en est le parc
maintenant ». Il ne peut pas répondre à « le taux de disponibilité
s'améliore-t-il », « combien de temps un engin reste-t-il en maintenance »,
ni « quelle famille tombe le plus souvent en panne », faute d'historique.
Les métadonnées SharePoint Créé et Modifié ne sont pas un historique de
statuts.

## Processus et grain cible

Deux processus distincts, deux faits, à ne pas mélanger :

1. **Événements de statut.** Grain : un changement de statut d'un engin, à
   une date et heure. C'est le fait qui rend la disponibilité analysable
   dans le temps et les durées de maintenance mesurables.
2. **Photographie quotidienne du parc.** Grain : un engin, un jour, avec son
   statut du jour. C'est le fait qui rend les taux quotidiens et mensuels
   simples et robustes, sans recalculer des intervalles en DAX.

Commencer par les événements si la source peut les produire ; ajouter la
photographie si les taux dans le temps deviennent le besoin principal. Les
locations et les besoins, déjà construits par le script Python mais non
chargés dans le modèle, sont deux autres processus, avec leurs propres
grains, à brancher ensuite sur les mêmes dimensions.

## Dimensions proposées

- **Dim_Engin** : numéro de parc, catégorie, famille, marque, modèle,
  fournisseur. Historiser les attributs qui changent (localisation,
  fournisseur) seulement si le métier veut relire le passé tel qu'il était.
- **Dim_Date** : calendrier métier unique, borné aux données, partagé avec
  les autres rapports au lieu des tables de dates automatiques actuelles.
- **Dim_Statut** : nomenclature canonique unique, avec regroupements
  (disponible, non disponible, maintenance, rebut) définis une seule fois.
- **Dim_Localisation** : site ou canton, partagée avec ralentissements et
  inspections pour rendre les chiffres comparables entre rapports.

Le fait événements porte : clé engin, clé date, ancien statut, nouveau
statut, et si disponible la cause et l'action en cours. Le fait
photographie porte : clé engin, clé date, clé statut, clé localisation, et
un indicateur disponible à 0 ou 1 pour des moyennes simples.

## Source d'historique nécessaire

Il faut une source qui conserve les changements, ce que la liste d'état
courant ne fait pas. Options, de la plus simple à la plus lourde :

1. **Journal applicatif** : l'application de saisie écrit une ligne
   d'événement à chaque changement de statut. Le plus propre, suppose de
   toucher l'application.
2. **Photographie planifiée** : un flux quotidien copie l'état courant dans
   une table d'historique datée. Aucun changement d'application, granularité
   au jour, les changements intra-journée sont perdus.
3. **Versions SharePoint** : reconstruire les changements depuis l'historique
   de versions des éléments. Fragile, à réserver à un rattrapage ponctuel.

## Décisions métier à trancher

1. Quelle question historique compte en premier : tendance de disponibilité,
   durées de maintenance, ou fiabilité par famille ? Elle choisit le fait à
   construire en premier.
2. Granularité acceptée : événement à l'heure, ou photographie au jour ?
3. Nomenclature de statuts canonique : qui la possède, et « maintenance »
   sans précision veut-elle vraiment dire Maintenance CD ?
4. Date_CD_LD : quel est son sens métier et son format réel ? Sans réponse,
   elle reste hors du modèle temporel.
5. Rétention : combien d'années d'historique conserver, et qui y a accès ?
   L'historique nominatif des actions et observations pose une question de
   diffusion différente de l'état courant agrégé.
6. Les locations et besoins entrent-ils dans le même modèle sémantique, ou
   restent-ils un rapport séparé sur dimensions partagées ?

## Ordre de construction suggéré

1. Trancher les décisions 1 à 4.
2. Mettre en place la source d'historique choisie et la laisser accumuler.
3. Construire Dim_Date, Dim_Statut, Dim_Engin, puis le fait choisi, à côté
   du modèle actuel, sans casser les 5 pages existantes.
4. Ajouter une page analytique séparée pour l'historique, au lieu de mélanger
   opérationnel et analytique sur les mêmes pages.
5. Réconcilier : le dernier état de l'historique doit redonner exactement
   les KPI d'état courant du dictionnaire.

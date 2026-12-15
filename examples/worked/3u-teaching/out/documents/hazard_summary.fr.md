# Synthèse des dangers (trame)

Mission : GenCube worked example: 3U teaching mission (worked-3u-teaching), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Trame de la synthèse des dangers de la plateforme. Les causes et les moyens de maîtrise sont génériques ; la clôture se fait mission par mission. C'est un projet destiné au processus de sécurité du fournisseur et il ne décide rien à sa place.

| Danger | Cause | Maîtrise | Vérification | Clôture |
|---|---|---|---|---|
| Batterie : court-circuit, surcharge, emballement thermique | Défaut de cellule ou de batterie, défaut du chargeur, harnais endommagé | Circuit de protection, inhibitions entre la batterie et le bus, tri du lot de cellules, énergie stockée maintenue dans les limites indiquées | Recette de la batterie ; Vérification des inhibitions | ouverte |
| Émission radio avant la séparation ou juste après | Mise sous tension prématurée, défaut logiciel | Trois inhibitions indépendantes de l'émission ; aucun signal avant 45 minutes au moins après le déploiement | Vérification des inhibitions ; Essai fonctionnel final | ouverte |
| Libération prématurée d'un élément déployable | Défaut du circuit de libération, défaut logiciel, vibrations | Trois inhibitions indépendantes ; retenue assurée par le satellite et jamais par le déployeur ; attente de 30 minutes après le déploiement | Essais de libération des éléments déployables ; Vérification des inhibitions | ouverte |
| Rupture de structure ou perte de pièces | Charges de lancement, fixations desserrées | Qualification de la plateforme, vibrations de recette de chaque unité, dispositif de freinage sur chaque fixation | Vibrations aléatoires, qualification ; Charge quasi statique ; Vibrations aléatoires, recette | ouverte |
| Dégazage et matériaux soumis à restriction | Matériaux non métalliques à forte perte de masse, revêtements soumis à restriction | Liste des matériaux dans les limites, étuvage si le fournisseur le demande | Étuvage sous vide thermique | ouverte |
| Systèmes sous pression et propulsion | Aucun : la conception n'emporte ni propulsion ni réservoir sous pression. |  |  | conforme |
| Champ magnétique hors de l'enveloppe | Magnétocoupleurs, aimants des roues | Équipements hors tension dans le déployeur ; champ passif limité à 0,5 gauss au-dessus du champ terrestre (CDS 2.1.8) | inspection et analyse | ouverte |

## Dangers de la charge utile

Les dangers de la charge utile sont propres à la mission et sont ajoutés par l'équipe de mission.

## Processus

Le fournisseur de lancement ou le champ de tir fixe la forme, les phases et les preuves de clôture. Cette trame correspond aux données de sécurité d'un lancement en vol libre ; un déploiement depuis l'ISS passe par des revues de sécurité par phases, que cette version ne traite pas.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Avis : les renseignements de ce document sur les règles, les licences et l'exportation ne sont pas garantis. Ils doivent être vérifiés auprès de l'autorité concernée. Les dépôts et documents de sécurité qui en sont tirés sont des projets soumis à l'appréciation de l'autorité de régulation ou du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.

# Description de la batterie et des inhibitions

Mission : GenCube worked example: 3U teaching mission (worked-3u-teaching), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Projet de description de la batterie et des inhibitions électriques, destiné aux données de sécurité du fournisseur de lancement. Les champs absents de la conception sont marqués à compléter.

## Batterie

| Grandeur | Valeur | Base |
|---|---|---|
| Classe de tension de la batterie | deux cellules en série (2S) | profil GC-A |
| Tension du bus batterie | 6 - 8.4 V | profil GC-A |
| Capacité de la batterie | 28,8 Wh | extrait, pas encore vérifié dans le document |
| Énergie stockée inférieure ou égale à 100 Wh | oui | 6U CubeSat Design Specification 3.1.5 (extrait) |
| Énergie stockée inférieure ou égale à 80 Wh | oui | JSC 20793 Rev D : au-delà, la propagation de l'emballement thermique doit être évaluée pour l'ISS (extrait) |
| Chimie, fabricant et modèle des cellules | à compléter | fiche technique du fabricant |
| Nombre et agencement des cellules | à compléter | fiche technique du fabricant |
| Protections : surcharge, décharge profonde, court-circuit, déséquilibre des cellules | à compléter | CDS Rev 14.1, 2.3.6 |

## Inhibitions et temporisations

Exigences de la CubeSat Design Specification auxquelles la description doit répondre, avec les preuves restant à joindre.

| Clause | Exigence | Preuve |
|---|---|---|
| 2.3.1 | Hors tension de la livraison au déploiement | schéma et rapport d'essai à joindre |
| 2.3.2 | Au moins un interrupteur de déploiement, actionné tant que le satellite est intégré | schéma et rapport d'essai à joindre |
| 2.3.4 | La goupille à retirer avant le vol coupe toute l'alimentation lorsqu'elle est en place | schéma et rapport d'essai à joindre |
| 2.3.6 | Protection du circuit de batterie contre le déséquilibre des cellules | schéma et rapport d'essai à joindre |
| 2.3.7 | Trois inhibitions indépendantes de l'émission radio ; une temporisation ne compte pas | schéma et rapport d'essai à joindre |
| 2.3.8 | Trois inhibitions indépendantes des éléments déployables | schéma et rapport d'essai à joindre |
| 2.4.4 | Les éléments déployables attendent au moins 30 minutes après le relâchement de l'interrupteur de déploiement | schéma et rapport d'essai à joindre |
| 2.4.5 | Aucun signal produit ni émis avant 45 minutes au moins après le déploiement | schéma et rapport d'essai à joindre |

Clauses telles que relevées dans CubeSat Design Specification Rev 14.1, February 2022 (extrait ; vérifier les numéros de clause dans le document).

## Règles de la plateforme

- Les lignes d'inhibition passent uniquement par harnais. Une carte d'adaptation ne porte aucune fonction d'inhibition.
- Le nombre, l'effort et la position des interrupteurs suivent le déployeur ; un déploiement depuis l'ISS demande trois interrupteurs sur des inhibitions indépendantes, dont une sur le retour de masse.
- Les temporisations repartent de zéro quand un interrupteur de déploiement est de nouveau enfoncé.

Harnais de la conception sans classe de port, qui portent les lignes d'interrupteur et d'inhibition :

| Harnais | De | Vers | Remarque |
|---|---|---|---|
| W-inhibits | switches | eps | Les lignes des interrupteurs à retirer avant le vol, de séparation et de coupure passent par le harnais vers le système d'alimentation. Aucun adaptateur ne porte de fonction d'inhibition (décision du responsable). |

## Données de fabricant à téléverser

Le câblage des inhibitions et les limites électriques des équipements de puissance ne figurent pas au catalogue public. À téléverser :

- eps : plages de tension et limites de courant (electrical_limits)
- eps : câblage des interrupteurs d'arrêt, de retrait avant vol et de séparation (inhibits)

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.

# Procédures de mise en service et de contrôle avant accouplement

État : **non fabriqué, non vérifié, pas pour le vol**. Ces procédures ont été écrites avec les conceptions et n'ont jamais été appliquées à du matériel. Tout seuil marqué « valeur de travail » est un point de départ à revoir par la personne responsable du banc. Elles ne remplacent ni les consignes de manipulation du fabricant d'une carte, ni les règles de sécurité d'un laboratoire.

## 1. Avant tout accouplement

1. Porter un bracelet relié à la terre (prise `J_ESD`) et travailler sur un tapis dissipateur relié au goujon de châssis `J_GRP`.
2. Lire la fiche de la carte : `gencube data status --part ID`. Noter les groupes de données manquants. Une carte dont le brochage est absent ou partiel est mesurée broche par broche à l'étape 3 avant de voir une alimentation.
3. Examiner la carte : type de connecteur et longueur des queues sous la carte (une queue de plus de 6,35 mm demande une entretoise d'emplacement réglée pour elle), liaisons d'option ou ponts de soudure posés, dommages. Photographier les deux faces.
4. Reporter le numéro de série et les choix d'option sur la fiche de relevé (section 8).

## 2. Mesures hors tension sur la carte seule

Employer un multimètre dont le calibre de résistance applique moins de 1 V, afin qu'aucune diode de protection ne conduise. La carte repose sur le tapis, reliée à rien.

| N° | Mesure | Entre | Relever | Ce qu'indique la lecture |
|---|---|---|---|---|
| M1 | Résistance, puis capacité | chaque trou de fixation et le 0 V de la carte (H2-29) | ohms, nanofarads | classe de masse : moins de 1 ohm, liaison directe ; 100 kilohms ou plus avec une capacité, liaison souple ; hors calibre sans capacité, isolé. Valeurs de travail, tirées des définitions de classes de la note de recherche 11. Tout autre cas est noté inconnu et discuté avant le montage |
| M2 | Résistance | H2-29 et chacune de H2-30, H2-31, H2-32 | ohms | quelles broches de masse du noyau forment un seul réseau. H2-31 est une masse analogique distincte sur certaines cartes |
| M3 | Résistance | le 0 V et chacune des 104 broches | ohms | autres broches de masse (moins de 1 ohm) ; comparer au brochage |
| M4 | Résistance | les deux broches de chaque rail (H2-25/26, H2-27/28, H2-45/46) | ohms | si la carte réunit la paire |
| M5 | Résistance | les broches I2C (H1-41, H1-43, H1-21, H1-23) et les broches 3,3 V et 5 V de la carte | ohms | résistances de tirage présentes sur la carte, et vers quel rail |
| M6 | Résistance | H1-1 et H1-3 | ohms | environ 120 ohms : une terminaison CAN est montée sur la carte |
| M7 | Résistance | chaque broche de rail et le 0 V, dans les deux polarités | ohms | un court-circuit ou un composant de protection inversé |

Inscrire M1 comme classe de masse de la pièce, M5 et M6 comme résistances de tirage et terminaison présentes. Si une lecture contredit la fiche de pièce, arrêter : la fiche ou l'option de la carte est fausse.

## 3. Préparation du banc

1. Toutes les liaisons d'emplacement retirées. Liaisons d'alimentation `FEED.*` retirées. Liaisons de terminaison et de tirage retirées. Liaisons `MHL` et `MHR` retirées. Commutateurs d'alimentation ouverts. Liaison `GRP` posée.
2. Sans rien de monté, contrôler au multimètre : chaque broche d'emplacement ouverte par rapport à ses voisines sur un échantillon de broches ; 0 V au châssis sous 1 ohm ; `GRP` ouverte, 0 V au châssis ouvert ; reposer `GRP`.
3. Brancher les alimentations du banc avec leurs propres limites de courant réglées. Poser les liaisons d'alimentation. Contrôler les trois rails en `TPB` par rapport au profil : batterie de 6,0 à 8,4 V pour GC-A, 5 V et 3,3 V dans les 5 % que le profil prend pour hypothèse.
4. Régler la limite de chaque commutateur d'emplacement sur le maximum indiqué pour la carte plus une marge, jamais au-dessus des charges indiquées du banc (3 A sur la batterie, 2 A sur le 5 V et sur le 3,3 V).

## 4. Montage d'une carte et première mise sous tension

Une carte à la fois. Les liaisons de l'emplacement sont encore retirées.

1. Monter la carte sur les entretoises de l'emplacement. Mesurer le réseau de trous `Sn_MH` par rapport au 0 V de la carte à travers le champ de brassage : la lecture doit reproduire M1. Laisser `MHLn` et `MHRn` retirées, sauf indication contraire du schéma de masse de la mission ; poser alors la liaison RC, et la liaison directe seulement pour la carte qui porte le point de référence de masse.
2. Poser les liaisons de masse de l'emplacement : `CJn.H2-29`, `H2-30`, `H2-32`, et `H2-31` seulement si M2 l'a montrée sur le même réseau.
3. Carte alimentée par l'épine dorsale : commutateur d'emplacement ouvert, poser les deux liaisons d'un rail. Fermer ce rail. Lire courant et tension sur le moniteur de l'emplacement. Le courant attendu est le courant de repos indiqué pour la carte. Un courant à la limite impose de couper et de chercher la cause. Recommencer pour le rail suivant. La batterie en dernier.
4. Carte qui alimente les rails (système d'alimentation) : ne pas encore poser ses liaisons de rail. L'alimenter selon les consignes de son fabricant (batterie ou simulateur sur son propre connecteur, harnais d'inhibition sur `J_INH` si elle a des entrées d'interrupteur). Mesurer ses broches de sortie sur le champ de brassage. Comparer les broches de batterie à la classe du profil. Seule une carte dont les sorties correspondent au profil reçoit ses liaisons de rail ; employer alors les liaisons `SRCn` et retirer la liaison `FEED` correspondante, afin que deux sources ne partagent jamais un rail.
5. Carte sous tension, mesurer chacun des 104 picots de brassage par rapport au 0 V et relever la tension. Une tension sur une broche hors noyau signale une alimentation ou un signal piloté à cet endroit ; elle doit concorder avec le brochage. Cette liste alimente le fichier de montage d'adaptateur de la carte.
6. Couper. Laisser la carte montée.

## 5. Raccordement des bus

1. I2C : compter les jeux de résistances de tirage trouvés en M5 sur toutes les cartes montées. Le profil en veut un par bus. Si aucune carte n'en porte, poser le jeu du banc (`PU.A.*` ou `PU.B.*`). Si plusieurs cartes en portent, calculer la valeur en parallèle avant de poursuivre ; la note de recherche 11 donne 967 ohms comme valeur la plus basse sous 3,3 V.
2. Poser les deux liaisons I2C de chaque carte. Sous tension, les deux lignes sont au repos au niveau haut du rail de tirage.
3. CAN : hors tension, poser les liaisons CAN des cartes et les terminaisons du banc jusqu'à lire environ 60 ohms entre H et L en `TPB` : deux terminaisons en tout, celles trouvées en M6 comprises.
4. Toute autre ligne (UART, impulsion par seconde, validations) : brasser un cordon à la fois depuis le champ de brassage, les deux cartes hors tension ; mettre sous tension ; contrôler les niveaux avant d'ajouter le cordon suivant.

## 6. Une carte vierge d'adaptation montée

Avant qu'une carte vierge montée rencontre une carte :

1. Lancer `python -m gencube.hw --lang fr build MONTAGE.yaml` avec la fiche de pièce. Ne réaliser qu'un fichier qui ne renvoie aucune erreur et n'est pas marqué incomplet.
2. Après soudure, essai de continuité d'après le rapport : chaque position à poser fermée, chaque position à retirer ouverte, chaque broche supérieure sur le réseau que donne le rapport. Puis chaque rail par rapport à chaque autre rail et au 0 V : ouvert. Puis chaque broche d'inhibition de la carte, sur le connecteur supérieur : ouverte par rapport à tout.
3. Monter la carte vierge seule sur un emplacement du banc, liaisons du noyau posées. Alimenter l'emplacement. Le connecteur supérieur doit présenter les tensions du noyau sur les broches du noyau et sur les broches reliées, et rien ailleurs.
4. Monter la carte sur la carte vierge et reprendre la section 4 à l'étape 3.

## 7. Interrupteurs d'inhibition

Les trois interrupteurs du banc n'atteignent que `J_INH`. Les câbler au système d'alimentation en essai par un harnais fait pour ce système, selon le schéma d'interrupteurs de son fabricant. Ne jamais brasser une borne d'interrupteur d'une carte dans le champ de brassage ni vers l'épine dorsale. Essai : les trois interrupteurs ouverts, les sorties du système d'alimentation sont coupées.

## 8. Fiche de relevé

| Élément | Valeur |
|---|---|
| Identifiant de pièce, numéro de série, choix d'option | |
| M1 par trou : ohms, nanofarads ; classe attribuée | |
| M2 à M7 | |
| Emplacement, limites de commutateur réglées | |
| Courant de repos par rail à la première mise sous tension | |
| Tension de chacune des 104 broches, carte sous tension | |
| Jeux de tirage et terminaisons sur le bus après raccordement | |
| Écarts par rapport à la fiche de pièce | |
| Nom, date | |

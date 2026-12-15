# Campagne d'essais

Mission : Engineering example 1U (eng-example-1u), référence version 0.1, 1U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Essais de la voie de qualification de flotte avec leurs niveaux. Chaque niveau provient des tables de fournisseurs de lancement de data/providers, avec sa source et son niveau de confiance. Vérifier chacun dans le document en vigueur du fournisseur et dans le document de contrôle des interfaces de la mission avant l'essai.

Voie : qualification de flotte. Une unité de qualification est construite et essayée une fois pour la plateforme et ne vole jamais ; chaque unité de vol subit des essais de recette.

Fournisseur de lancement : Exolaunch (déployeur EXOpod Nova) (source : EXOpod Nova User Manual, Rev 1.2, June 2024 ; extrait, pas encore vérifié dans le document)

Les niveaux d'environnement sont repris de : SpaceX Rideshare Payload User's Guide, Version 11, July/August 2026.

## Qualification de la plateforme (une fois, sur l'unité de qualification)

Ces essais relèvent de la plateforme. Ils sont réalisés une fois sur une unité de qualification identique à la fabrication de vol.

| N° | Essai | Relève de | Niveau | Durée | Source du niveau | Demandé par | Confiance |
|---|---|---|---|---|---|---|---|
| 1 | Essai fonctionnel avant et après chaque environnement | qualification de la plateforme | Essai fonctionnel complet, avec l'enchaînement des modes d'une journée type | - | NASA CubeSat 101; CDS Rev 14.1, 3.5.1 | CDS 3.5.1 | extrait, pas encore vérifié dans le document |
| 2 | Recherche des fréquences propres | qualification de la plateforme | Balayage sinus à bas niveau ; premier mode nettement au-dessus de 115 Hz | un balayage par axe | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX 6.7.1; J-SSOD; Arianespace | calculé |
| 3 | Vibrations aléatoires, qualification | qualification de la plateforme | 14,5 g eff. ; points de cassure en g2/Hz : 20 Hz: 0,057, 50 Hz: 0,16, 800 Hz: 0,16, 1350 Hz: 0,056, 2000 Hz: 0,056 | 180 s par axe | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX Table 6-2; GEVS Table 2.2-2; LSP-REQ-317.01B | calculé |
| 4 | Vibrations sinusoïdales | qualification de la plateforme | 5,0 g, de 5 à 125 Hz | 2 octaves par minute | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | Arianespace manuals | calculé |
| 5 | Charge quasi statique | qualification de la plateforme | 21,3 g selon tout axe, par salve sinus ou par analyse avec un modèle vérifié par essai | chaque axe | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX Table 4-1; Arianespace | calculé |
| 6 | Choc | qualification de la plateforme | Spectre de réponse au choc, Q = 10 : 100 Hz: 70,5 g, 2000 Hz: 2100 g, 10000 Hz: 2100 g | 3 chocs par axe | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX; Arianespace | calculé |
| 7 | Cyclage en vide thermique | qualification de la plateforme | de -34 à 71 degC | 27 cycles | GenCube research note 03, section 5: enveloping requirements table, 2026-12-15 | SpaceX Table 6-2; ECSS-E-ST-10-03C | calculé |
| 8 | Vérification des inhibitions | qualification de la plateforme | Chaque inhibition montre qu'elle coupe son circuit ; ni alimentation ni émission en configuration de lancement ; temporisations vérifiées ; état de charge de vol | - | CDS Rev 14.1, 2.3.7 and 2.3.8; SpaceX RPUG v11, 6.7.7 | CDS 2.3.7, 2.3.8; SpaceX 6.7.7 | extrait, pas encore vérifié dans le document |
| 9 | Compatibilité électromagnétique | qualification de la plateforme | Marge de 6 dB par essai ou de 12 dB par analyse | - | SpaceX RPUG v11, Table 6-2 | SpaceX Table 6-2 | extrait, pas encore vérifié dans le document |
| 10 | Essais de libération des éléments déployables | qualification de la plateforme | Libération de chaque élément déployable de sa retenue ; attente de 30 minutes vérifiée | - | CDS Rev 14.1, 2.2.4 and 2.4.4 | CDS 2.2.4, 2.4.4 | extrait, pas encore vérifié dans le document |

Les niveaux de qualification sont l'enveloppe proposée dans la note de recherche 03, calculée à partir des tables de fournisseurs. Cette enveloppe est une proposition à confirmer par le responsable ; elle ne tient pas compte de la transmissibilité du déployeur.

Le spectre d'enveloppe (14,5 g eff.) couvre le spectre de qualification du fournisseur choisi (7,9 g eff.) à chaque point de cassure.

## Recette de chaque unité de vol

Ces essais sont réalisés sur chaque unité de vol, dans cet ordre.

| N° | Essai | Relève de | Niveau | Durée | Source du niveau | Demandé par | Confiance |
|---|---|---|---|---|---|---|---|
| 1 | Essai fonctionnel initial | chaque unité de vol | Essai fonctionnel complet, avec l'enchaînement des modes d'une journée type | - | NASA CubeSat 101; CDS Rev 14.1, 3.5.1 | NASA CubeSat 101; Nanoracks | extrait, pas encore vérifié dans le document |
| 2 | Balayage de signature avant vibrations | chaque unité de vol | Balayage sinus à bas niveau avant et après l'essai aléatoire ; décalage de fréquence inférieur à 10 % ; premier mode au-dessus de 40 Hz | un balayage par axe | SpaceX Rideshare Payload User's Guide v11, 6.7.1 | SpaceX 6.7.1 | extrait, pas encore vérifié dans le document |
| 3 | Vibrations aléatoires, recette | chaque unité de vol | 5,57 g eff. ; points de cassure en g2/Hz : 20 Hz: 0,01, 50 Hz: 0,015, 700 Hz: 0,015, 800 Hz: 0,03, 925 Hz: 0,03, 2000 Hz: 0,00644 | 60 s par axe | SpaceX Rideshare Payload User's Guide, Version 11, July/August 2026, Table 4-6, maximum predicted environment (P95/50), all axes | SpaceX Table 6-2; CDS 3.5.1; Arianespace; Nanoracks; JAXA | extrait, pas encore vérifié dans le document |
| 4 | Balayage de signature après vibrations | chaque unité de vol | Balayage sinus à bas niveau avant et après l'essai aléatoire ; décalage de fréquence inférieur à 10 % ; premier mode au-dessus de 40 Hz | un balayage par axe | SpaceX Rideshare Payload User's Guide v11, 6.7.1 | SpaceX 6.7.1 | extrait, pas encore vérifié dans le document |
| 5 | Vérification des inhibitions | chaque unité de vol | Chaque inhibition montre qu'elle coupe son circuit ; ni alimentation ni émission en configuration de lancement ; temporisations vérifiées ; état de charge de vol | - | CDS Rev 14.1, 2.3.7 and 2.3.8; SpaceX RPUG v11, 6.7.7 | SpaceX 6.7.7; Nanoracks NR-NRCSD-S0003 | extrait, pas encore vérifié dans le document |
| 6 | Essai fonctionnel après vibrations | chaque unité de vol | Essai fonctionnel complet, avec l'enchaînement des modes d'une journée type | - | NASA CubeSat 101; CDS Rev 14.1, 3.5.1 | NASA CubeSat 101; Nanoracks | extrait, pas encore vérifié dans le document |
| 7 | Étuvage sous vide thermique (si le fournisseur le demande) | chaque unité de vol | Au moins 70 degC pendant au moins 3 h sous vide ; à défaut 60 degC pendant 6 h | palier de 3 h, un cycle | NASA LSP-REQ-317.01 Rev B, 30 January 2014 | LSP-REQ-317.01B Table 1; CDS 3.2 | extrait, pas encore vérifié dans le document |
| 8 | Recette de la batterie (si le fournisseur le demande) | chaque unité de vol | Tension à vide, masse, capacité, résistance interne, examen visuel ; vibrations et vide si le fournisseur le demande | - | JSC 20793 Rev D, crewed space vehicle battery safety requirements | JSC 20793; NASA CSLI | extrait, pas encore vérifié dans le document |
| 9 | Mesure de la masse, du centre de gravité et des rails | chaque unité de vol | Masse comparée à la limite de 2,50 kg ; centre de gravité à moins de 2/2/2 cm du centre géométrique ; masse finale connue à 5 % ; dimensions des rails sur la fiche du fournisseur | - | EXOpod Nova User Manual Rev 1.2, June 2024 | CDS 2.2.10, 2.2.11; Exolaunch Nova manual; SSMS manual | extrait, pas encore vérifié dans le document |
| 10 | Vérification d'ajustement | chaque unité de vol | Vérification d'ajustement virtuelle avec le modèle CAO simplifié, mesure des rails sur l'unité assemblée, puis vérification physique dans le déployeur ou un déployeur d'essai | - | EXOpod Nova User Manual, Rev 1.2, June 2024, Nova manual 2.3.1 | CDS 2.4.7; Exolaunch; Nanoracks | extrait, pas encore vérifié dans le document |
| 11 | Essai fonctionnel final | chaque unité de vol | Essai fonctionnel complet, avec l'enchaînement des modes d'une journée type | - | NASA CubeSat 101; CDS Rev 14.1, 3.5.1 | NASA CubeSat 101 | extrait, pas encore vérifié dans le document |
| 12 | Vibrations de pénalité (après reprise ou démontage) | chaque unité de vol | 5,57 g eff. ; points de cassure en g2/Hz : 20 Hz: 0,01, 50 Hz: 0,015, 700 Hz: 0,015, 800 Hz: 0,03, 925 Hz: 0,03, 2000 Hz: 0,00644 | 30 s par axe | SpaceX Rideshare Payload User's Guide, Version 11, July/August 2026, Table 4-6, maximum predicted environment (P95/50), all axes | SpaceX; CDS 3.5.2 | extrait, pas encore vérifié dans le document |

Le niveau du fournisseur est inférieur au spectre minimal de contrôle de fabrication (6,8 g eff.) sur une partie de la bande. L'enveloppe des deux donne 7,07 g eff. Le responsable décide si la plateforme applique ce plancher ; la table indique le niveau du fournisseur.

Les spectres des fournisseurs sont définis à la base du déployeur. Les niveaux devraient provenir d'essais dans le déployeur intégré ; sinon, le rapport doit le signaler.

## Maîtrise de la configuration

La voie de flotte ne tient que si chaque unité de vol est de la même conception que l'unité de qualification. Consigner pour chaque numéro de série si sa configuration correspond.

Une charge utile propre à la mission modifie la fabrication. Il faut justifier auprès du fournisseur que l'unité reste de la même conception que l'unité de qualification, ou le montrer par une qualification complémentaire.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.

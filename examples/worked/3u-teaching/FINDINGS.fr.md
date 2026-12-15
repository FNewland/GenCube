# Exemple détaillé, mission 3U d'enseignement : constats

English: [FINDINGS.md](FINDINGS.md). Comment l'exécuter : [RUN.fr.md](RUN.fr.md).

Cette page lit les fichiers de `out/` et rien d'autre. Chaque nombre ci-dessous se retrouve dans le fichier nommé à côté. Tout relève de l'analyse et de la conception sur papier : rien n'a été construit, alimenté, mesuré ni essayé sur du matériel. Un résultat « conforme » signifie qu'une description entre dans une table calculée sous des hypothèses déclarées. Les dépôts sont des ébauches que l'autorité de réglementation évaluera, et les informations sur les règles, les licences et l'exportation ne sont pas garanties et doivent être vérifiées auprès de l'autorité concernée.

Les fichiers cités ont une version française à côté de la version anglaise (`.fr.md`, `.fr.txt`, dossiers `fr/`).

## La mission

Un 3U sur le profil d'épine dorsale GC-A (empilement PC/104, bus batterie à deux éléments de 6,0 à 8,4 V), héliosynchrone à 450 km, sans propulsion, sans récepteur GNSS, sans viseur d'étoiles, lancé en lancement partagé en vol libre, sous licence canadienne. Les pièces sont celles de la configuration de référence 3U. L'ordinateur et la radio sont des cartes de matériel ouvert dont les tables de broches sont publiques. Le système d'alimentation, la carte de magnétocoupleurs, les capteurs solaires et l'antenne sont des pièces commerciales connues ici par leurs seules données de base. La caméra en charge utile est une allocation confiée à une équipe, pas une conception.

## Altitude

L'altitude a été choisie dans la table de durée de vie de `gencube.analysis` (`out/analysis/altitude_trade.txt`), pour une masse avec provision de 3,513 kg et un coefficient balistique de 40,9 kg/m2. La limite de retrait consignée pour la décision SMSE-009-26 d'ISDE est de cinq ans ; la durée de mission prévue est de 0,5 an.

| Altitude | Temps de décroissance, activité solaire faible | Moyenne | Forte | Cas faible dans les 5 ans | Cas fort couvrant 0,5 an |
|---|---|---|---|---|---|
| 400 km | 1,26 a | 0,38 a | 0,20 a | oui | non |
| 450 km (retenue) | 3,99 a | 1,00 a | 0,45 a | oui | non |
| 460 km (interpolée) | 4,95 a | 1,19 a | 0,53 a | oui | oui |
| 475 km (interpolée) | 6,85 a | 1,56 a | 0,67 a | non | oui |
| 500 km | 11,77 a | 2,44 a | 0,98 a | non | oui |
| 550 km | 32,12 a | 5,67 a | 2,04 a | non | oui |

450 km est la plus haute altitude de la grille pour laquelle le temps de décroissance du cas d'activité faible reste sous la limite, avec 1,01 an de marge. Le prix se paie en durée de mission : dans le cas d'activité forte, le satellite retombe en 0,45 an, moins que les 0,5 an prévus, et l'outil le signale comme marginal. À 460 km les deux critères passent sur le papier, de 0,05 et 0,03 an. C'est trop mince pour s'y fier : la valeur est interpolée, et les constantes d'atmosphère du modèle sont marquées comme supposées. À 500 km la durée de mission tient dans les trois cas et la règle de retrait n'est respectée qu'aux activités moyenne et forte (11,77 ans à activité faible).

Le temps de décroissance croît avec le coefficient balistique : une construction plus lourde reste plus longtemps en orbite. Sept masses de cette conception sont supposées : cinq pièces, l'allocation de harnais et l'allocation de la charge utile. Refaire l'analyse quand elles seront pesées.

## Ce que montre l'exemple

Les résultats emploient cinq termes : conforme, marginal, non conforme, inconnu (une entrée manque), ne peut pas être vérifié.

| Vérification | Résultat | Le nombre derrière | Fichier de `out/` | Ce qu'une équipe doit définir, téléverser, mesurer ou décider ensuite |
|---|---|---|---|---|
| Complétude de la conception | inconnu | Incomplète : 77 éléments à définir ou à téléverser pour 10 pièces ; 0 erreur, 14 avertissements | `design/…design.fr.md` | Téléverser les données des fabricants pour le système d'alimentation, la carte de magnétocoupleurs, les capteurs solaires et l'antenne ; lire les dépôts ouverts pour les limites de l'ordinateur et de la radio |
| Signalements d'exportation | conforme | Aucune pièce signalée | `design/…design.fr.md` | Vérifier de nouveau auprès de l'autorité à chaque changement de pièce |
| Hauteur de l'empilement | conforme | Empilement de 86,8 mm et charge utile de 120,0 mm dans 320,5 mm utilisables ; 113,7 mm libres | `design/…design.fr.md` | Longueur utilisable de la structure choisie (la réserve de 20 mm aux extrémités est supposée) |
| Broches de l'empilement | ne peut pas être vérifié pour deux cartes sur quatre | Le système d'alimentation et la carte de magnétocoupleurs n'ont pas de table de broches publique. L'ordinateur et la radio reçoivent un montage d'adaptateur : 12 broches reliées chacun, 17 et 18 laissées ouvertes | `design/…design.fr.md`, `design/adapters/` | Téléverser les deux tables de broches |
| Montages d'adaptateur vérifiés sur les cartes vierges | ne peut pas être vérifié | Aucune erreur sur 1872 et 1835 cas de liaison unique ; 4 et 2 broches d'alimentation n'ont pas de tension enregistrée, donc les montages sont déclarés incomplets | `hw/` | Définir la plage de tension des broches 3,3 V de l'ordinateur et des broches de batterie de la radio |
| Adresses de bus, résistances de tirage, terminaisons | inconnu | Aucune adresse I2C enregistrée pour l'ordinateur ni la radio ; 0 jeu de résistances de tirage connu sur 1 nécessaire par bus ; 0 terminaison connue sur 2 | `design/…design.fr.md` | Les lire dans les conceptions des cartes et les enregistrer |
| Masse | conforme, sur des masses de travail | 3,011 kg de base, 3,513 kg avec provision, 41,4 % de marge par rapport aux 6,00 kg de la CubeSat Design Specification. Le rapport de conception seul répond inconnu (borne inférieure 1,225 kg, cinq pièces sans masse) | `documents/mass_budget.fr.md` | Peser ou téléverser les cinq masses supposées ; choisir un fournisseur pour la limite réelle |
| Centre de gravité | inconnu | Non calculé par les documents. La première estimation du configurateur, sur les masses en borne inférieure, donne 69,4 mm selon Z pour une limite de 70 mm | `documents/mass_properties_sheet.fr.md`, `design/…design.fr.md` | Propriétés de masse tirées de l'implantation mécanique |
| Puissance : production comparée à la charge | non conforme | 3,30 W produits le jour le moins favorable pour 3,47 W de charge avec provision (2,90 W sans) : -5,0 %, alors que la règle demande +20 %. Le réchauffeur de batterie (4,61 W en éclipse) n'est pas dans cette moyenne | `documents/power_budget.fr.md`, `documents/energy_budget.fr.md` | Décider la part de temps en vidage (voir les lacunes ci-dessous), ou des panneaux déployables ; mesurer les charges, qui sont toutes des valeurs provisoires |
| Énergie en éclipse | conforme | 4,22 Wh tirés, profondeur de décharge de 14,6 % sur 28,8 Wh, limite 30 % | `documents/energy_budget.fr.md` | Vérifier la capacité dans la fiche technique (valeur extraite) |
| Courant du bus batterie | conforme | 1,15 A à 6,0 V pour 4,0 A | `analysis/check.fr.txt` | Le courant admissible de 2,0 A par broche est supposé |
| Thermique, cas chaud | conforme | Puits à 24,5 degC ; carte la plus chaude à 35,1 degC pour 85 degC | `analysis/check.fr.txt` | Analyse à plusieurs nœuds pour l'attitude nadir |
| Thermique, cas froid, cartes | marginal | Puits à -41,1 degC pour -40 degC sur l'ordinateur, la carte de magnétocoupleurs et la radio | `analysis/check.fr.txt` | Analyse thermique ; plages de fonctionnement réelles des trois cartes |
| Thermique, cas froid, charge utile | non conforme | -41,1 degC pour -20 degC, il manque 26,1 K | `analysis/check.fr.txt` | Réchauffeur de charge utile ou analyse détaillée ; l'équipe de la charge utile fixe la plage réelle |
| Classe thermique des capteurs solaires | inconnu | Aucune classe enregistrée | `analysis/check.fr.txt` | Définir l'interface thermique des capteurs |
| Liaisons radio | conforme | Marges à 10 degrés d'élévation : UHF descendante 6,5 dB, UHF montante 24,7 dB, bande S descendante 14,6 dB, pour 3 dB demandés | `documents/link_budget.fr.md` | Valeurs de la radio et des antennes réelles ; une station réelle. Les valeurs de radio et de station sont celles des classes de référence |
| Volume de données | conforme | 835,8 Mbit par jour de capacité pour 525,9 Mbit produits : 59 % pour 50 % demandés. Contact de 17,4 minutes par jour à 45 degrés nord | `documents/data_budget.fr.md` | Site de la station ; volume de données de la charge utile |
| Retrait dans les cinq ans | conforme | 3,99 a à activité faible, 1,00 a à activité moyenne, 0,45 a à activité forte. La vérification réglementaire compte 3,49 a après la fin des opérations | `analysis/check.fr.txt`, `regulatory/fr/debris-check.md` | Vérifier la règle dans le texte de la décision ; masse mesurée |
| Durée de mission face à la décroissance | marginal | 0,45 a à activité forte pour 0,5 a prévu | `analysis/check.fr.txt` | Accepter le risque, raccourcir le plan, ou voler plus haut et rouvrir le dossier de retrait |
| Règles d'altitude et de taille | conforme | 450 km pour les 600 km au-dessus desquels la propulsion est exigée ; plus petite dimension de 10,0 cm, exactement sur la limite | `analysis/check.fr.txt` | Vérifier les deux dans la décision |
| Vérification des débris dans son ensemble | ne peut pas être vérifié | 7 règles sur 15 ne peuvent pas être vérifiées (probabilité de retrait, capacité d'évitement, évaluation de l'environnement, deux probabilités de collision, procédures de conjonction, inscription à un service de surveillance de l'espace) ; 2 sont respectées | `regulatory/fr/debris-check.md` | Utiliser un outil d'analyse des débris ; rédiger les procédures ; le profil d'organisation |
| Estimation de la dose de rayonnement | conforme | 1,40 krad par an ; estimation incertaine d'un facteur trois | `analysis/check.fr.txt` | Analyse de dose si l'orbite ou la durée change |
| Structure de l'empilement, modèle d'enveloppe | marginal, et analyse requise | Marges des tiges de 1,77 en flexion et 48,26 en traction. Premier mode latéral à 150 Hz pour les tiges seules pour une cible de 150 Hz, 374 Hz avec entretoises serrées. Marge de flèche des cartes de -0,88, d'après un modèle en borne inférieure | `analysis/check.fr.txt` | Essai modal ou attache intermédiaire ; appui central des cartes ou essai |
| Vérification de l'empilement, modèle mécanique | inconnu avec les masses du catalogue ; non conforme sans attache ; conforme avec une attache | Catalogue : 150 g supposés pour chacune des quatre cartes, incomplet. Masses de travail (554 g) : marge de joint de -0,58. Avec une attache à 41,1 mm : marges de joint de 0,99 et 0,27, premier mode d'au moins 1021 Hz | `mech/` | Peser les cartes ; fixer la hauteur de l'attache avec le fabricant de la structure |
| Campagne d'essais | niveaux inconnus | Aucun fournisseur choisi : la vibration des unités de vol se rabat sur le spectre minimal de contrôle de fabrication, 6,8 g eff. Enveloppe de qualification de 14,5 g eff. | `documents/test_campaign.fr.md` | Choisir le fournisseur ; rien n'a été essayé |
| Dossier de lancement | ébauches seulement | 32 livrables listés : 8 génériques, 9 hybrides, 15 propres à la mission ; 5 d'entre eux renvoient à l'une des 4 ébauches du dossier | `documents/launch_package.fr.md` | Le calendrier et les gabarits du fournisseur |
| Filière de licence | l'outil recommande une licence de développement | Filière amateur exclue par les données fournies ; licence standard possible ; ISDE décide. L'outil signale un point ouvert sur le spectre de télémesure et de télécommande | `regulatory/fr/route.md` | Interroger ISDE tôt |
| Calendrier des dépôts | conforme | Pour un lancement le 2029-06-15, en date du 2026-12-15, chaque étape peut encore commencer à temps. Le premier début au plus tard est le 2028-06-13 | `regulatory/fr/timeline.md` | La date de lancement est supposée ; aucun lancement n'est réservé |
| Dépôts | inconnu | 9 ébauches : 71 champs remplis, 213 manquants, 18 à rédiger par l'équipe, 11 sans objet ; 161 chemins à compléter | `regulatory/fr/index.md` | Profil d'organisation, fréquences, station sol, valeurs de débris. Les blancs restent des blancs |
| Recherche de fréquences | aucune fréquence choisie | Largeur de bande nécessaire de 15,36 kHz (15K4F1D) pour la télémesure et la télécommande, de 2000 kHz (2M00G1D) pour la liaison descendante en bande S. Les enregistrements d'occupation sont synthétiques | `spectrum/` | Importer des données d'occupation réelles dans le magasin privé ; choisir les bandes avec ISDE |
| Tables du logiciel de vol | inconnu | 6 équipements générés, tous les 6 sur des fiches synthétiques de remplacement ; la configuration est donc déclarée incomplète. 77 paramètres et 34 commandes dans le fichier XTCE ; 40 lignes de limites, toutes vides ; 3 points d'extension écrits à la main. C++ généré non compilé, FPP non vérifié | `fsw/fr/report.yaml` | Les fiches des équipements réels ; limites et actions ; une compilation F Prime |

Décompte par résultat, sur les 31 lignes : 12 conformes (dont une sur des masses de travail seulement), 3 marginales, 2 non conformes, 10 inconnues ou impossibles à vérifier, 1 qui change selon la passe (la vérification mécanique de l'empilement), et 3 sorties sans verdict (dossier de lancement, filière, recherche de fréquences).

## Décompte des valeurs inconnues et supposées

| Quoi | Nombre | Où |
|---|---|---|
| Éléments à définir ou à téléverser, listés par le configurateur | 77, pour 10 pièces | `design/…design.fr.md` |
| Vérifications d'enveloppe répondant inconnu | 3 (et 1 répondant analyse requise), sur 44 | `analysis/check.fr.txt` |
| Broches d'alimentation que le constructeur matériel n'a pas pu vérifier | 6 | `hw/` |
| Règles de débris qui ne peuvent pas être vérifiées | 7 sur 15 | `regulatory/fr/debris-check.md` |
| Champs de dépôt laissés vides | 213 manquants et 18 à rédiger, sur 313 | `regulatory/fr/index.md` |
| Équipements sur une fiche de remplacement | 6 sur 6 | `fsw/fr/report.yaml` |
| Lignes de limites sans limite ni action | 40 sur 40 | `fsw/fr/fdir_limits.yaml` |
| Valeurs marquées `confidence: assumed`, chacune avec une note | 44 : 37 dans `mission.yaml` (28 puissances par mode, 4 parts de temps, 3 allocations de charge utile, altitude, durée de mission) et 7 dans `engineering.yaml` (5 masses, allocation de harnais, blindage) | les deux fichiers d'entrée |
| Réglages simples marqués par un commentaire `assumed:` | 16 commentaires : 3 dans `mission.yaml`, 10 dans `engineering.yaml`, 3 dans `regulatory_inputs.yaml` | les trois fichiers d'entrée |
| Valeurs marquées extraites, pas encore vérifiées dans le document du fabricant | 3 dans `engineering.yaml` (capacité de la batterie, masse du système d'alimentation, masse d'un panneau) | `engineering.yaml` |

## Défauts de l'outil trouvés et corrigés en construisant l'exemple

Chacun a un essai.

| Défaut | Correction |
|---|---|
| `spectrum search --use` écrivait la date du jour ; sa sortie changeait donc chaque jour | `--today` fixe la date |
| `fsw mission` déclarait `incomplete: false` et « chaque équipement a une fiche » alors que tous les équipements étaient sur des fiches de remplacement | Une fiche de remplacement laisse désormais la configuration incomplète, dans `report.yaml`, dans le `README.md` de l'arborescence et sur la ligne de commande |
| `fsw mission` lisait `--lang` dans les arguments du processus et non dans ceux de son propre appel ; un appel depuis un programme l'ignorait | La langue vient des arguments de l'appel |
| `mech check-stack` écartait `--masses` sans rien dire quand un fichier de mission était donné | Les masses sont appliquées dans l'ordre des positions et nommées dans la sortie |
| Le configurateur prévoyait le câble coaxial de l'antenne vers l'ordinateur | Il va à la radio ; avec plusieurs radios l'extrémité reste à attribuer. Les trois rapports de référence ont été régénérés |
| La liste des harnais générée contenait 2 des 5 harnais du rapport de conception, et la description de la batterie disait qu'aucun harnais d'inhibition n'était listé | Les documents reprennent le plan de harnais du rapport de conception |

## Lacunes de l'outil consignées, non corrigées

1. Le configurateur ne lit pas le fichier d'ingénierie. Son rapport garde la masse (borne inférieure 1,225 kg), les classes thermiques et le centre de gravité comme inconnus, alors que les documents tirés de la même conception annoncent 3,011 kg. Une conception, deux états.
2. Rien ne compare la table des modes au temps de contact. La table des modes passe 0,10 de chaque orbite en vidage, soit 144 minutes par jour ; le bilan de données trouve 17,4 minutes de contact par jour avec une station. Le résultat de puissance ci-dessus repose sur le premier chiffre.
3. Le bilan de puissance laisse le réchauffeur de batterie hors de la moyenne sur l'orbite. Le bilan d'énergie le dit. Le réchauffeur consomme 4,61 W en éclipse.
4. Le bilan de liaison prend 437,0 MHz comme fréquence UHF provisoire et une classe de station nommée pour 435 à 438 MHz, une bande amateur, alors que la recommandation de filière exclut la filière amateur.
5. Deux modules jugent différemment les règles de retrait. Sur la probabilité de retrait, la vérification d'enveloppe répond conforme, parce que la rentrée naturelle ne dépend pas du fonctionnement du satellite, et la vérification réglementaire répond qu'elle ne peut pas être vérifiée, parce qu'aucune valeur n'a été saisie. Sur la règle des cinq ans, l'enveloppe compare tout le temps de décroissance (3,99 a) et la vérification réglementaire le temps après les opérations (3,49 a). La valeur réglementaire ne concorde avec l'analyse que si `--engineering` et `--design` sont donnés tous les deux ; sans le rapport de conception elle vaut 3,93 a, parce que les adaptateurs manquent dans la masse.
6. Deux modèles de structure regardent l'empilement : 150 Hz (tiges seules) ou 374 Hz (avec entretoises) dans la vérification d'enveloppe, au moins 233 Hz sans attache et au moins 1021 Hz avec une attache dans la vérification mécanique. Aucun ne lit l'attache intermédiaire que le fichier de mission liste comme pièce : la vérification d'enveloppe en demande encore une, et la vérification mécanique a besoin de sa hauteur sur la ligne de commande. La vérification mécanique ne lit pas le fichier d'ingénierie.
7. Dans la vérification mécanique, une portée peut être conforme avec une masse équivalente supérieure à la « limite de la table » affichée à côté (122 g pour 114 g ici). Ce sont les marges du calcul analytique qui décident ; la limite affichée est celle de la portée immédiatement plus longue de la table.
8. Le dossier réglementaire ne prend ni la masse ni l'inclinaison dans l'analyse. Les deux figurent parmi les champs manquants alors que le bilan de masse et la table d'orbite les contiennent.
9. Le générateur du logiciel de vol crée un seul équipement pour une pièce en quantité 2 (les deux capteurs solaires), et écrit une seule langue par passe. La charge utile n'est un équipement que si le fichier de rattachement la nomme.
10. La recherche de fréquences nomme la source d'un fichier lu avec `--use` d'après son format (« SatNOGS DB »). Seuls le texte de chaque enregistrement et le nom du fichier indiquent que l'échantillon est synthétique.

## Ce qui n'a pas été vérifié

Rien ici n'a été essayé sur du matériel. Le C++ généré n'a pas été compilé et le FPP généré n'a pas été vérifié avec `fpp-check`. Le fichier XTCE n'a pas été validé par rapport au schéma XTCE. Aucun document de fabricant n'a été lu pour cet exemple : les valeurs extraites gardent ce statut. Les règles citées n'ont pas été vérifiées dans le texte de la décision ni des procédures.

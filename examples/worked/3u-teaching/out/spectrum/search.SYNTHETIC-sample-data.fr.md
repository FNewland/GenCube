# Recherche de fréquences

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

Bandes candidates pour chaque liaison du plan radio, avec les enregistrements importés voisins de chacune. Il s'agit d'un premier tri avant l'échange avec ISDE et, pour les bandes d'amateur, avec le groupe de l'IARU. Aucune analyse de brouillage n'est faite.

- **Filière :** licence de développement (d'après l'objet et les bandes de la mission)
- **Orbite :** sso, 450 km
- Le nombre de satellites et la durée de vie respectent les limites de la Résolution 32. Ses bandes ne sont affichées qu'avec --variant res32_sdm, car l'usage de ce régime par ISDE n'est pas connu.

## Liaison ttc (les deux sens)

- Services recherchés : exploitation spatiale, exploration de la Terre par satellite, recherche spatiale (d'après l'objet de la mission)
- Fréquence du plan radio : aucune pour l'instant
- Largeur de bande nécessaire : 15.36 kHz (15K4F1D)

| Bande | Service | Statut | Renvois | Largeur de bande compatible | Enregistrements importés dans la bande | Confiance de la ligne |
|---|---|---|---|---|---|---|
| 137-138 MHz | exploitation spatiale | à titre primaire | 5.208 | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 137-138 MHz | recherche spatiale | à titre primaire | 5.208 | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 148-149.9 MHz | exploitation spatiale | par renvoi | 5.218 | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 400.15-401 MHz | recherche spatiale | à titre primaire | 5.263 | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 400.15-401 MHz | exploitation spatiale | à titre secondaire |  | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 401-402 MHz | exploitation spatiale | à titre primaire |  | oui | SatNOGS DB 1 | supposé, vérifier l'article 5 |
| 401-403 MHz | exploration de la Terre par satellite | à titre primaire |  | oui | SatNOGS DB 1 | supposé, vérifier l'article 5 |
| 449.75-450.25 MHz | exploitation spatiale | par renvoi | 5.286 | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 449.75-450.25 MHz | recherche spatiale | par renvoi | 5.286 | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 2025-2110 MHz | exploitation spatiale | à titre primaire | 5.391, 5.392 | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 2025-2110 MHz | exploration de la Terre par satellite | à titre primaire | 5.391, 5.392 | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 2025-2110 MHz | recherche spatiale | à titre primaire | 5.391, 5.392 | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 2200-2290 MHz | exploitation spatiale | à titre primaire | 5.392 | oui | SatNOGS DB 1 | supposé, vérifier l'article 5 |
| 2200-2290 MHz | exploration de la Terre par satellite | à titre primaire | 5.392 | oui | SatNOGS DB 1 | supposé, vérifier l'article 5 |
| 2200-2290 MHz | recherche spatiale | à titre primaire | 5.392 | oui | SatNOGS DB 1 | supposé, vérifier l'article 5 |
| 7190-7250 MHz | exploration de la Terre par satellite | à titre primaire | 5.460A, 5.460B | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 8025-8400 MHz | exploration de la Terre par satellite | à titre primaire | 5.462A | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 8450-8500 MHz | recherche spatiale | à titre primaire |  | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |

- 137-138 MHz, exploitation spatiale. Partagée avec des liaisons descendantes de météorologie par satellite et du service mobile par satellite.
- 148-149.9 MHz, exploitation spatiale. L'utilisation relève d'un renvoi qui fixe une limite de largeur de bande par émission et exige un accord au titre du numéro 9.21 ; lire le renvoi pour la valeur.
- 400.15-401 MHz, recherche spatiale. Partagée avec les auxiliaires de la météorologie, la météorologie par satellite et le service mobile par satellite.
- 401-402 MHz, exploitation spatiale. Partagée avec les auxiliaires de la météorologie et avec des liaisons Terre vers espace de l'exploration de la Terre par satellite et de la météorologie par satellite.
  - 401.5 MHz, NORAD 99903 [SatNOGS DB] (liaison descendante; inactive; SYNTHETIC TM, BPSK, 4800 Bd, Space Operation, IARU: N/A)
  - 401.5 MHz, NORAD 99903 [SatNOGS DB] (liaison descendante; inactive; SYNTHETIC TM, BPSK, 4800 Bd, Space Operation, IARU: N/A)
- 449.75-450.25 MHz, exploitation spatiale. L'utilisation relève d'un renvoi et d'un accord au titre du numéro 9.21.
- 2025-2110 MHz, exploitation spatiale. ISDE a tenu en 2026 une consultation sur un cadre de délivrance de licences pour cette bande ; le cadre définitif est en attente (voir pending_law.yaml).
- 2025-2110 MHz, exploration de la Terre par satellite. ISDE a tenu en 2026 une consultation sur un cadre de délivrance de licences pour cette bande ; le cadre définitif est en attente (voir pending_law.yaml).
- 2025-2110 MHz, recherche spatiale. ISDE a tenu en 2026 une consultation sur un cadre de délivrance de licences pour cette bande ; le cadre définitif est en attente (voir pending_law.yaml).
- 2200-2290 MHz, exploitation spatiale. ISDE a tenu en 2026 une consultation sur un cadre de délivrance de licences pour cette bande ; le cadre définitif est en attente (voir pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (liaison descendante; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 2200-2290 MHz, exploration de la Terre par satellite. ISDE a tenu en 2026 une consultation sur un cadre de délivrance de licences pour cette bande ; le cadre définitif est en attente (voir pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (liaison descendante; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 2200-2290 MHz, recherche spatiale. ISDE a tenu en 2026 une consultation sur un cadre de délivrance de licences pour cette bande ; le cadre définitif est en attente (voir pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (liaison descendante; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 8025-8400 MHz, exploration de la Terre par satellite. Bande habituelle des données de charge utile d'observation de la Terre.

Inscrire le choix dans `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[ttc].bandwidth_khz`, `mission.radio_plan[ttc].service`, `mission.radio_plan[ttc].band`, `mission.radio_plan[ttc].direction`, `inputs.links.ttc.modulation, inputs.links.ttc.data_rate_bps` ; le dossier le reporte ensuite dans les dépôts.

## Liaison data-down (liaison descendante)

- Services recherchés : exploitation spatiale, exploration de la Terre par satellite, recherche spatiale (d'après l'objet de la mission)
- Fréquence du plan radio : aucune pour l'instant
- Largeur de bande nécessaire : 2000 kHz (2M00G1D)

| Bande | Service | Statut | Renvois | Largeur de bande compatible | Enregistrements importés dans la bande | Confiance de la ligne |
|---|---|---|---|---|---|---|
| 2200-2290 MHz | exploitation spatiale | à titre primaire | 5.392 | oui | SatNOGS DB 1 | supposé, vérifier l'article 5 |
| 2200-2290 MHz | exploration de la Terre par satellite | à titre primaire | 5.392 | oui | SatNOGS DB 1 | supposé, vérifier l'article 5 |
| 2200-2290 MHz | recherche spatiale | à titre primaire | 5.392 | oui | SatNOGS DB 1 | supposé, vérifier l'article 5 |
| 8025-8400 MHz | exploration de la Terre par satellite | à titre primaire | 5.462A | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 8450-8500 MHz | recherche spatiale | à titre primaire |  | oui | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 137-138 MHz | exploitation spatiale | à titre primaire | 5.208 | non | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 137-138 MHz | recherche spatiale | à titre primaire | 5.208 | non | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 400.15-401 MHz | recherche spatiale | à titre primaire | 5.263 | non | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 400.15-401 MHz | exploitation spatiale | à titre secondaire |  | non | aucun enregistrement importé | supposé, vérifier l'article 5 |
| 401-402 MHz | exploitation spatiale | à titre primaire |  | non | SatNOGS DB 1 | supposé, vérifier l'article 5 |

- 2200-2290 MHz, exploitation spatiale. ISDE a tenu en 2026 une consultation sur un cadre de délivrance de licences pour cette bande ; le cadre définitif est en attente (voir pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (liaison descendante; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 2200-2290 MHz, exploration de la Terre par satellite. ISDE a tenu en 2026 une consultation sur un cadre de délivrance de licences pour cette bande ; le cadre définitif est en attente (voir pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (liaison descendante; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 2200-2290 MHz, recherche spatiale. ISDE a tenu en 2026 une consultation sur un cadre de délivrance de licences pour cette bande ; le cadre définitif est en attente (voir pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (liaison descendante; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 8025-8400 MHz, exploration de la Terre par satellite. Bande habituelle des données de charge utile d'observation de la Terre.
- 137-138 MHz, exploitation spatiale. Partagée avec des liaisons descendantes de météorologie par satellite et du service mobile par satellite.
- 400.15-401 MHz, recherche spatiale. Partagée avec les auxiliaires de la météorologie, la météorologie par satellite et le service mobile par satellite.
- 401-402 MHz, exploitation spatiale. Partagée avec les auxiliaires de la météorologie et avec des liaisons Terre vers espace de l'exploration de la Terre par satellite et de la météorologie par satellite.
  - 401.5 MHz, NORAD 99903 [SatNOGS DB] (liaison descendante; inactive; SYNTHETIC TM, BPSK, 4800 Bd, Space Operation, IARU: N/A)

Inscrire le choix dans `mission.radio_plan[data-down].frequency_mhz`, `mission.radio_plan[data-down].bandwidth_khz`, `mission.radio_plan[data-down].service`, `mission.radio_plan[data-down].band`, `mission.radio_plan[data-down].direction`, `inputs.links.data-down.modulation, inputs.links.data-down.data_rate_bps` ; le dossier le reporte ensuite dans les dépôts.

## Champs de dépôt remplis par un choix

Une fois la fréquence, la largeur de bande et le service inscrits dans le fichier de mission, ces champs en sont remplis.

- `itu-filing` Gamme de fréquences, limite inférieure (MHz), par liaison (API) (fréquence)
- `itu-filing` Gamme de fréquences, limite supérieure (MHz), par liaison (API) (fréquence)
- `itu-filing` Fréquence assignée (MHz), par liaison (notification) (fréquence)
- `itu-filing` Largeur de bande assignée (kHz), par liaison (notification) (largeur de bande)
- `itu-filing` Classe de station, par liaison (service)
- `itu-filing` Nature du service, par liaison (service)
- `itu-filing` Désignation d'émission, par liaison (désignation d'émission)
- `itu-filing` Fréquence porteuse (MHz), par liaison (fréquence)
- `ised-space-station` Fréquences demandées, par bande (fréquence)
- `ised-space-station` Quantité de spectre par bande (kHz) (largeur de bande)
- `ised-space-station` Sens de chaque liaison (sens)
- `ised-space-station` Service de radiocommunication de chaque liaison (service)
- `ised-space-station` Attribution et renvois correspondant à chaque liaison (attribution et renvois)
- `ised-earth-station` Limite inférieure de fréquence de chaque liaison (MHz) (fréquence)
- `ised-earth-station` Limite supérieure de fréquence de chaque liaison (MHz) (fréquence)
- `ised-earth-station` Fréquence porteuse de chaque liaison (MHz) (fréquence)
- `ised-earth-station` Largeur de bande occupée de chaque liaison (kHz) (largeur de bande)
- `ised-earth-station` Désignation d'émission de chaque liaison (désignation d'émission)
- `rsssa-licence` Point 17 : fréquences de liaison montante (MHz) (fréquence)
- `rsssa-licence` Point 25 : fréquences de liaison descendante (MHz) (fréquence)
- `launch-licence-evidence` Fréquences d'émission (MHz), par liaison (fréquence)

## Ce que cette recherche ne voit pas

- SatNOGS DB : 5 enregistrements tirés de satnogs_transmitters_SYNTHETIC.json, importés le 2026-12-15. Tout ce qui a été déposé ou modifié depuis est absent.
- Aucun extrait d'ISDE n'est importé ; les stations terriennes et les licences canadiennes sont donc absentes.
- Aucun export de l'UIT n'est importé ; les réseaux à satellite déposés sont donc absents.
- Aucune page de l'IARU n'est importée ; les coordinations en cours sont donc absentes.
- SatNOGS DB est alimentée par ses contributeurs : des entrées peuvent manquer, être erronées ou périmées, et les satellites que personne n'a signalés sont absents.
- La partie publique de Space Explorer de l'UIT énumère les réseaux sans leurs émissions ; ce détail exige une connexion. Les dépôts reçus et non encore publiés sont absents.
- Une page de liste de l'IARU ne donne que les noms et le statut ; les fréquences figurent sur les pages de détail, et le site n'offre aucun export.
- Les utilisateurs de Terre de la même bande près d'une station au sol sont absents, sauf si l'extrait d'ISDE correspondant est importé, et ceux des autres pays sont entièrement absents.
- Les assignations faites par d'autres administrations et non notifiées sont absentes.
- Les systèmes prévus et non encore déposés sont absents.
- La recherche compare des gammes de fréquences. Elle ne calcule ni bilan de liaison, ni puissance surfacique, ni niveau de brouillage, et n'applique pas les conditions des renvois.
- Les lignes du tableau d'attributions marquées « supposé » ont été écrites d'après la connaissance générale de l'article 5 et doivent être vérifiées.
- Le Tableau canadien d'attribution des bandes de fréquences n'a pas été lu lors de la construction ; les attributions et renvois canadiens sont donc inconnus ici.

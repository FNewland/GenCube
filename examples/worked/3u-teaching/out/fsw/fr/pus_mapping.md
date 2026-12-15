# Correspondance PUS-C des commandes et télémesures des équipements

Les numéros de service et de sous-service ont été écrits de mémoire à partir de l'ECSS-E-ST-70-41C et n'ont pas été relus dans la norme. Considérer chaque ligne comme une hypothèse tant qu'elle n'a pas été vérifiée.

## Règle de correspondance

- Chaque télémesure d'un équipement forme une structure de servitude, émise périodiquement à la cadence de l'élément.
- `test`: Un test de présence est une demande de fonction ; son succès est donné par les rapports de vérification.
- `action`: Une commande ayant un effet sur l'équipement est une demande de fonction.
- `parameter`: Une commande qui règle une valeur mémorisée est aussi accessible comme paramètre de l'équipement.
- `query`: Une demande de valeurs est un rapport unique de la structure de servitude qui les contient.
- `raw`: L'accès brut passe par le service d'accès aux équipements.
- Une commande d'équipement sans opération de classe est une demande de fonction dans la plage propre à l'équipement.
- Une transaction en plusieurs étapes est une seule demande de fonction ; le gestionnaire d'équipement en exécute les étapes.
- Chaque demande est acquittée par le service de vérification des demandes.
- Les événements du gestionnaire d'équipement sont des rapports d'événement ; la gravité fixe le sous-service.
- Les limites de la table FDIR sont des définitions de surveillance de paramètres.

## Identifiants

- `unit_number`: Les équipements sont numérotés à partir de 1 dans l'ordre de la liste des équipements de la mission.
- `function_id` (`unit_number * 256 + command_number`): Identifiant de fonction de TC[8,1] ; les commandes sont numérotées à partir de 1 dans l'ordre de la fiche.
- `structure_id` (`unit_number * 256 + item_number`): Identifiant de structure de servitude ; les télémesures sont numérotées à partir de 1 dans l'ordre de la fiche.
- `parameter_id` (`unit_number * 4096 + field_number`): Identifiant de paramètre ; les champs sont numérotés à partir de 1 sur l'ensemble de l'équipement.
- `device_id` (`unit_number`): Identifiant d'équipement utilisé par le service d'accès aux équipements.

## Table

| Équipement | Élément | Genre | Opération de classe | Paquet | Demande ou rapport du service | Identifiant |
|---|---|---|---|---|---|---|
| eps | ping | test | ping | TC[8,1] | perform a function | function_id = 257 |
| eps | reset | action | reset | TC[8,1] | perform a function | function_id = 258 |
| eps | set_output | action | set_output | TC[8,1] | perform a function | function_id = 259 |
| eps | kick | action | kick_watchdog | TC[8,1] | perform a function | function_id = 260 |
| eps | status | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 257 |
| eps | status | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 257 |
| eps | status | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 257 |
| eps | status | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 257 |
| eps | hk | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 258 |
| eps | hk | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 258 |
| eps | hk | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 258 |
| eps | hk | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 258 |
| eps | status | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 257 |
| eps | hk | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 258 |
| eps | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 1 |
| eps | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 1 |
| eps | raw | raw | raw | TM[2,9] | physical device data report | device_id = 1 |
| eps | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 1 |
| eps | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 1 |
| eps | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 1 |
| eps | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 1 |
| eps | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 1 |
| mtq | noop | test | ping | TC[8,1] | perform a function | function_id = 513 |
| mtq | reset | action | reset | TC[8,1] | perform a function | function_id = 514 |
| mtq | stop | action | stop | TC[8,1] | perform a function | function_id = 515 |
| mtq | start_measurement | unit_specific |  | TC[8,1] | perform a function | function_id = 516 |
| mtq | set_dipole | action | set_dipole | TC[8,1] | perform a function | function_id = 517 |
| mtq | start_measurement_and_fetch | pattern |  | TC[8,1] | perform a function | function_id = 518 |
| mtq | state | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 513 |
| mtq | state | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 513 |
| mtq | state | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 513 |
| mtq | state | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 513 |
| mtq | coil_currents | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 514 |
| mtq | coil_currents | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 514 |
| mtq | coil_currents | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 514 |
| mtq | coil_currents | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 514 |
| mtq | coil_temperatures | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 515 |
| mtq | coil_temperatures | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 515 |
| mtq | coil_temperatures | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 515 |
| mtq | coil_temperatures | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 515 |
| mtq | state | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 513 |
| mtq | coil_currents | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 514 |
| mtq | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 2 |
| mtq | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 2 |
| mtq | raw | raw | raw | TM[2,9] | physical device data report | device_id = 2 |
| mtq | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 2 |
| mtq | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 2 |
| mtq | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 2 |
| mtq | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 2 |
| mtq | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 2 |
| radio | ping | test | ping | TC[8,1] | perform a function | function_id = 769 |
| radio | reset | action | reset | TC[8,1] | perform a function | function_id = 770 |
| radio | ground_watchdog_reset | action | kick_watchdog | TC[8,1] | perform a function | function_id = 771 |
| radio | set_beacon | action | set_beacon | TC[8,1] | perform a function | function_id = 772 |
| radio | clear_beacon | action | clear_beacon | TC[8,1] | perform a function | function_id = 773 |
| radio | set_tx_bitrate | parameter | set_tx_bitrate | TC[8,1] | perform a function | function_id = 774 |
| radio | set_tx_bitrate | parameter | set_tx_bitrate | TC[20,3] | set parameter values | parameter_id = 14342 |
| radio | hk_table | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 769 |
| radio | hk_table | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 769 |
| radio | hk_table | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 769 |
| radio | hk_table | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 769 |
| radio | hk_table | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 769 |
| radio | hk_table | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 769 |
| radio | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 3 |
| radio | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 3 |
| radio | raw | raw | raw | TM[2,9] | physical device data report | device_id = 3 |
| radio | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 3 |
| radio | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 3 |
| radio | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 3 |
| radio | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 3 |
| radio | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 3 |
| sun | set_power | unit_specific |  | TC[8,1] | perform a function | function_id = 1025 |
| sun | run_sun_angles_from_quadrants | pattern |  | TC[8,1] | perform a function | function_id = 1026 |
| sun | quadrants | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1025 |
| sun | quadrants | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1025 |
| sun | quadrants | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1025 |
| sun | quadrants | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1025 |
| sun | temperature | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1026 |
| sun | temperature | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1026 |
| sun | temperature | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1026 |
| sun | temperature | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1026 |
| sun | quadrants | query | ping | TC[3,27] | generate a one-shot report | structure_id = 1025 |
| sun | quadrants | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 1025 |
| sun | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 4 |
| sun | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 4 |
| sun | raw | raw | raw | TM[2,9] | physical device data report | device_id = 4 |
| sun | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 4 |
| sun | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 4 |
| sun | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 4 |
| sun | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 4 |
| sun | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 4 |
| antenna | arm | action | arm | TC[8,1] | perform a function | function_id = 1281 |
| antenna | disarm | action | disarm | TC[8,1] | perform a function | function_id = 1282 |
| antenna | deploy | action | deploy | TC[8,1] | perform a function | function_id = 1283 |
| antenna | cancel | action | cancel | TC[8,1] | perform a function | function_id = 1284 |
| antenna | kick | action | kick_watchdog | TC[8,1] | perform a function | function_id = 1285 |
| antenna | reset | action | reset | TC[8,1] | perform a function | function_id = 1286 |
| antenna | deploy_armed | pattern |  | TC[8,1] | perform a function | function_id = 1287 |
| antenna | status | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1281 |
| antenna | status | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1281 |
| antenna | status | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1281 |
| antenna | status | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1281 |
| antenna | temperature | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1282 |
| antenna | temperature | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1282 |
| antenna | temperature | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1282 |
| antenna | temperature | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1282 |
| antenna | status | query | ping | TC[3,27] | generate a one-shot report | structure_id = 1281 |
| antenna | status | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 1281 |
| antenna | status | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 1281 |
| antenna | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 5 |
| antenna | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 5 |
| antenna | raw | raw | raw | TM[2,9] | physical device data report | device_id = 5 |
| antenna | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 5 |
| antenna | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 5 |
| antenna | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 5 |
| antenna | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 5 |
| antenna | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 5 |
| payload | configure | parameter | configure | TC[8,1] | perform a function | function_id = 1537 |
| payload | configure | parameter | configure | TC[20,3] | set parameter values | parameter_id = 26625 |
| payload | capture | action | capture | TC[8,1] | perform a function | function_id = 1538 |
| payload | delete_image | action | delete_image | TC[8,1] | perform a function | function_id = 1539 |
| payload | reset | action | reset | TC[8,1] | perform a function | function_id = 1540 |
| payload | run_image_block_transfer | pattern |  | TC[8,1] | perform a function | function_id = 1541 |
| payload | status | housekeeping |  | TM[3,25] | housekeeping parameter report | structure_id = 1537 |
| payload | status | housekeeping |  | TC[3,5] | enable periodic generation | structure_id = 1537 |
| payload | status | housekeeping |  | TC[3,6] | disable periodic generation | structure_id = 1537 |
| payload | status | housekeeping |  | TC[3,27] | generate a one-shot report | structure_id = 1537 |
| payload | status | query | ping | TC[3,27] | generate a one-shot report | structure_id = 1537 |
| payload | status | query | get_status | TC[3,27] | generate a one-shot report | structure_id = 1537 |
| payload | status | query | get_housekeeping | TC[3,27] | generate a one-shot report | structure_id = 1537 |
| payload | raw | raw | raw | TC[2,7] | distribute physical device commands | device_id = 6 |
| payload | raw | raw | raw | TC[2,8] | acquire data from physical devices | device_id = 6 |
| payload | raw | raw | raw | TM[2,9] | physical device data report | device_id = 6 |
| payload | UnitRecovered | event |  | TM[5,1] | informative event | device_id = 6 |
| payload | ChecksumError | event |  | TM[5,2] | low severity anomaly | device_id = 6 |
| payload | CommandRefused | event |  | TM[5,2] | low severity anomaly | device_id = 6 |
| payload | HookMissing | event |  | TM[5,3] | medium severity anomaly | device_id = 6 |
| payload | UnitSilent | event |  | TM[5,4] | high severity anomaly | device_id = 6 |

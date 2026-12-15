# Points d'extension écrits à la main

Le générateur couvre ce que décrivent les fiches d'équipement. Chaque ligne ci-dessous est un endroit où du code doit être écrit à la main.

| Fiche d'équipement | Point d'extension | Nature | Emplacement |
|---|---|---|---|
| synthetic.csp-uhf-node | set_beacon_bytes | byte-string argument passed as hexadecimal text; check the length rules of the unit | SyntheticCspUhfNodeManager::SET_BEACON_cmdHandler() |
| synthetic.analogue-sun-sensor | sun_angles_from_quadrants | multi-step transaction or mode machine | SyntheticAnalogueSunSensorManager::on_custom(), branch "sun_angles_from_quadrants" |
| synthetic.ascii-camera | image_block_transfer | multi-step transaction or mode machine | SyntheticAsciiCameraManager::on_custom(), branch "image_block_transfer" |

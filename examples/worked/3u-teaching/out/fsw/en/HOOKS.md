# Hand-written hook points

The generator covers what the unit records describe. Each row below is a place where code must be written by hand.

| Unit record | Hook | What it is | Where it goes |
|---|---|---|---|
| synthetic.csp-uhf-node | set_beacon_bytes | byte-string argument passed as hexadecimal text; check the length rules of the unit | SyntheticCspUhfNodeManager::SET_BEACON_cmdHandler() |
| synthetic.analogue-sun-sensor | sun_angles_from_quadrants | multi-step transaction or mode machine | SyntheticAnalogueSunSensorManager::on_custom(), branch "sun_angles_from_quadrants" |
| synthetic.ascii-camera | image_block_transfer | multi-step transaction or mode machine | SyntheticAsciiCameraManager::on_custom(), branch "image_block_transfer" |

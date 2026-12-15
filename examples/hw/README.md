# Examples for `gencube.hw`

Synthetic part records and adapter build files for the adapter-blank checker. The parts are invented for the
examples: they describe no real board and no vendor. One build file is unsafe on purpose.

Example files of the catalogue of GenCube. Licence: CC BY 4.0.

| File | What it shows |
|---|---|
| `part_example-radio.yaml` | a load board with 3.3 V on two non-core pins and a serial port |
| `build_example-radio.yaml` | a correct build on the load-board blank: `python -m gencube.hw build examples/hw/build_example-radio.yaml --part examples/hw/part_example-radio.yaml` |
| `part_example-computer.yaml` | a computer with its second I2C bus on other pins and a debug port |
| `build_example-computer.yaml` | a correct build on the computer blank |
| `part_example-eps.yaml` | a power system with a four-cell battery bus, two switched outputs and switch terminals on stack pins |
| `build_example-eps-unsafe.yaml` | an unsafe build: it passes the four-cell battery bus to a two-cell backbone, routes a switch terminal to the harness and takes 5 V to a 3.3 V pin. The checker refuses it. |
| `build_example-eps.yaml` | the same board built safely: battery pins kept off the backbone, outputs on the harness, switch terminals untouched |

---

# Exemples pour `gencube.hw`

Fiches de pièces et fichiers de montage d'adaptateur synthétiques pour le vérificateur des cartes vierges. Les
pièces sont inventées pour les exemples : elles ne décrivent aucune carte réelle ni aucun fabricant. Un des
fichiers de montage est dangereux à dessein.

| Fichier | Ce qu'il montre |
|---|---|
| `part_example-radio.yaml` | une carte de charge avec du 3,3 V sur deux broches hors noyau et un port série |
| `build_example-radio.yaml` | un montage correct sur la carte vierge de charge |
| `part_example-computer.yaml` | un ordinateur dont le second bus I2C est sur d'autres broches, avec un port de mise au point |
| `build_example-computer.yaml` | un montage correct sur la carte vierge d'ordinateur |
| `part_example-eps.yaml` | un système d'alimentation à bus batterie de quatre éléments, deux sorties commutées et des bornes d'interrupteur sur des broches d'empilement |
| `build_example-eps-unsafe.yaml` | un montage dangereux : il laisse passer le bus batterie de quatre éléments vers une épine dorsale à deux éléments, sort une borne d'interrupteur sur le harnais et amène du 5 V sur une broche 3,3 V. Le vérificateur le refuse. |
| `build_example-eps.yaml` | la même carte montée sans danger : broches de batterie tenues à l'écart de l'épine dorsale, sorties sur le harnais, bornes d'interrupteur intactes |

# Liste des harnais par classe de port

Mission : GenCube worked example: 3U teaching mission (worked-3u-teaching), référence version 0.1, 3U, profil GC-A.

> Ce document repose sur des analyses et sur des valeurs dont le niveau de confiance est indiqué. La plateforme n'est qualifiée que lorsqu'une unité de qualification a été construite et essayée.

Harnais de la conception regroupés par classe de port. Les signaux indiqués sont ceux de la classe ; la table broche à broche de chaque harnais découle des données de connecteur des deux extrémités.

## P3: Port de nœud CAN

5 V ou rail batterie, CAN 2.0 jusqu'à 1 Mbit/s.

Côté plateforme : 3V3, 5V, VBAT, CAN haut et bas sur un connecteur fil-carte à verrouillage.

| Harnais | De | Vers | Signaux de la classe | Remarque | Deux extrémités dans la conception |
|---|---|---|---|---|---|
| W1 | obc | payload | P3V3, P5V, VBAT, GND, CAN_A_L, CAN_A_H | CAN and power to the camera | oui |

## P5: Port de capteur analogique

Photodiodes passives ou sorties analogiques à faible courant, thermistance en option.

Côté plateforme : Entrées CAN ou transimpédance par groupe de faces ; le port indique si le capteur fournit un courant ou une tension.

| Harnais | De | Vers | Signaux de la classe | Remarque | Deux extrémités dans la conception |
|---|---|---|---|---|---|
| W-sun-port1 | obc | sun | ANALOG, P3V3, GND | Prévu par le configurateur ; classe de port tirée de la catégorie de l'équipement, à confirmer. | oui |

## P8: Liaison de données de charge utile à haut débit

LVDS, SPI à quelques MHz, SpaceWire ou Ethernet ; propre à la paire d'équipements reliée.

Côté plateforme : Pas de définition unique ; la radio et la caméra sont choisies comme une paire assortie.

| Harnais | De | Vers | Signaux de la classe | Remarque | Deux extrémités dans la conception |
|---|---|---|---|---|---|
| W2 | obc | payload | HS_DATA | image data | oui |

## Câbles coaxiaux

Câbles radiofréquence entre une radio et son antenne. Aucune classe de port ne s'applique ; le connecteur et le type de câble découlent des deux équipements.

| Harnais | De | Vers | Signaux de la classe | Remarque | Deux extrémités dans la conception |
|---|---|---|---|---|---|
| W-antenna-rf | radio | antenna | voir remarque | Câble coaxial, prévu par le configurateur. | oui |

## Lignes discrètes sans classe de port

Lignes d'inhibition, d'interrupteur et autres lignes discrètes. Leur câblage est décrit dans la description de la batterie et des inhibitions.

| Harnais | De | Vers | Signaux de la classe | Remarque | Deux extrémités dans la conception |
|---|---|---|---|---|---|
| W-inhibits | switches | eps | voir remarque | Les lignes des interrupteurs à retirer avant le vol, de séparation et de coupure passent par le harnais vers le système d'alimentation. Aucun adaptateur ne porte de fonction d'inhibition (décision du responsable). | non : une extrémité n'est pas un élément de la conception |

- Les lignes d'inhibition passent uniquement par harnais. Une carte d'adaptation ne porte aucune fonction d'inhibition.
- Les longueurs, les sections de fil et les références de connecteur sont fixées quand l'implantation mécanique est arrêtée.

---

Les tables d'enveloppe sur lesquelles s'appuie ce document sont des analyses. Elles ne remplacent ni l'unité de qualification, ni ses essais, ni l'examen du fournisseur de lancement.

Produit par GenCube (gencube.generate) à partir du fichier de mission, du fichier d'ingénierie et du catalogue.

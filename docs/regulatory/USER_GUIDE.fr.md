# Dossier réglementaire et recherche de fréquences : guide d'utilisation

> Tout ce que ces outils produisent est une ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

English version: [USER_GUIDE.md](USER_GUIDE.md).

## Ce qu'est le dossier

`gencube.regulatory` lit trois fichiers et écrit une ébauche par dépôt :

| Fichier | Emplacement | Contenu |
|---|---|---|
| Fichier de mission (`gencube.mission/1`) | avec le projet | orbite, lancement, plan radio, stations au sol, référence `organisation` |
| Profil d'organisation (`gencube.organisation/1`) | magasin privé, `<privé>/organisations/<id>.yaml` | dénomination sociale, personnes-ressources, titulaire, centre de contrôle, sites des stations terriennes, titulaire radioamateur |
| Données réglementaires (`gencube.regulatory_inputs/1`) | avec le projet | objet de la mission, éléments orbitaux, paramètres radio par liaison, résultats de l'analyse des débris, capteur, détails du lancement, état de chaque dépôt |

Le profil d'organisation sert à plusieurs missions et contient des données personnelles ; il reste donc hors du dépôt de code. `examples/regulatory/organisation_example.yaml` en montre la structure avec des personnes inventées. `python -m gencube.regulatory organisation template` affiche un profil vide.

Les dépôts de la version 1, dans l'ordre où ils sont faits :

1. Évaluation de la réduction des débris au regard de la décision SMSE-009-26 d'ISDE (intrant du dépôt 3)
2. Données du dépôt UIT transmises par ISDE : publication anticipée, puis notification ; le cas des missions de courte durée de la Résolution 32 est une variante
3. Demande de licence de spectre de station spatiale à ISDE (CPC-2-6-02, 7e édition)
4. Licence de station terrienne et approbation de site d'ISDE (CPC-2-6-01), pour chaque station canadienne
5. Demande de coordination à l'IARU, lorsque des bandes du service d'amateur par satellite sont utilisées
6. Demande de licence d'exploitation au titre de la LSTS (points de l'annexe 1), lorsque le satellite peut capter la surface de la Terre
7. Éléments d'examen pour une licence d'exportation, lorsque du matériel ou de la technologie quitte le Canada
8. Lettre d'attestation des licences pour le fournisseur de lancement
9. Immatriculation de l'objet spatial, après le lancement

L'ordre suit les dépendances. La demande à ISDE contient le plan sur les débris et doit se situer à six mois au plus du dépôt UIT. Le formulaire de l'IARU cite le dépôt UIT. La demande de télédétection mentionne la licence d'ISDE et l'enregistrement UIT parmi les documents à l'appui. Le fournisseur de lancement demande la preuve de l'ensemble deux mois avant le lancement.

## Commandes

```
python -m gencube.regulatory pack MISSION [--org FICHIER] [--inputs FICHIER] [-o DOSSIER] [--variant res32_sdm]
python -m gencube.regulatory route MISSION [--inputs FICHIER]
python -m gencube.regulatory timeline MISSION [--inputs FICHIER] [--launch-date AAAA-MM-JJ] [--today AAAA-MM-JJ]
python -m gencube.regulatory debris MISSION [--inputs FICHIER] [--engineering FICHIER | --design RAPPORT]
python -m gencube.regulatory filings | fees | pending
python -m gencube.regulatory organisation template | check FICHIER
```

`--lang fr` placé avant la commande donne les messages en français. Exemple complet :

```
python -m gencube.regulatory --lang fr pack examples/regulatory/mission_3u_eo.yaml \
  --org examples/regulatory/organisation_example.yaml \
  --inputs examples/regulatory/inputs_3u_eo.yaml -o /tmp/dossier
```

Sans `-o`, le dossier est écrit dans `<privé>/packs/<id de mission>/`. Sans `--org`, le profil nommé par la clé `organisation` de la mission est lu dans le magasin privé ; s'il est introuvable, chaque champ tiré du profil est indiqué comme manquant.

## Ce que `pack` écrit

- `en/` et `fr/` : un document Markdown par dépôt, un index, la filière, le calendrier et la vérification des débris.
- `values/` : un fichier YAML par dépôt contenant chaque champ : libellés dans les deux langues, état, valeur, chemin d'origine, document source, clause et niveau de confiance.

Chaque champ a l'un de quatre états :

| État | Signification |
|---|---|
| rempli | la valeur a été trouvée au chemin du champ |
| manquant | aucune valeur ; le document indique le chemin à compléter, par exemple `mission.radio_plan[data-down].frequency_mhz` ou `inputs.debris.tool` |
| à rédiger | l'élément n'a pas de chemin de données : l'équipe le rédige, le joint ou le signe |
| sans objet | les données montrent que le champ ou le dépôt entier ne s'applique pas |

Un champ marqué « peut ne pas s'appliquer » dépend d'une condition que les données ne tranchent pas encore (par exemple la nécessité d'une licence de télédétection).

Chaque champ est aussi classé plateforme (générique à une plateforme GenCube), mission ou organisation ; l'équipe voit ainsi ce qui se reporte à sa mission suivante.

## Ce qu'il reste à rédiger par l'équipe

Le dossier remplit des données. Il ne rédige pas :

- la déclaration de conformité au Règlement des radiocommunications, les demandes de dérogation et leur justification ;
- l'affidavit financier et opérationnel notarié (signé dans les 60 jours précédant le dépôt) ni aucune signature ;
- le plan de protection des commandes et le plan de protection des données de la demande de télédétection, le plan d'élimination du système et ses arrangements de garantie, la politique de données ;
- les formulaires de sécurité de la personne-ressource pour la télédétection, que cette personne remplit elle-même ;
- les bilans de liaison, dessins, cartes de couverture et autres pièces jointes (le dossier consigne une référence pour chacun) ;
- la base de données UIT elle-même : le livrable UIT est saisi dans les logiciels du BR (SpaceCap, GIMS) et envoyé par e-Submission par l'intermédiaire d'ISDE ; le dossier fournit la fiche de données à saisir ;
- le formulaire de l'IARU lui-même (version 40), le gabarit de lettre du fournisseur de lancement et le classement à l'exportation de chaque article.

La fiabilité de l'élimination et les probabilités de collision proviennent de l'analyse de conception et sont saisies dans les données réglementaires. La durée de vie orbitale est prise dans `gencube.analysis` quand celle-ci peut la calculer : passer `--engineering FICHIER` ou `--design RAPPORT` pour lui fournir les masses. Une conception dont une masse reste inconnue ne donne pas de durée calculée. Sans valeur calculée, la valeur saisie `inputs.debris.orbital_lifetime_years` est employée et la sortie l'indique comme déclarée, non calculée. La durée en orbite après la fin de la vie opérationnelle (règle D10) est la durée de vie orbitale moins `mission.orbit.lifetime_years` ; une valeur `post_mission_lifetime_years` saisie qui ne concorde pas avec cette différence est signalée, et la plus grande valeur est retenue. `debris` les compare à chaque règle de la décision et indique : respectée, non respectée, ne peut pas être vérifiée (avec le chemin à compléter) ou sans objet.

## Filière

`route` recommande la filière du service d'amateur par satellite avec coordination IARU, une licence de développement ou une licence standard, d'après `inputs.purpose` et les bandes du plan radio, et énumère les raisons pour et contre chacune. ISDE décide. Son traitement d'un CubeSat universitaire n'est pas établi : la procédure publiée ne prévoit aucune voie pour les petits satellites, et la décision de 2022 indique que les licences de développement ne sont pas offertes pour le spectre de télémesure, de poursuite et de télécommande. Chaque réponse énonce ce point ouvert. Consulter ISDE tôt.

## Calendrier

`timeline` remonte depuis la date de lancement : preuves de licence deux mois avant le lancement, licence de télédétection 180 jours avant cette échéance, demande à ISDE 126 jours avant celle-ci, dépôt UIT au plus tard à la date de la demande à ISDE. Les livrables à six mois du fournisseur de lancement apparaissent comme repère. Une étape dont le début au plus tard est passé est signalée, la commande se termine avec le code 1, et les hypothèses sont énumérées. L'IARU n'indique aucun délai total ; cette étape n'a donc pas de début calculé. Une norme de service est la cible que l'autorité se fixe ; les dates sont des aides à la planification.

## Recherche de fréquences

```
python -m gencube.spectrum allocations [--band UHF] [--route amateur]
python -m gencube.spectrum emission GMSK 9600
python -m gencube.spectrum import satnogs|ised|itu|iaru FICHIER
python -m gencube.spectrum sources
python -m gencube.spectrum search MISSION [--inputs FICHIER] [--route standard] [--variant res32_sdm] [--use SOURCE=FICHIER] [--today AAAA-MM-JJ]
python -m gencube.spectrum fields
```

Les outils n'utilisent pas le réseau. L'utilisateur télécharge les fichiers et les importe :

| Source | Quoi télécharger | Conditions |
|---|---|---|
| SatNOGS DB | exports JSON des émetteurs et des satellites | CC BY-SA 4.0 |
| ISDE | extraits du Système de gestion du spectre (`TAFL_LTAF_Satellite.zip`, `Site_Data_Extract_ES.zip`, décompressés) | vérifier la licence indiquée avec le téléchargement |
| UIT | un export de Space Explorer, ou des tables de la BR IFIC exportées en CSV | non redistribuées ; conservées dans le magasin privé |
| IARU | une page d'état enregistrée depuis le navigateur, ou un CSV saisi à la main | aucune condition indiquée ; aucun export n'existe |

Les enregistrements importés vont dans `<privé>/spectrum/`. Les fichiers de `data/spectrum/samples` sont synthétiques et ne servent qu'aux essais et à l'exemple détaillé. `--use SOURCE=FICHIER` lit un fichier directement, sans passer par le magasin ; `--today AAAA-MM-JJ` fixe la date indiquée pour un tel fichier, afin qu'une sortie puisse être reproduite un autre jour.

`search` énumère, pour chaque liaison du plan radio, les attributions qui conviennent à la filière, au service et au sens ; compare la largeur de bande nécessaire à la bande ; compte les enregistrements importés dans chaque bande et montre les plus proches ; nomme les chemins de mission où inscrire un choix et les champs de dépôt que ce choix remplit ; et se termine par ce qu'elle ne voit pas. Elle ne fait aucune analyse de brouillage.

`emission` calcule la largeur de bande nécessaire à partir de la modulation et du débit selon la formule de la Recommandation UIT-R SM.1138-3 et l'écrit sous forme de désignation d'émission. La formule FSK a été lue dans la Recommandation ; le résultat MSK/GMSK en est dérivé ; la formule PSK est consignée comme supposée jusqu'à vérification. La largeur de bande occupée mesurée par le fabricant, lorsqu'elle existe, convient mieux.

## Degré de confiance des fiches

Chaque fiche porte un mot de confiance. À garder à l'esprit :

- Les listes de champs proviennent de la note de recherche 02 (15 décembre 2026), qui a lu les pages d'ISDE, de l'UIT, de l'IARU et d'Affaires mondiales Canada. Les numéros de clause en deçà du niveau de l'article n'ont pas été relevés pour la CPC-2-6-02.
- Les lignes du tableau d'attributions marquées « supposé » ont été écrites d'après la connaissance générale de l'article 5 du Règlement des radiocommunications. Le Tableau canadien d'attribution des bandes de fréquences (2026) n'a pas pu être lu ; les attributions et renvois canadiens sont donc inconnus ici.
- La liste canadienne des champs d'immatriculation d'un objet spatial est inconnue ; les champs suivent le formulaire type des Nations Unies.
- Les montants de recouvrement des coûts de l'UIT ont été lus dans des diapositives de 2024.
- `python -m gencube.regulatory pending` énumère le droit en attente (projet de loi C-28, consultation sur une loi sur l'espace, cadre de la bande S, examen du règlement de la LSTS). Rien de tout cela n'est appliqué.

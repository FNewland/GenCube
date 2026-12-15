# Éléments d'examen pour une licence d'exportation (Affaires mondiales Canada)

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

- **Mission :** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Autorité :** Affaires mondiales Canada, Direction des contrôles à l'exportation
- **S'applique** indéterminé d'après les données fournies. Lorsque l'engin spatial, des pièces ou de la technologie figurent sur la Liste des marchandises et technologies d'exportation contrôlée et quittent le Canada. L'article 5504 du groupe 5 nomme les charges utiles d'engins spatiaux et les stations de contrôle au sol pour toutes les destinations autres que les États-Unis ; l'article 5400 vise les marchandises d'origine américaine. Les seuils techniques n'ont pas été consultés ; le classement d'une plateforme donnée reste donc inconnu tant qu'Affaires mondiales Canada ou le responsable des exportations de l'équipe ne l'a pas établi.
- **Mode de dépôt :** Les demandes de licence sont présentées dans le système en ligne d'Affaires mondiales Canada. Aucun numéro de formulaire n'est consigné ici.
- **Source de la liste des champs :** Export Control List, SOR/89-202, Group 5 items 5400 and 5504; GAC export permit process page (https://www.international.gc.ca/controls-controles/about-a_propos/expor/process-procedures.aspx?lang=eng). Confiance de la fiche : de seconde main. GenCube research note 02 section E.3 and note 04 section 5 (15 December 2026). Field groups from note 02 section F.
- **Produit le :** 2026-12-15
- **Champs :** rempli 2, manquant 7, à rédiger 1, sans objet 0

## Exportateur

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Identité de l'exportateur |  | manquant | `organisation.legal_name` | organisation | Research note 02, section F; de seconde main |
| Personne-ressource pour l'exportation |  | manquant | `organisation.contacts.export.name` | organisation | Research note 02, section F; de seconde main |
| Inscription au Programme des marchandises contrôlées (si des marchandises de l'article 5504 sont manipulées au Canada) |  | manquant | `organisation.export.controlled_goods_registration` | organisation | Research note 02, section F; de seconde main |

## Articles

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Pièces retenues dont la fiche porte un indicateur de contrôle à l'exportation | none | rempli |  | plateforme | Research note 02, section F; de seconde main |
| Pièces retenues dont le statut de contrôle à l'exportation est inconnu | eps: isispace.iceps2-ieps-compact-eps; obc: acubesat.obc-adcs.v2-5; mtq: isispace.imtq-v2; radio: libre-space.satnogs-comms.v0-3; sun: solarmems.nanossoc-d60; antenna: isispace.ants-deployable-antenna-system; tray: gencube.mech.unit-tray | rempli |  | plateforme | Research note 02, section F; de seconde main |
| Classement de chaque article selon la Liste et contenu d'origine américaine |  | à rédiger | rédigé ou signé par l'équipe | plateforme | Research note 02, section F; de seconde main |

## Destination et utilisation finale

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Pays de destination (site de lancement ou intégrateur) |  | manquant | `inputs.export.destination_country` | mission | Research note 02, section F; de seconde main |
| Destinataire |  | manquant | `inputs.export.consignee` | mission | Research note 02, section F; de seconde main |
| Déclaration d'utilisation finale |  | manquant | `inputs.export.end_use` | mission | Research note 02, section F; de seconde main |
| Date d'expédition |  | manquant | `inputs.export.shipping_date` | mission | Research note 02, section F; de seconde main |

## Ce qu'il reste à rédiger par l'équipe

Ces éléments n'ont pas de chemin de données. L'équipe les rédige, les joint ou les signe.

- Classement de chaque article selon la Liste et contenu d'origine américaine

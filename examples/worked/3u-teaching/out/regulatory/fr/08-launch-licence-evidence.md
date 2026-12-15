# Lettre d'attestation des licences pour le fournisseur de lancement

> Ébauche destinée à l'évaluation par l'autorité compétente. Les renseignements ne sont pas garantis, doivent être vérifiés auprès de cette autorité et ne constituent pas un avis juridique.

- **Mission :** GenCube worked example: 3U teaching mission (`worked-3u-teaching`)
- **Autorité :** Fournisseur de lancement ou regroupeur de lancements partagés (ce n'est pas une autorité de réglementation)
- **S'applique** oui. Les fournisseurs de lancement demandent la preuve de la licence radio, du dépôt UIT, de la coordination IARU lorsque des bandes d'amateur sont utilisées, et de la licence de télédétection lorsqu'un imageur est embarqué. Le gabarit du fournisseur fait foi.
- **Mode de dépôt :** Signée pour chaque lancement et envoyée au fournisseur avec les copies des licences d'exploitation en orbite. Échéances relevées : lancement partagé SpaceX, deux mois avant le lancement et avant l'expédition ; Nanoracks (ISS), licences obtenues 3,5 mois avant le lancement ; CubeSat 101 conseille de déposer les demandes dans les 30 jours environ suivant l'inscription au manifeste.
- **Source de la liste des champs :** SpaceX Rideshare Payload User's Guide, Appendix F (payload licensing certification letter) and Appendix G, Table G-3; CubeSat Design Specification 2.4.1. Confiance de la fiche : de seconde main. GenCube research note 03 (15 December 2026): deliverables table and the generic/mission table. The wording of the Appendix F template was not recorded; the fields below are the evidence items the note lists.
- **Produit le :** 2026-12-15
- **Champs :** rempli 2, manquant 13, à rédiger 1, sans objet 0

## Parties

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Exploitant du satellite |  | manquant | `organisation.legal_name` | organisation | Research note 03, deliverables; de seconde main |
| Signataire |  | manquant | `organisation.contacts.signing_officer.name` | organisation | Research note 03, deliverables; de seconde main |
| Nom du satellite | GenCube worked example: 3U teaching mission | rempli |  | mission | Research note 03, deliverables; de seconde main |
| Fournisseur de lancement ou regroupeur |  | manquant | `mission.launch.provider` | mission | Research note 03, deliverables; de seconde main |
| Date de lancement prévue | 2029-06-15 | rempli |  | mission | Research note 03, deliverables; de seconde main |

## Preuves de licence

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Licence radio nationale du satellite (ISDE) : référence et date |  | manquant | `inputs.filings.ised_space_station.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |
| État de la licence d'ISDE |  | manquant | `inputs.filings.ised_space_station.status` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |
| Dépôt UIT : référence et état |  | manquant | `inputs.filings.itu_api.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |
| Lettre de coordination de l'IARU : référence et date |  | manquant (peut ne pas s'appliquer) | `inputs.filings.iaru_coordination.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |
| Licence de télédétection : référence et date |  | manquant | `inputs.filings.rsssa_licence.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |
| Licence de station terrienne : référence |  | manquant (peut ne pas s'appliquer) | `inputs.filings.ised_earth_station.reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |
| Fréquences d'émission (MHz), par liaison | ttc: (vide); data-down: (vide) | manquant | `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[data-down].frequency_mhz` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |
| Relevé des émetteurs : puissance (W), par liaison | ttc: (vide); data-down: (vide) | manquant | `inputs.links.ttc.tx_power_w`, `inputs.links.data-down.tx_power_w` | plateforme | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |
| Inscription à un service de connaissance de la situation spatiale |  | manquant | `organisation.ssa.registration_reference` | organisation | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |
| Référence de l'évaluation des débris |  | manquant | `inputs.debris.report_reference` | mission | CDS 2.4.1; SpaceX Appendix F; research note 03; de seconde main |

## Signature

| Champ | Valeur | État | Où compléter | Portée | Clause et confiance |
|---|---|---|---|---|---|
| Signature et date, pour chaque lancement |  | à rédiger | rédigé ou signé par l'équipe | mission | SpaceX Appendix F; de seconde main |

## Ce qu'il reste à rédiger par l'équipe

Ces éléments n'ont pas de chemin de données. L'équipe les rédige, les joint ou les signe.

- Signature et date, pour chaque lancement

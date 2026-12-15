# Regulatory examples / Exemples réglementaires

Every person, organisation, call sign, frequency and analysis figure in these files is invented. Do not file anything from them.
Toutes les personnes, organisations, indicatifs, fréquences et valeurs d'analyse de ces fichiers sont inventés. Ne rien déposer à partir d'eux.

| File / Fichier | Content / Contenu |
|---|---|
| `organisation_example.yaml` | organisation profile, `synthetic: true` / profil d'organisation |
| `mission_3u_eo.yaml`, `inputs_3u_eo.yaml` | 3U research mission with a camera, non-amateur bands / mission de recherche 3U avec caméra, bandes non amateur |
| `mission_1u_amateur.yaml`, `inputs_1u_amateur.yaml` | 1U amateur mission; its launch date is too close and its lifetime breaks rule D10, to show the flags / mission amateur 1U ; date de lancement trop proche et durée de vie contraire à la règle D10, pour montrer les signalements |

```
python -m gencube.regulatory pack examples/regulatory/mission_3u_eo.yaml --org examples/regulatory/organisation_example.yaml --inputs examples/regulatory/inputs_3u_eo.yaml -o /tmp/pack
python -m gencube.spectrum search examples/regulatory/mission_3u_eo.yaml --org examples/regulatory/organisation_example.yaml --inputs examples/regulatory/inputs_3u_eo.yaml --use satnogs=data/spectrum/samples/satnogs_transmitters_SYNTHETIC.json
```

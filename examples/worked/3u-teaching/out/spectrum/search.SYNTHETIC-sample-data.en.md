# Frequency search

> Draft for the authority concerned to assess. The information is not guaranteed, must be checked with that authority, and is not legal advice.

Candidate bands for each link of the radio plan, with the imported records near each one. This is a first sift before the talk with ISED and, for amateur bands, the IARU panel. No interference analysis is made.

- **Route:** developmental licence (from the mission's purpose and bands)
- **Orbit:** sso, 450 km
- The satellite count and lifetime are within the Resolution 32 limits. Its bands are shown only with --variant res32_sdm, because ISED's use of that regime is not known.

## Link ttc (both directions)

- Services searched: space operation, Earth exploration-satellite, space research (from the mission's purpose)
- Frequency in the radio plan: none yet
- Necessary bandwidth: 15.36 kHz (15K4F1D)

| Band | Service | Status | Footnotes | Bandwidth fits | Imported records in band | Row confidence |
|---|---|---|---|---|---|---|
| 137-138 MHz | space operation | primary | 5.208 | yes | no imported record | assumed, check Article 5 |
| 137-138 MHz | space research | primary | 5.208 | yes | no imported record | assumed, check Article 5 |
| 148-149.9 MHz | space operation | by footnote | 5.218 | yes | no imported record | assumed, check Article 5 |
| 400.15-401 MHz | space research | primary | 5.263 | yes | no imported record | assumed, check Article 5 |
| 400.15-401 MHz | space operation | secondary |  | yes | no imported record | assumed, check Article 5 |
| 401-402 MHz | space operation | primary |  | yes | SatNOGS DB 1 | assumed, check Article 5 |
| 401-403 MHz | Earth exploration-satellite | primary |  | yes | SatNOGS DB 1 | assumed, check Article 5 |
| 449.75-450.25 MHz | space operation | by footnote | 5.286 | yes | no imported record | assumed, check Article 5 |
| 449.75-450.25 MHz | space research | by footnote | 5.286 | yes | no imported record | assumed, check Article 5 |
| 2025-2110 MHz | space operation | primary | 5.391, 5.392 | yes | no imported record | assumed, check Article 5 |
| 2025-2110 MHz | Earth exploration-satellite | primary | 5.391, 5.392 | yes | no imported record | assumed, check Article 5 |
| 2025-2110 MHz | space research | primary | 5.391, 5.392 | yes | no imported record | assumed, check Article 5 |
| 2200-2290 MHz | space operation | primary | 5.392 | yes | SatNOGS DB 1 | assumed, check Article 5 |
| 2200-2290 MHz | Earth exploration-satellite | primary | 5.392 | yes | SatNOGS DB 1 | assumed, check Article 5 |
| 2200-2290 MHz | space research | primary | 5.392 | yes | SatNOGS DB 1 | assumed, check Article 5 |
| 7190-7250 MHz | Earth exploration-satellite | primary | 5.460A, 5.460B | yes | no imported record | assumed, check Article 5 |
| 8025-8400 MHz | Earth exploration-satellite | primary | 5.462A | yes | no imported record | assumed, check Article 5 |
| 8450-8500 MHz | space research | primary |  | yes | no imported record | assumed, check Article 5 |

- 137-138 MHz, space operation. Shared with meteorological-satellite and mobile-satellite downlinks.
- 148-149.9 MHz, space operation. Use is under a footnote that sets a bandwidth limit for each transmission and calls for agreement under No. 9.21; read the footnote for the figure.
- 400.15-401 MHz, space research. Shared with meteorological aids, meteorological-satellite and mobile-satellite services.
- 401-402 MHz, space operation. Shared with meteorological aids and with Earth-to-space links of the Earth exploration-satellite and meteorological-satellite services.
  - 401.5 MHz, NORAD 99903 [SatNOGS DB] (downlink; inactive; SYNTHETIC TM, BPSK, 4800 Bd, Space Operation, IARU: N/A)
  - 401.5 MHz, NORAD 99903 [SatNOGS DB] (downlink; inactive; SYNTHETIC TM, BPSK, 4800 Bd, Space Operation, IARU: N/A)
- 449.75-450.25 MHz, space operation. Use is under a footnote and subject to agreement under No. 9.21.
- 2025-2110 MHz, space operation. ISED consulted in 2026 on a licensing framework for this band; the final framework is pending (see pending_law.yaml).
- 2025-2110 MHz, Earth exploration-satellite. ISED consulted in 2026 on a licensing framework for this band; the final framework is pending (see pending_law.yaml).
- 2025-2110 MHz, space research. ISED consulted in 2026 on a licensing framework for this band; the final framework is pending (see pending_law.yaml).
- 2200-2290 MHz, space operation. ISED consulted in 2026 on a licensing framework for this band; the final framework is pending (see pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (downlink; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 2200-2290 MHz, Earth exploration-satellite. ISED consulted in 2026 on a licensing framework for this band; the final framework is pending (see pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (downlink; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 2200-2290 MHz, space research. ISED consulted in 2026 on a licensing framework for this band; the final framework is pending (see pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (downlink; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 8025-8400 MHz, Earth exploration-satellite. The usual band for Earth observation payload data.

Write the choice to `mission.radio_plan[ttc].frequency_mhz`, `mission.radio_plan[ttc].bandwidth_khz`, `mission.radio_plan[ttc].service`, `mission.radio_plan[ttc].band`, `mission.radio_plan[ttc].direction`, `inputs.links.ttc.modulation, inputs.links.ttc.data_rate_bps`; the pack then carries it into the filings.

## Link data-down (downlink)

- Services searched: space operation, Earth exploration-satellite, space research (from the mission's purpose)
- Frequency in the radio plan: none yet
- Necessary bandwidth: 2000 kHz (2M00G1D)

| Band | Service | Status | Footnotes | Bandwidth fits | Imported records in band | Row confidence |
|---|---|---|---|---|---|---|
| 2200-2290 MHz | space operation | primary | 5.392 | yes | SatNOGS DB 1 | assumed, check Article 5 |
| 2200-2290 MHz | Earth exploration-satellite | primary | 5.392 | yes | SatNOGS DB 1 | assumed, check Article 5 |
| 2200-2290 MHz | space research | primary | 5.392 | yes | SatNOGS DB 1 | assumed, check Article 5 |
| 8025-8400 MHz | Earth exploration-satellite | primary | 5.462A | yes | no imported record | assumed, check Article 5 |
| 8450-8500 MHz | space research | primary |  | yes | no imported record | assumed, check Article 5 |
| 137-138 MHz | space operation | primary | 5.208 | no | no imported record | assumed, check Article 5 |
| 137-138 MHz | space research | primary | 5.208 | no | no imported record | assumed, check Article 5 |
| 400.15-401 MHz | space research | primary | 5.263 | no | no imported record | assumed, check Article 5 |
| 400.15-401 MHz | space operation | secondary |  | no | no imported record | assumed, check Article 5 |
| 401-402 MHz | space operation | primary |  | no | SatNOGS DB 1 | assumed, check Article 5 |

- 2200-2290 MHz, space operation. ISED consulted in 2026 on a licensing framework for this band; the final framework is pending (see pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (downlink; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 2200-2290 MHz, Earth exploration-satellite. ISED consulted in 2026 on a licensing framework for this band; the final framework is pending (see pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (downlink; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 2200-2290 MHz, space research. ISED consulted in 2026 on a licensing framework for this band; the final framework is pending (see pending_law.yaml).
  - 2245 MHz, NORAD 99904 [SatNOGS DB] (downlink; active; SYNTHETIC S-band data, QPSK, 1e+06 Bd, Earth Exploration, IARU: N/A)
- 8025-8400 MHz, Earth exploration-satellite. The usual band for Earth observation payload data.
- 137-138 MHz, space operation. Shared with meteorological-satellite and mobile-satellite downlinks.
- 400.15-401 MHz, space research. Shared with meteorological aids, meteorological-satellite and mobile-satellite services.
- 401-402 MHz, space operation. Shared with meteorological aids and with Earth-to-space links of the Earth exploration-satellite and meteorological-satellite services.
  - 401.5 MHz, NORAD 99903 [SatNOGS DB] (downlink; inactive; SYNTHETIC TM, BPSK, 4800 Bd, Space Operation, IARU: N/A)

Write the choice to `mission.radio_plan[data-down].frequency_mhz`, `mission.radio_plan[data-down].bandwidth_khz`, `mission.radio_plan[data-down].service`, `mission.radio_plan[data-down].band`, `mission.radio_plan[data-down].direction`, `inputs.links.data-down.modulation, inputs.links.data-down.data_rate_bps`; the pack then carries it into the filings.

## Filing fields a choice fills

Once a frequency, bandwidth and service are written to the mission file, these fields are filled from them.

- `itu-filing` Frequency range, lower limit (MHz), per link (API) (frequency)
- `itu-filing` Frequency range, upper limit (MHz), per link (API) (frequency)
- `itu-filing` Assigned frequency (MHz), per link (notification) (frequency)
- `itu-filing` Assigned bandwidth (kHz), per link (notification) (bandwidth)
- `itu-filing` Class of station, per link (service)
- `itu-filing` Nature of service, per link (service)
- `itu-filing` Emission designator, per link (emission designator)
- `itu-filing` Carrier frequency (MHz), per link (frequency)
- `ised-space-station` Frequencies requested, per band (frequency)
- `ised-space-station` Amount of spectrum per band (kHz) (bandwidth)
- `ised-space-station` Direction of each link (direction)
- `ised-space-station` Radio service of each link (service)
- `ised-space-station` Allocation and footnotes matched to each link (allocation and footnotes)
- `ised-earth-station` Lower frequency limit of each link (MHz) (frequency)
- `ised-earth-station` Upper frequency limit of each link (MHz) (frequency)
- `ised-earth-station` Carrier frequency of each link (MHz) (frequency)
- `ised-earth-station` Occupied bandwidth of each link (kHz) (bandwidth)
- `ised-earth-station` Emission designator of each link (emission designator)
- `rsssa-licence` Item 17: uplink frequencies (MHz) (frequency)
- `rsssa-licence` Item 25: downlink frequencies (MHz) (frequency)
- `launch-licence-evidence` Transmit frequencies (MHz), per link (frequency)

## What this search cannot see

- SatNOGS DB: 5 records from satnogs_transmitters_SYNTHETIC.json, imported on 2026-12-15. Anything filed or changed since then is absent.
- No ISED extract is imported, so Canadian earth stations and licences are absent.
- No ITU export is imported, so filed satellite networks are absent.
- No IARU page is imported, so coordinations in process are absent.
- SatNOGS DB is crowd-sourced: entries can be missing, wrong or out of date, and satellites that nobody reported are absent.
- The public part of ITU Space Explorer lists networks without their emissions; that detail needs a login. Filings received and not yet published are absent.
- An IARU list page gives names and status only; frequencies are on the detail pages, and the site has no export.
- Terrestrial users of the same band near a ground station are absent unless the matching ISED extract is imported, and users in other countries are absent altogether.
- Assignments that other administrations have made and not notified are absent.
- Systems that are planned and not yet filed are absent.
- The search compares frequency ranges. It computes no link budget, power flux-density or interference level, and it does not apply the conditions of the footnotes.
- Rows of the allocations table marked assumed were written from general knowledge of Article 5 and must be checked.
- The Canadian Table of Frequency Allocations was not read at build time, so Canadian allocations and footnotes are unknown here.

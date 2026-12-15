# KiCad tool run on the generated board files

Unbuilt, unverified, not for flight. The boards below carry placeholder footprints and no tracks.
The run shows that each file loads and what a design-rule run reports on an unrouted placement. It is not a design-rule pass.
No schematic exists yet, so no electrical-rule check was run.

- kicad-cli: /usr/bin/kicad-cli 7.0.11
- Python with pcbnew: /usr/bin/python3

| Board | Loads | Footprints | Pads | Nets | Tracks | Outline (mm) | Rule violations reported | Unconnected items | Layer picture plotted by kicad-cli |
|---|---|---|---|---|---|---|---|---|---|
| gc-bench-mb | yes | 247 | 1866 | 730 | 0 | 395.1 x 330.1 | 322 | 499 | yes |
| | | | | | | | kinds: lib_footprint_issues 199, silk_over_copper 18, text_height 105, unconnected_items 499 | | |
| gc-blank-computer | yes | 1894 | 4009 | 567 | 0 | 90.27 x 95.99 | 212 | 499 | yes |
| | | | | | | | kinds: lib_footprint_issues 199, silk_over_copper 2, text_height 11, unconnected_items 499 | | |
| gc-blank-load | yes | 1866 | 3951 | 565 | 0 | 90.27 x 95.99 | 212 | 499 | yes |
| | | | | | | | kinds: lib_footprint_issues 199, silk_over_copper 2, text_height 11, unconnected_items 499 | | |
| gc-blank-power | yes | 2726 | 5665 | 1462 | 0 | 90.27 x 95.99 | 212 | 499 | yes |
| | | | | | | | kinds: lib_footprint_issues 199, silk_over_copper 2, text_height 11, unconnected_items 499 | | |

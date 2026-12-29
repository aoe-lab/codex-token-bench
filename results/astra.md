# Results: astra

codex-cli 0.180.0, gpt-6.3-astra, effort medium, sandbox danger-full-access. 12 runs from 2026-12-29T19:45:11+00:00 to 2026-12-29T19:53:09+00:00.

Every cell is the median, with the lowest and highest run in brackets. If the ranges of two setups overlap, the comparison says "no visible difference".

API price: https://developers.openai.com/api/docs/pricing (read 2026-12-28).

## add-feature

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 4/4 | 77,397 (69,227 to 88,461) | 75,388 (67,296 to 86,245) | 68,940 (60,974 to 79,111) | 2,046 (1,857 to 2,216) | 51 (35 to 64) | $0.1598 ($0.1515 to $0.1774) | 53s (48s to 77s) |

## fix-bug

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 4/4 | 66,093 (65,864 to 66,148) | 65,304 (65,222 to 65,475) | 60,370 (60,266 to 60,415) | 715 (642 to 820) | 18 (0 to 35) | $0.0927 ($0.0885 to $0.0974) | 36s (26s to 42s) |

## long-log

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 4/4 | 85,742 (69,700 to 104,190) | 84,894 (69,015 to 103,284) | 78,332 (62,899 to 95,480) | 848 (685 to 906) | 0 (0 to 0) | $0.1177 ($0.1015 to $0.1369) | 31s (27s to 47s) |

## All tasks together, one round each

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 12/12 | 231,448 (204,976 to 254,180) | 227,834 (201,592 to 250,451) | 209,496 (184,218 to 231,222) | 3,615 (3,384 to 3,729) | 66 (41 to 99) | $0.3751 ($0.3480 to $0.3955) | 127s (104s to 148s) |

## Did the plugin do anything?

- stock (nothing installed): nothing to show

## Notes

- Weekly allowance used: from 17% to 18% (whole percent steps; anything else you ran in that time is included).

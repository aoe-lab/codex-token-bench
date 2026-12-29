# Results: pilot

codex-cli 0.180.0, gpt-6.2-sol, effort medium, sandbox danger-full-access. 12 runs from 2026-12-29T17:15:40+00:00 to 2026-12-29T17:21:40+00:00.

Every cell is the median, with the lowest and highest run in brackets. If the ranges of two setups overlap, the comparison says "no visible difference".

API price: https://developers.openai.com/api/docs/pricing (read 2026-12-28).

## add-feature

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 1/1 | 117,861 (117,861 to 117,861) | 114,077 (114,077 to 114,077) | 105,802 (105,802 to 105,802) | 3,784 (3,784 to 3,784) | 739 (739 to 739) | $0.0650 ($0.0650 to $0.0650) | 98s (98s to 98s) |
| caveman | 1/1 | 129,371 (129,371 to 129,371) | 125,903 (125,903 to 125,903) | 115,947 (115,947 to 115,947) | 3,468 (3,468 to 3,468) | 830 (830 to 830) | $0.0662 ($0.0662 to $0.0662) | 85s (85s to 85s) |
| rtk | 1/1 | 114,954 (114,954 to 114,954) | 111,885 (111,885 to 111,885) | 104,189 (104,189 to 104,189) | 3,069 (3,069 to 3,069) | 525 (525 to 525) | $0.0565 ($0.0565 to $0.0565) | 84s (84s to 84s) |
| context-mode | 1/1 | 139,512 (139,512 to 139,512) | 136,068 (136,068 to 136,068) | 126,951 (126,951 to 126,951) | 3,444 (3,444 to 3,444) | 652 (652 to 652) | $0.0654 ($0.0654 to $0.0654) | 90s (90s to 90s) |

| Compared with stock | Total tokens | Output | API price | Time |
|---|---|---|---|---|
| caveman | +10%, too few runs | -8%, too few runs | +2%, too few runs | -13%, too few runs |
| rtk | -2%, too few runs | -19%, too few runs | -13%, too few runs | -14%, too few runs |
| context-mode | +18%, too few runs | -9%, too few runs | +1%, too few runs | -8%, too few runs |

## fix-bug

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 1/1 | 80,441 (80,441 to 80,441) | 79,406 (79,406 to 79,406) | 72,811 (72,811 to 72,811) | 1,035 (1,035 to 1,035) | 194 (194 to 194) | $0.0308 ($0.0308 to $0.0308) | 42s (42s to 42s) |
| caveman | 1/1 | 84,844 (84,844 to 84,844) | 83,809 (83,809 to 83,809) | 76,808 (76,808 to 76,808) | 1,035 (1,035 to 1,035) | 122 (122 to 122) | $0.0320 ($0.0320 to $0.0320) | 36s (36s to 36s) |
| rtk | 1/1 | 112,516 (112,516 to 112,516) | 111,084 (111,084 to 111,084) | 104,452 (104,452 to 104,452) | 1,432 (1,432 to 1,432) | 496 (496 to 496) | $0.0380 ($0.0380 to $0.0380) | 63s (63s to 63s) |
| context-mode | 1/1 | 107,559 (107,559 to 107,559) | 106,204 (106,204 to 106,204) | 100,143 (100,143 to 100,143) | 1,355 (1,355 to 1,355) | 167 (167 to 167) | $0.0357 ($0.0357 to $0.0357) | 62s (62s to 62s) |

| Compared with stock | Total tokens | Output | API price | Time |
|---|---|---|---|---|
| caveman | +5%, too few runs | +0%, too few runs | +4%, too few runs | -14%, too few runs |
| rtk | +40%, too few runs | +38%, too few runs | +23%, too few runs | +51%, too few runs |
| context-mode | +34%, too few runs | +31%, too few runs | +16%, too few runs | +47%, too few runs |

## long-log

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 1/1 | 141,729 (141,729 to 141,729) | 139,718 (139,718 to 139,718) | 126,158 (126,158 to 126,158) | 2,011 (2,011 to 2,011) | 65 (65 to 65) | $0.0598 ($0.0598 to $0.0598) | 60s (60s to 60s) |
| caveman | 1/1 | 149,335 (149,335 to 149,335) | 148,114 (148,114 to 148,114) | 133,673 (133,673 to 133,673) | 1,221 (1,221 to 1,221) | 61 (61 to 61) | $0.0545 ($0.0545 to $0.0545) | 49s (49s to 49s) |
| rtk | 1/1 | 189,354 (189,354 to 189,354) | 187,008 (187,008 to 187,008) | 175,523 (175,523 to 175,523) | 2,346 (2,346 to 2,346) | 69 (69 to 69) | $0.0640 ($0.0640 to $0.0640) | 67s (67s to 67s) |
| context-mode | 1/1 | 135,316 (135,316 to 135,316) | 134,025 (134,025 to 134,025) | 125,619 (125,619 to 125,619) | 1,291 (1,291 to 1,291) | 33 (33 to 33) | $0.0423 ($0.0423 to $0.0423) | 58s (58s to 58s) |

| Compared with stock | Total tokens | Output | API price | Time |
|---|---|---|---|---|
| caveman | +5%, too few runs | -39%, too few runs | -9%, too few runs | -19%, too few runs |
| rtk | +34%, too few runs | +17%, too few runs | +7%, too few runs | +12%, too few runs |
| context-mode | -5%, too few runs | -36%, too few runs | -29%, too few runs | -4%, too few runs |

## All tasks together, one round each

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 3/3 | 340,031 (340,031 to 340,031) | 333,201 (333,201 to 333,201) | 304,771 (304,771 to 304,771) | 6,830 (6,830 to 6,830) | 998 (998 to 998) | $0.1556 ($0.1556 to $0.1556) | 200s (200s to 200s) |
| caveman | 3/3 | 363,550 (363,550 to 363,550) | 357,826 (357,826 to 357,826) | 326,428 (326,428 to 326,428) | 5,724 (5,724 to 5,724) | 1,013 (1,013 to 1,013) | $0.1527 ($0.1527 to $0.1527) | 170s (170s to 170s) |
| rtk | 3/3 | 416,824 (416,824 to 416,824) | 409,977 (409,977 to 409,977) | 384,164 (384,164 to 384,164) | 6,847 (6,847 to 6,847) | 1,090 (1,090 to 1,090) | $0.1585 ($0.1585 to $0.1585) | 214s (214s to 214s) |
| context-mode | 3/3 | 382,387 (382,387 to 382,387) | 376,297 (376,297 to 376,297) | 352,713 (352,713 to 352,713) | 6,090 (6,090 to 6,090) | 852 (852 to 852) | $0.1433 ($0.1433 to $0.1433) | 209s (209s to 209s) |

| Compared with stock | Total tokens | Output | API price | Time |
|---|---|---|---|---|
| caveman | +7%, too few runs | -16%, too few runs | -2%, too few runs | -15%, too few runs |
| rtk | +23%, too few runs | +0%, too few runs | +2%, too few runs | +7%, too few runs |
| context-mode | +12%, too few runs | -11%, too few runs | -8%, too few runs | +5%, too few runs |

## Did the plugin do anything?

- stock (nothing installed): nothing to show
- caveman (caveman v5.1.0): add-feature 1: {"rules_in_session": true}; fix-bug 1: {"rules_in_session": true}; long-log 1: {"rules_in_session": true}
- rtk (rtk v1.4.0): add-feature 1: {"instructions_in_session": true, "commands": 8, "commands_showing_rtk": 6, "rtk_gain": {"total_commands": 10, "total_input": 1373, "total_output": 1373, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 15, "avg_time_ms": 1, "oversized_excluded": 0}}; long-log 1: {"instructions_in_session": true, "commands": 10, "commands_showing_rtk": 7, "rtk_gain": {"total_commands": 22, "total_input": 5536, "total_output": 3970, "total_saved": 1566, "avg_savings_pct": 28.28757225433526, "total_time_ms": 80, "avg_time_ms": 4, "oversized_excluded": 1}}; fix-bug 1: {"instructions_in_session": true, "commands": 8, "commands_showing_rtk": 5, "rtk_gain": {"total_commands": 11, "total_input": 1393, "total_output": 1295, "total_saved": 98, "avg_savings_pct": 7.035175879396985, "total_time_ms": 17, "avg_time_ms": 1, "oversized_excluded": 0}}
- context-mode (context-mode 2.2.25): long-log 1: {"mcp_tool_calls": {"ctx_resume": 1, "ctx_execute": 3}, "tools_named_in_session": true}; fix-bug 1: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; add-feature 1: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}

## Notes

- Weekly allowance used: from 5% to 7% (whole percent steps; anything else you ran in that time is included).

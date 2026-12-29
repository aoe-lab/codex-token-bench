# Results: main

codex-cli 0.180.0, gpt-6.2-sol, effort medium, sandbox danger-full-access. 60 runs from 2026-12-29T17:23:20+00:00 to 2026-12-29T17:54:00+00:00.

Every cell is the median, with the lowest and highest run in brackets. If the ranges of two setups overlap, the comparison says "no visible difference".

API price: https://developers.openai.com/api/docs/pricing (read 2026-12-28).

## add-feature

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 5/5 | 119,534 (100,612 to 142,826) | 116,447 (97,207 to 138,537) | 108,417 (89,300 to 129,488) | 3,339 (3,087 to 4,289) | 785 (408 to 970) | $0.0596 ($0.0578 to $0.0739) | 82s (73s to 98s) |
| caveman | 5/5 | 110,387 (107,616 to 154,168) | 107,407 (105,052 to 150,587) | 100,103 (96,484 to 140,183) | 2,980 (2,564 to 3,676) | 484 (387 to 850) | $0.0566 ($0.0524 to $0.0706) | 95s (62s to 104s) |
| rtk | 5/5 | 132,797 (113,151 to 140,730) | 129,627 (110,311 to 137,003) | 121,534 (103,094 to 127,961) | 3,170 (2,840 to 3,727) | 638 (556 to 1,065) | $0.0600 ($0.0531 to $0.0682) | 80s (76s to 112s) |
| context-mode | 5/5 | 160,057 (119,184 to 174,073) | 156,269 (115,168 to 169,866) | 147,002 (106,500 to 160,491) | 3,788 (3,342 to 4,207) | 962 (502 to 1,056) | $0.0695 ($0.0667 to $0.0769) | 104s (98s to 125s) |

| Compared with stock | Total tokens | Output | API price | Time |
|---|---|---|---|---|
| caveman | -8%, no visible difference | -11%, no visible difference | -5%, no visible difference | +16%, no visible difference |
| rtk | +11%, no visible difference | -5%, no visible difference | +1%, no visible difference | -2%, no visible difference |
| context-mode | +34%, no visible difference | +13%, no visible difference | +17%, no visible difference | +27%, no visible difference |

## fix-bug

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 5/5 | 92,924 (79,304 to 99,152) | 91,681 (78,394 to 97,779) | 85,878 (72,165 to 90,650) | 1,243 (895 to 1,492) | 244 (85 to 384) | $0.0326 ($0.0286 to $0.0371) | 38s (29s to 56s) |
| caveman | 5/5 | 85,059 (84,201 to 87,688) | 83,904 (83,282 to 86,334) | 77,701 (76,409 to 78,364) | 1,155 (875 to 1,354) | 165 (112 to 293) | $0.0311 ($0.0306 to $0.0378) | 41s (32s to 55s) |
| rtk | 5/5 | 108,423 (91,421 to 114,017) | 107,372 (90,445 to 112,787) | 101,492 (84,747 to 105,413) | 1,060 (976 to 1,230) | 217 (111 to 241) | $0.0324 ($0.0296 to $0.0376) | 45s (41s to 53s) |
| context-mode | 5/5 | 108,098 (91,579 to 125,247) | 106,955 (90,493 to 124,142) | 100,823 (85,104 to 117,572) | 1,143 (1,086 to 1,478) | 211 (139 to 415) | $0.0354 ($0.0301 to $0.0370) | 53s (40s to 73s) |

| Compared with stock | Total tokens | Output | API price | Time |
|---|---|---|---|---|
| caveman | -8%, no visible difference | -7%, no visible difference | -5%, no visible difference | +8%, no visible difference |
| rtk | +17%, no visible difference | -15%, no visible difference | -1%, no visible difference | +18%, no visible difference |
| context-mode | +16%, no visible difference | -8%, no visible difference | +9%, no visible difference | +40%, no visible difference |

## long-log

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 5/5 | 138,152 (122,553 to 151,971) | 137,124 (121,071 to 149,881) | 125,686 (106,139 to 134,843) | 1,482 (1,028 to 2,090) | 32 (0 to 63) | $0.0553 ($0.0452 to $0.0645) | 51s (37s to 62s) |
| caveman | 5/5 | 148,639 (123,537 to 155,376) | 146,205 (122,013 to 153,739) | 131,855 (109,427 to 138,853) | 1,538 (1,507 to 2,434) | 21 (0 to 219) | $0.0596 ($0.0473 to $0.0662) | 49s (40s to 59s) |
| rtk | 5/5 | 144,917 (126,099 to 171,517) | 143,790 (125,092 to 170,229) | 133,816 (115,620 to 158,872) | 1,288 (1,007 to 1,638) | 21 (0 to 39) | $0.0472 ($0.0406 to $0.0639) | 51s (40s to 58s) |
| context-mode | 5/5 | 164,092 (153,013 to 181,603) | 162,467 (151,268 to 179,350) | 151,600 (141,033 to 165,461) | 1,682 (1,532 to 2,253) | 27 (0 to 97) | $0.0515 ($0.0502 to $0.0669) | 68s (59s to 74s) |

| Compared with stock | Total tokens | Output | API price | Time |
|---|---|---|---|---|
| caveman | +8%, no visible difference | +4%, no visible difference | +8%, no visible difference | -5%, no visible difference |
| rtk | +5%, no visible difference | -13%, no visible difference | -15%, no visible difference | -2%, no visible difference |
| context-mode | +19%, higher | +13%, no visible difference | -7%, no visible difference | +32%, no visible difference |

## All tasks together, one round each

| Setup | Done right | Total tokens | Input | of it cached | Output | of it reasoning | API price | Time |
|---|---|---|---|---|---|---|---|---|
| stock | 15/15 | 364,029 (302,469 to 368,761) | 357,781 (296,753 to 361,968) | 328,533 (267,763 to 336,904) | 6,248 (5,516 to 6,793) | 990 (652 to 1,278) | $0.1517 ($0.1350 to $0.1601) | 169s (158s to 197s) |
| caveman | 15/15 | 344,691 (315,926 to 394,603) | 337,988 (310,936 to 388,230) | 309,412 (282,320 to 355,534) | 6,373 (4,990 to 6,703) | 899 (535 to 1,033) | $0.1451 ($0.1354 to $0.1647) | 176s (134s to 204s) |
| rtk | 15/15 | 390,816 (335,204 to 416,737) | 384,991 (330,221 to 410,321) | 359,525 (307,077 to 383,723) | 5,518 (4,983 to 6,416) | 879 (692 to 1,297) | $0.1446 ($0.1268 to $0.1644) | 184s (161s to 205s) |
| context-mode | 15/15 | 418,728 (382,739 to 472,975) | 411,729 (375,636 to 466,131) | 386,293 (351,597 to 440,903) | 6,844 (6,053 to 7,451) | 1,190 (717 to 1,505) | $0.1564 ($0.1500 to $0.1734) | 232s (213s to 256s) |

| Compared with stock | Total tokens | Output | API price | Time |
|---|---|---|---|---|
| caveman | -5%, no visible difference | +2%, no visible difference | -4%, no visible difference | +4%, no visible difference |
| rtk | +7%, no visible difference | -12%, no visible difference | -5%, no visible difference | +9%, no visible difference |
| context-mode | +15%, higher | +10%, no visible difference | +3%, no visible difference | +37%, higher |

## Did the plugin do anything?

- stock (nothing installed): nothing to show
- caveman (caveman v5.1.0): add-feature 1: {"rules_in_session": true}; fix-bug 1: {"rules_in_session": true}; long-log 1: {"rules_in_session": true}; long-log 2: {"rules_in_session": true}; add-feature 2: {"rules_in_session": true}; fix-bug 2: {"rules_in_session": true}; long-log 3: {"rules_in_session": true}; add-feature 3: {"rules_in_session": true}; fix-bug 3: {"rules_in_session": true}; long-log 4: {"rules_in_session": true}; add-feature 4: {"rules_in_session": true}; fix-bug 4: {"rules_in_session": true}; long-log 5: {"rules_in_session": true}; fix-bug 5: {"rules_in_session": true}; add-feature 5: {"rules_in_session": true}
- rtk (rtk v1.4.0): add-feature 1: {"instructions_in_session": true, "commands": 9, "commands_showing_rtk": 7, "rtk_gain": {"total_commands": 11, "total_input": 1487, "total_output": 1487, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 15, "avg_time_ms": 1, "oversized_excluded": 0}}; long-log 1: {"instructions_in_session": true, "commands": 13, "commands_showing_rtk": 11, "rtk_gain": {"total_commands": 23, "total_input": 5817, "total_output": 4264, "total_saved": 1553, "avg_savings_pct": 26.697610452123087, "total_time_ms": 92, "avg_time_ms": 4, "oversized_excluded": 1}}; fix-bug 1: {"instructions_in_session": true, "commands": 8, "commands_showing_rtk": 5, "rtk_gain": {"total_commands": 9, "total_input": 1095, "total_output": 1095, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 15, "avg_time_ms": 2, "oversized_excluded": 0}}; fix-bug 2: {"instructions_in_session": true, "commands": 8, "commands_showing_rtk": 5, "rtk_gain": {"total_commands": 13, "total_input": 1413, "total_output": 1413, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 15, "avg_time_ms": 1, "oversized_excluded": 0}}; long-log 2: {"instructions_in_session": true, "commands": 11, "commands_showing_rtk": 9, "rtk_gain": {"total_commands": 20, "total_input": 3945, "total_output": 3867, "total_saved": 78, "avg_savings_pct": 1.977186311787072, "total_time_ms": 38, "avg_time_ms": 2, "oversized_excluded": 1}}; add-feature 2: {"instructions_in_session": true, "commands": 7, "commands_showing_rtk": 4, "rtk_gain": {"total_commands": 11, "total_input": 1430, "total_output": 1430, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 14, "avg_time_ms": 1, "oversized_excluded": 0}}; fix-bug 3: {"instructions_in_session": true, "commands": 9, "commands_showing_rtk": 6, "rtk_gain": {"total_commands": 11, "total_input": 1380, "total_output": 1380, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 14, "avg_time_ms": 1, "oversized_excluded": 0}}; long-log 3: {"instructions_in_session": true, "commands": 8, "commands_showing_rtk": 7, "rtk_gain": {"total_commands": 22, "total_input": 3633, "total_output": 3588, "total_saved": 45, "avg_savings_pct": 1.2386457473162675, "total_time_ms": 60, "avg_time_ms": 3, "oversized_excluded": 1}}; add-feature 3: {"instructions_in_session": true, "commands": 8, "commands_showing_rtk": 6, "rtk_gain": {"total_commands": 10, "total_input": 1373, "total_output": 1373, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 16, "avg_time_ms": 2, "oversized_excluded": 0}}; fix-bug 4: {"instructions_in_session": true, "commands": 10, "commands_showing_rtk": 7, "rtk_gain": {"total_commands": 13, "total_input": 1879, "total_output": 1823, "total_saved": 56, "avg_savings_pct": 2.9803086748270355, "total_time_ms": 39, "avg_time_ms": 3, "oversized_excluded": 0}}; long-log 4: {"instructions_in_session": true, "commands": 11, "commands_showing_rtk": 9, "rtk_gain": {"total_commands": 19, "total_input": 5528, "total_output": 4001, "total_saved": 1527, "avg_savings_pct": 27.623010130246023, "total_time_ms": 66, "avg_time_ms": 3, "oversized_excluded": 1}}; add-feature 4: {"instructions_in_session": true, "commands": 9, "commands_showing_rtk": 7, "rtk_gain": {"total_commands": 10, "total_input": 1474, "total_output": 1474, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 13, "avg_time_ms": 1, "oversized_excluded": 0}}; add-feature 5: {"instructions_in_session": true, "commands": 8, "commands_showing_rtk": 6, "rtk_gain": {"total_commands": 10, "total_input": 1373, "total_output": 1373, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 15, "avg_time_ms": 1, "oversized_excluded": 0}}; fix-bug 5: {"instructions_in_session": true, "commands": 9, "commands_showing_rtk": 6, "rtk_gain": {"total_commands": 12, "total_input": 1393, "total_output": 1393, "total_saved": 0, "avg_savings_pct": 0.0, "total_time_ms": 25, "avg_time_ms": 2, "oversized_excluded": 0}}; long-log 5: {"instructions_in_session": true, "commands": 9, "commands_showing_rtk": 8, "rtk_gain": {"total_commands": 22, "total_input": 3533, "total_output": 3445, "total_saved": 88, "avg_savings_pct": 2.4908010189640533, "total_time_ms": 65, "avg_time_ms": 3, "oversized_excluded": 1}}
- context-mode (context-mode 2.2.25): long-log 1: {"mcp_tool_calls": {"ctx_resume": 1, "ctx_execute": 5}, "tools_named_in_session": true}; fix-bug 1: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; add-feature 1: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; long-log 2: {"mcp_tool_calls": {"ctx_resume": 1, "ctx_execute": 4}, "tools_named_in_session": true}; add-feature 2: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; fix-bug 2: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; add-feature 3: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; long-log 3: {"mcp_tool_calls": {"ctx_resume": 1, "ctx_execute": 5}, "tools_named_in_session": true}; fix-bug 3: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; add-feature 4: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; fix-bug 4: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; long-log 4: {"mcp_tool_calls": {"ctx_resume": 1, "ctx_execute": 3}, "tools_named_in_session": true}; long-log 5: {"mcp_tool_calls": {"ctx_resume": 1, "ctx_execute": 4}, "tools_named_in_session": true}; fix-bug 5: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}; add-feature 5: {"mcp_tool_calls": {"ctx_resume": 1}, "tools_named_in_session": true}

## Notes

- Weekly allowance used: from 7% to 17% (whole percent steps; anything else you ran in that time is included).

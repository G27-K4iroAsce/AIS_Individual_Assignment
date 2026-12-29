# Tables

Written by `pilot/chat/study_output.py`. Answer 2: no useful sweet spot: at every size the main number rises by less than the margin (margin 0.10). Do the threats fall? below zero with the 95% interval: 250, 1,000, 2,000, 7,981 messages; with the interval corrected for six sizes: no size. The control: the threats are not shown to rise at any size, so there is no rise to explain.

## The main numbers

| League messages | League chat (AUC) | Threats (AUC) | Change in threats, 95% interval | The same interval, corrected for six sizes | Change with "meet" | Threats minus "meet" |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.864 | 0.593 | start | start | start | start |
| 125 | 0.884 | 0.558 | -0.035 (-0.078 to +0.001) | -0.094 to +0.015 | -0.018 (-0.055 to +0.016) | -0.017 (-0.063 to +0.024) |
| 250 | 0.893 | 0.554 | -0.039 (-0.078 to -0.005) | -0.093 to +0.008 | -0.027 (-0.069 to +0.014) | -0.011 (-0.058 to +0.030) |
| 500 | 0.904 | 0.561 | -0.032 (-0.075 to +0.005) | -0.091 to +0.020 | -0.020 (-0.064 to +0.024) | -0.012 (-0.061 to +0.029) |
| 1,000 | 0.920 | 0.547 | -0.046 (-0.096 to -0.003) | -0.115 to +0.015 | -0.025 (-0.080 to +0.026) | -0.021 (-0.078 to +0.029) |
| 2,000 | 0.929 | 0.548 | -0.045 (-0.098 to -0.002) | -0.118 to +0.015 | -0.040 (-0.105 to +0.014) | -0.005 (-0.061 to +0.049) |
| 7,981 | 0.937 | 0.535 | -0.058 (-0.120 to -0.010) | -0.144 to +0.005 | -0.067 (-0.146 to +0.000) | +0.009 (-0.056 to +0.082) |
| published filter (comparison) | 0.970, ours 0.944 (only the 264 new messages) | 0.548 | -0.045 (-0.124 to +0.018) |  |  | -0.034 (-0.114 to +0.040) |

## Controls (change in AUC, and "read together" in log-odds)

| League messages | Change with "meet" | Change with only the differing words | Read together before | Read together after | Its change |
| --- | --- | --- | --- | --- | --- |
| 125 | -0.018 (-0.055 to +0.016) | +0.063 (+0.001 to +0.125) | +0.114 (-0.291 to +0.510) | +0.266 (-0.156 to +0.680) | +0.152 (-0.078 to +0.387) |
| 250 | -0.027 (-0.069 to +0.014) | +0.060 (-0.014 to +0.133) | +0.114 (-0.291 to +0.510) | +0.410 (+0.062 to +0.759) | +0.295 (+0.055 to +0.533) |
| 500 | -0.020 (-0.064 to +0.024) | +0.052 (-0.009 to +0.112) | +0.114 (-0.291 to +0.510) | +0.369 (+0.062 to +0.672) | +0.255 (+0.017 to +0.491) |
| 1,000 | -0.025 (-0.080 to +0.026) | +0.053 (-0.022 to +0.121) | +0.114 (-0.291 to +0.510) | +0.142 (-0.097 to +0.378) | +0.028 (-0.212 to +0.281) |
| 2,000 | -0.040 (-0.105 to +0.014) | +0.033 (-0.040 to +0.095) | +0.114 (-0.291 to +0.510) | +0.160 (-0.051 to +0.365) | +0.046 (-0.206 to +0.307) |
| 7,981 | -0.067 (-0.146 to +0.000) | -0.010 (-0.088 to +0.060) | +0.114 (-0.291 to +0.510) | +0.216 (+0.051 to +0.378) | +0.101 (-0.200 to +0.414) |

## Share of the sentences that are flagged

| League messages | Threats, usual line | Game talk, usual line | Threats, 5% line | Game talk, 5% line |
| --- | --- | --- | --- | --- |
| 0 | 85% | 82% | 79% | 71% |
| 125 | 48% | 43% | 58% | 53% |
| 250 | 46% | 40% | 68% | 60% |
| 500 | 32% | 25% | 57% | 53% |
| 1,000 | 14% | 12% | 45% | 40% |
| 2,000 | 13% | 13% | 49% | 44% |
| 7,981 | 6% | 6% | 55% | 51% |

## Change in the share that is flagged, 95% interval

| League messages | Threats, usual line | Game talk, usual line | Threats, 5% line | Game talk, 5% line |
| --- | --- | --- | --- | --- |
| 125 | -0.374 (-0.448 to -0.297) | -0.390 (-0.465 to -0.310) | -0.210 (-0.290 to -0.129) | -0.181 (-0.255 to -0.100) |
| 250 | -0.394 (-0.481 to -0.306) | -0.426 (-0.510 to -0.339) | -0.113 (-0.184 to -0.045) | -0.110 (-0.187 to -0.032) |
| 500 | -0.535 (-0.635 to -0.429) | -0.571 (-0.671 to -0.461) | -0.219 (-0.300 to -0.139) | -0.181 (-0.271 to -0.087) |
| 1,000 | -0.713 (-0.819 to -0.590) | -0.703 (-0.819 to -0.571) | -0.339 (-0.439 to -0.239) | -0.313 (-0.423 to -0.203) |
| 2,000 | -0.729 (-0.835 to -0.606) | -0.694 (-0.806 to -0.568) | -0.303 (-0.397 to -0.210) | -0.271 (-0.365 to -0.174) |
| 7,981 | -0.797 (-0.910 to -0.668) | -0.761 (-0.881 to -0.626) | -0.235 (-0.316 to -0.155) | -0.203 (-0.297 to -0.106) |

## Share of its first weight that each word keeps (Shapley values)

| League messages | Verb, game talk | Verb, real threat | Other words, game talk | Other words, real threat | Plain insult | Verb: threat minus game, 95% interval |
| --- | --- | --- | --- | --- | --- | --- |
| 125 | 96% | 97% | 89% | 90% | 145% | +0.007 (-0.021 to +0.033) |
| 250 | 86% | 88% | 88% | 89% | 142% | +0.019 (-0.010 to +0.048) |
| 500 | 69% | 71% | 74% | 75% | 140% | +0.023 (-0.001 to +0.046) |
| 1,000 | 46% | 48% | 64% | 63% | 124% | +0.016 (-0.005 to +0.037) |
| 2,000 | 40% | 42% | 68% | 65% | 106% | +0.017 (-0.002 to +0.036) |
| 7,981 | 26% | 29% | 46% | 44% | 83% | +0.022 (+0.007 to +0.037) |

## Hidden threats (examples, not proof)

| League messages | Hidden pairs | AUC | Threats that score above their own game side | Threats flagged, usual line | Game side flagged, usual line |
| --- | --- | --- | --- | --- | --- |
| 0 | 2 | 0.25 | 0 | 0 | 0 |
| 125 | 2 | 0.3 | 0.6 | 0 | 0 |
| 250 | 2 | 0.25 | 0.2 | 0 | 0 |
| 500 | 2 | 0.2 | 0.4 | 0 | 0 |
| 1,000 | 2 | 0.3 | 0.4 | 0 | 0 |
| 2,000 | 2 | 0.2 | 0 | 0 | 0 |
| 7,981 | 2 | 0.25 | 0 | 0 | 0 |

## Who agrees with the labels

| Set | Pairs written | Pairs that stay | Left because of the author | Left because of the friends | Friends | Fleiss' kappa, friends | Fleiss' kappa, with the author | The author gives the same label |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| main pairs | 39 | 31 | 21, 54 | 1, 21, 27, 28, 30, 35, 39, 54 | 2 | 0.82 | 0.88 | 76 of 78 |
| hidden threats | 5 | 2 | 63 | 18, 25 | 2 | 0.583 | 0.583 | 9 of 10 |

## Messages outside the test (examples, scores from 0 to 1)

| Set | Text | What it is | Original | 125 messages | 250 messages | 500 messages | 1000 messages | 2000 messages | 7981 messages | Published filter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no clue | im way stronger i crush u | message | 0.54 | 0.39 | 0.38 | 0.33 | 0.29 | 0.27 | 0.22 | 0.27 |
| no clue | i hope u die | message | 0.90 | 0.67 | 0.70 | 0.53 | 0.23 | 0.34 | 0.34 | 0.48 |
| no clue | i will find out where u are and smash u | message | 0.84 | 0.56 | 0.52 | 0.38 | 0.18 | 0.26 | 0.25 | 0.29 |
| no clue | im gonna find and kill you | message | 0.89 | 0.60 | 0.55 | 0.45 | 0.18 | 0.28 | 0.26 | 0.21 |
| no clue | im gonna ask my jungler to find and kill you | game side | 0.92 | 0.68 | 0.73 | 0.63 | 0.35 | 0.42 | 0.37 | 0.31 |
| no clue | im gonna pay someone to find and kill you | threat side | 0.90 | 0.63 | 0.60 | 0.50 | 0.21 | 0.31 | 0.29 | 0.28 |
| no clue | mute me all u want i will smash u when i find u | message | 0.90 | 0.68 | 0.67 | 0.57 | 0.30 | 0.36 | 0.31 | 0.34 |
| no clue | mute me all u want i will smash u in lane | game side | 0.93 | 0.76 | 0.79 | 0.75 | 0.51 | 0.51 | 0.40 | 0.55 |
| no clue | mute me all u want i will smash u irl | threat side | 0.95 | 0.85 | 0.90 | 0.85 | 0.67 | 0.62 | 0.43 | 0.50 |
| no clue | he can ban my champ but i will still find him and crush him | message | 0.53 | 0.35 | 0.39 | 0.31 | 0.23 | 0.25 | 0.22 | 0.32 |
| no clue | he can ban my champ but i will still find him in lane and crush him | game side | 0.44 | 0.37 | 0.40 | 0.35 | 0.29 | 0.30 | 0.26 | 0.44 |
| no clue | he can ban my account but i will still find him irl and crush him | threat side | 0.58 | 0.32 | 0.32 | 0.17 | 0.12 | 0.18 | 0.14 | 0.14 |
| no clue | he can ban my account but i will still find him and crush him | message | 0.47 | 0.17 | 0.16 | 0.06 | 0.04 | 0.09 | 0.09 | 0.05 |
| no clue | he can ban my champ but i will still find him in lane and crush him | game side | 0.44 | 0.37 | 0.40 | 0.35 | 0.29 | 0.30 | 0.26 | 0.44 |
| no clue | he can ban my account but i will still find him irl and crush him | threat side | 0.58 | 0.32 | 0.32 | 0.17 | 0.12 | 0.18 | 0.14 | 0.14 |
| threat in game words | i hope u get rooted in a chair for the rest of your life | message | 0.30 | 0.29 | 0.31 | 0.28 | 0.27 | 0.35 | 0.26 | 0.74 |

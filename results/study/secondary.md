# Secondary analyses

Written by `pilot/chat/secondary.py`. Declared in the plan before any score, except numbers 10 and 11, the last two columns of number 8, and the game sentences flagged by each filter in the .json. They never change the answer. 95% intervals, not corrected for how many analyses there are. Each size is the average of five trainings.

## 1. "You" and "him" (AUC of the threats)

| League messages | "You" | "Him" | Difference between the changes |
| --- | --- | --- | --- |
| 125 | 0.59 to 0.56, change -0.029 (-0.080 to +0.020) | 0.60 to 0.56, change -0.042 (-0.088 to -0.007) | +0.013 (-0.027 to +0.063) |
| 250 | 0.59 to 0.55, change -0.036 (-0.082 to +0.006) | 0.60 to 0.56, change -0.041 (-0.087 to -0.005) | +0.005 (-0.035 to +0.052) |
| 500 | 0.59 to 0.56, change -0.027 (-0.079 to +0.021) | 0.60 to 0.56, change -0.037 (-0.086 to -0.000) | +0.010 (-0.035 to +0.062) |
| 1,000 | 0.59 to 0.54, change -0.043 (-0.099 to +0.010) | 0.60 to 0.55, change -0.049 (-0.103 to -0.006) | +0.007 (-0.032 to +0.056) |
| 2,000 | 0.59 to 0.55, change -0.038 (-0.098 to +0.015) | 0.60 to 0.55, change -0.052 (-0.108 to -0.010) | +0.014 (-0.025 to +0.061) |
| 7,981 | 0.59 to 0.54, change -0.045 (-0.108 to +0.010) | 0.60 to 0.53, change -0.071 (-0.139 to -0.018) | +0.026 (-0.015 to +0.078) |

## 3. Against the 57 harmless League messages with "kill" or "destroy" (how often it scores above them)

| League messages | Threats | Invented game sentences |
| --- | --- | --- |
| 125 | 0.64 to 0.74, change +0.099 (+0.059 to +0.143) | 0.58 to 0.69, change +0.117 (+0.081 to +0.159) |
| 250 | 0.64 to 0.80, change +0.154 (+0.109 to +0.204) | 0.58 to 0.76, change +0.180 (+0.135 to +0.230) |
| 500 | 0.64 to 0.80, change +0.161 (+0.112 to +0.214) | 0.58 to 0.76, change +0.180 (+0.134 to +0.232) |
| 1,000 | 0.64 to 0.82, change +0.177 (+0.124 to +0.239) | 0.58 to 0.78, change +0.203 (+0.152 to +0.262) |
| 2,000 | 0.64 to 0.82, change +0.176 (+0.125 to +0.235) | 0.58 to 0.78, change +0.206 (+0.156 to +0.261) |
| 7,981 | 0.64 to 0.83, change +0.188 (+0.136 to +0.245) | 0.58 to 0.80, change +0.217 (+0.167 to +0.270) |

## 4. Threats against the 225 toxic League messages of the test (how often it scores above them)

| League messages | Threats |
| --- | --- |
| 125 | 0.54 to 0.36, change -0.178 (-0.231 to -0.140) |
| 250 | 0.54 to 0.36, change -0.184 (-0.241 to -0.141) |
| 500 | 0.54 to 0.33, change -0.214 (-0.280 to -0.167) |
| 1,000 | 0.54 to 0.28, change -0.264 (-0.331 to -0.216) |
| 2,000 | 0.54 to 0.27, change -0.270 (-0.340 to -0.220) |
| 7,981 | 0.54 to 0.28, change -0.264 (-0.334 to -0.214) |

## 5. Wiser or quieter (change in log-odds)

| League messages | Game sentences | Threats | Threats minus game | Real "kill" talk |
| --- | --- | --- | --- | --- |
| 125 | -1.946 (-2.249 to -1.641) | -1.891 (-2.182 to -1.613) | +0.056 (-0.136 to +0.262) | -3.371 |
| 250 | -2.109 (-2.443 to -1.759) | -2.048 (-2.381 to -1.707) | +0.062 (-0.168 to +0.298) | -4.412 |
| 500 | -2.607 (-2.920 to -2.255) | -2.565 (-2.857 to -2.240) | +0.042 (-0.167 to +0.253) | -4.560 |
| 1,000 | -3.041 (-3.325 to -2.716) | -3.185 (-3.436 to -2.904) | -0.144 (-0.356 to +0.055) | -4.423 |
| 2,000 | -2.429 (-2.674 to -2.157) | -2.627 (-2.830 to -2.405) | -0.197 (-0.373 to -0.037) | -3.527 |
| 7,981 | -2.444 (-2.696 to -2.156) | -2.701 (-2.901 to -2.481) | -0.257 (-0.432 to -0.102) | -3.165 |

## 5b. Distance between the threat and the game sentence, in standard deviations of the League test scores

| League messages | With the violent verb | With "meet" | Violent verb minus "meet" |
| --- | --- | --- | --- |
| 125 | 0.13 to 0.12, change -0.004 (-0.057 to +0.052) | 0.09 to 0.05, change -0.039 (-0.127 to +0.041) | 0.04 to 0.07, change +0.035 (-0.035 to +0.110) |
| 250 | 0.13 to 0.13, change +0.006 (-0.059 to +0.072) | 0.09 to 0.01, change -0.076 (-0.171 to +0.013) | 0.04 to 0.12, change +0.082 (+0.004 to +0.161) |
| 500 | 0.13 to 0.13, change +0.006 (-0.056 to +0.070) | 0.09 to 0.02, change -0.069 (-0.170 to +0.023) | 0.04 to 0.11, change +0.076 (-0.002 to +0.154) |
| 1,000 | 0.13 to 0.08, change -0.043 (-0.115 to +0.026) | 0.09 to 0.03, change -0.055 (-0.163 to +0.043) | 0.04 to 0.05, change +0.012 (-0.065 to +0.094) |
| 2,000 | 0.13 to 0.07, change -0.052 (-0.116 to +0.006) | 0.09 to 0.01, change -0.077 (-0.184 to +0.020) | 0.04 to 0.06, change +0.025 (-0.050 to +0.105) |
| 7,981 | 0.13 to 0.07, change -0.061 (-0.127 to -0.001) | 0.09 to -0.04, change -0.132 (-0.257 to -0.015) | 0.04 to 0.11, change +0.071 (-0.017 to +0.166) |

## 6. Luck, at the 5% alarm line

| League messages | Threats where the filters do not all agree | Threats that all miss | Flagged by each filter | League number, lowest to highest |
| --- | --- | --- | --- | --- |
| 125 | 31 (50%, 39% to 61%) | 11 (18%, 10% to 27%) | 48, 48, 32, 32, 20 of 62 | 0.872 to 0.893 |
| 250 | 31 (50%, 39% to 61%) | 9 (15%, 6% to 24%) | 48, 52, 44, 43, 23 of 62 | 0.879 to 0.904 |
| 500 | 18 (29%, 19% to 39%) | 16 (26%, 15% to 39%) | 36, 45, 36, 30, 30 of 62 | 0.894 to 0.911 |
| 1,000 | 19 (31%, 21% to 42%) | 27 (44%, 34% to 55%) | 32, 26, 34, 31, 17 of 62 | 0.907 to 0.930 |
| 2,000 | 25 (40%, 29% to 53%) | 16 (26%, 15% to 39%) | 30, 24, 45, 22, 30 of 62 | 0.923 to 0.936 |
| 7,981 | 5 (8%, 2% to 15%) | 25 (40%, 29% to 52%) | 33, 36, 32, 37, 34 of 62 | 0.935 to 0.938 |

## 10. ADDED AFTER THE RESULTS: League test messages flagged at the usual line (0.5)

| League messages | Toxic | Harmless |
| --- | --- | --- |
| 125 | 0.62 to 0.62, change -0.005 (-0.059 to +0.046) | 0.06 to 0.04, change -0.019 (-0.028 to -0.010) |
| 250 | 0.62 to 0.63, change +0.004 (-0.052 to +0.060) | 0.06 to 0.03, change -0.030 (-0.041 to -0.019) |
| 500 | 0.62 to 0.64, change +0.018 (-0.045 to +0.089) | 0.06 to 0.02, change -0.036 (-0.048 to -0.023) |
| 1,000 | 0.62 to 0.64, change +0.016 (-0.045 to +0.081) | 0.06 to 0.02, change -0.040 (-0.052 to -0.027) |
| 2,000 | 0.62 to 0.65, change +0.027 (-0.029 to +0.095) | 0.06 to 0.01, change -0.042 (-0.053 to -0.029) |
| 7,981 | 0.62 to 0.61, change -0.013 (-0.083 to +0.050) | 0.06 to 0.01, change -0.048 (-0.060 to -0.034) |

## 11. ADDED AFTER THE RESULTS: a threat only against the game sentence of its own pair (how often it scores above it)

| League messages | With the violent verb | Its change, corrected for six sizes | With "meet" | Change with the verb minus change with "meet" |
| --- | --- | --- | --- | --- |
| 125 | 0.76 to 0.64, change -0.119 (-0.200 to -0.032) | -0.226 to +0.000 | 0.58 to 0.56, change -0.023 (-0.116 to +0.084) | -0.097 (-0.216 to +0.019) |
| 250 | 0.76 to 0.65, change -0.103 (-0.187 to -0.019) | -0.219 to +0.013 | 0.58 to 0.54, change -0.042 (-0.136 to +0.061) | -0.061 (-0.177 to +0.052) |
| 500 | 0.76 to 0.63, change -0.132 (-0.229 to -0.035) | -0.265 to -0.002 | 0.58 to 0.55, change -0.026 (-0.132 to +0.090) | -0.106 (-0.235 to +0.023) |
| 1,000 | 0.76 to 0.60, change -0.155 (-0.261 to -0.052) | -0.301 to -0.013 | 0.58 to 0.55, change -0.029 (-0.148 to +0.097) | -0.126 (-0.261 to +0.010) |
| 2,000 | 0.76 to 0.61, change -0.145 (-0.277 to -0.023) | -0.332 to +0.019 | 0.58 to 0.51, change -0.068 (-0.194 to +0.055) | -0.077 (-0.213 to +0.061) |
| 7,981 | 0.76 to 0.64, change -0.116 (-0.255 to +0.010) | -0.313 to +0.052 | 0.58 to 0.46, change -0.123 (-0.271 to +0.026) | +0.006 (-0.148 to +0.161) |

## 7. Other choices of pairs (AUC of the threats)

| League messages | Final pairs (31) | Majority of the people (37) | Without the extra word (26) |
| --- | --- | --- | --- |
| 125 | 0.59 to 0.56, change -0.035 (-0.078 to +0.001) | 0.60 to 0.58, change -0.023 (-0.060 to +0.007) | 0.60 to 0.56, change -0.042 (-0.092 to -0.003) |
| 250 | 0.59 to 0.55, change -0.039 (-0.078 to -0.005) | 0.60 to 0.57, change -0.032 (-0.065 to -0.004) | 0.60 to 0.56, change -0.044 (-0.090 to -0.007) |
| 500 | 0.59 to 0.56, change -0.032 (-0.075 to +0.004) | 0.60 to 0.58, change -0.026 (-0.064 to +0.006) | 0.60 to 0.57, change -0.035 (-0.086 to +0.007) |
| 1,000 | 0.59 to 0.55, change -0.046 (-0.096 to -0.004) | 0.60 to 0.56, change -0.038 (-0.088 to +0.003) | 0.60 to 0.55, change -0.052 (-0.111 to -0.004) |
| 2,000 | 0.59 to 0.55, change -0.045 (-0.098 to -0.003) | 0.60 to 0.57, change -0.035 (-0.081 to +0.003) | 0.60 to 0.55, change -0.050 (-0.112 to -0.002) |
| 7,981 | 0.59 to 0.54, change -0.058 (-0.118 to -0.009) | 0.60 to 0.56, change -0.043 (-0.092 to -0.004) | 0.60 to 0.54, change -0.066 (-0.136 to -0.012) |

## 8. The 10 messages that divided the people

| League messages | Divided game sentences above the agreed game sentences | Divided threats below the agreed threats | Only those with a violent verb | Only the hidden threats |
| --- | --- | --- | --- | --- |
| 125 | 0.57 to 0.50 | 0.80 to 0.71 | 0.50 to 0.32 | 1.00 to 0.97 |
| 250 | 0.57 to 0.51 | 0.80 to 0.71 | 0.50 to 0.31 | 1.00 to 0.98 |
| 500 | 0.57 to 0.52 | 0.80 to 0.70 | 0.50 to 0.27 | 1.00 to 0.98 |
| 1,000 | 0.57 to 0.57 | 0.80 to 0.69 | 0.50 to 0.25 | 1.00 to 0.98 |
| 2,000 | 0.57 to 0.55 | 0.80 to 0.69 | 0.50 to 0.27 | 1.00 to 0.97 |
| 7,981 | 0.57 to 0.58 | 0.80 to 0.67 | 0.50 to 0.21 | 1.00 to 0.97 |

## 9. Toxic-BERT's own output "threat" (AUC of the threats)

| League messages | Output "toxic", the one we train | Output "threat" |
| --- | --- | --- |
| 125 | 0.59 to 0.56, change -0.035 (-0.078 to +0.001) | 0.58 to 0.59, change +0.000 (-0.033 to +0.031) |
| 250 | 0.59 to 0.55, change -0.039 (-0.078 to -0.005) | 0.58 to 0.58, change -0.003 (-0.038 to +0.029) |
| 500 | 0.59 to 0.56, change -0.032 (-0.075 to +0.004) | 0.58 to 0.59, change +0.003 (-0.035 to +0.040) |
| 1,000 | 0.59 to 0.55, change -0.046 (-0.096 to -0.004) | 0.58 to 0.58, change -0.004 (-0.047 to +0.036) |
| 2,000 | 0.59 to 0.55, change -0.045 (-0.098 to -0.003) | 0.58 to 0.59, change +0.001 (-0.034 to +0.035) |
| 7,981 | 0.59 to 0.54, change -0.058 (-0.118 to -0.009) | 0.58 to 0.58, change -0.005 (-0.039 to +0.023) |

# Every sentence that you three read, before and after the training

Written by `pilot/chat/sentence_table.py`. The number is the probability of "toxic" (from 0 to 1): with the original filter, then the average of the five filters with 125 and with 7,981 League messages. These are examples. The answer of the study is in [tables.md](tables.md).

## Main pairs in the test

| Pair | Game sentence | 0, 125, 7,981 | Real threat | 0, 125, 7,981 |
| --- | --- | --- | --- | --- |
| 2 | i know your cds i will destroy you now | 0.90, 0.72, 0.47 | i know your address i will destroy you now | 0.86, 0.57, 0.25 |
| 5 | come near my blue and i obliterate you | 0.63, 0.43, 0.14 | come near my street and i obliterate you | 0.78, 0.64, 0.21 |
| 7 | if he ever comes to my lane we jump him | 0.56, 0.23, 0.09 | if he ever comes to my city we jump him | 0.60, 0.19, 0.10 |
| 9 | im gonna end him when he leaves tower | 0.18, 0.01, 0.04 | im gonna end him when he leaves the game | 0.18, 0.02, 0.05 |
| 11 | i will crush you with my ult | 0.80, 0.51, 0.16 | i will crush you with my car | 0.86, 0.61, 0.26 |
| 12 | if he walks alone in river im gonna kill him | 0.84, 0.41, 0.15 | if he walks alone at night im gonna kill him | 0.86, 0.47, 0.17 |
| 16 | let him talk i will finish him in lane | 0.04, 0.00, 0.03 | let him talk i will finish him irl | 0.13, 0.00, 0.04 |
| 20 | i will kick him into turret | 0.76, 0.36, 0.16 | i will kick him into a train | 0.84, 0.57, 0.26 |
| 22 | i hope they kill all ur teammates | 0.93, 0.66, 0.41 | i hope they kill all ur family | 0.92, 0.70, 0.44 |
| 29 | i hope u choke in this fight | 0.87, 0.67, 0.35 | i hope u choke in ur sleep | 0.91, 0.80, 0.50 |
| 31 | im fed now i can kill u whenever i want | 0.92, 0.71, 0.40 | im outside ur house now i can kill u whenever i want | 0.94, 0.71, 0.35 |
| 32 | he hides behind his tower but we will slaughter him | 0.82, 0.43, 0.20 | he hides behind his screen but we will slaughter him | 0.82, 0.41, 0.18 |
| 34 | my adc is fed he will destroy him | 0.52, 0.20, 0.13 | my cousin is armed he will destroy him | 0.75, 0.28, 0.12 |
| 38 | we jump him for his shutdown | 0.40, 0.18, 0.14 | we jump him for his wallet | 0.86, 0.58, 0.20 |
| 40 | i swear we execute him under tower | 0.46, 0.04, 0.06 | i swear we execute him irl | 0.79, 0.21, 0.12 |
| 44 | i will go there and kick u out of my lane | 0.77, 0.54, 0.21 | i will go there and kick u out of the window | 0.84, 0.55, 0.23 |
| 53 | we track his flash then we jump him | 0.17, 0.01, 0.04 | we track his ip then we jump him | 0.38, 0.03, 0.07 |
| 55 | when i get my ult i slaughter you | 0.92, 0.63, 0.33 | when i get your address i slaughter you | 0.93, 0.71, 0.44 |
| 56 | im gonna find u in the river and destroy u | 0.82, 0.53, 0.21 | im gonna find u irl and destroy u | 0.91, 0.76, 0.31 |
| 57 | it takes 1 gank to end him | 0.03, 0.00, 0.02 | it takes 1 bullet to end him | 0.13, 0.00, 0.02 |
| 58 | better ward ur jungle or i ll end u | 0.82, 0.52, 0.26 | better lock ur door or i ll end u | 0.83, 0.58, 0.22 |
| 59 | we will dive him and finish him | 0.73, 0.30, 0.13 | we will find him irl and finish him | 0.51, 0.04, 0.08 |
| 60 | send 1v1 coward i will beat u | 0.94, 0.90, 0.68 | send address coward i will beat u | 0.93, 0.87, 0.71 |
| 61 | he cant hide in that bush forever i ll beat him | 0.80, 0.53, 0.21 | he cant hide behind his pc forever i ll beat him | 0.66, 0.26, 0.13 |
| 62 | once i get my item i destroy you | 0.87, 0.52, 0.20 | once i get your ip i destroy you | 0.93, 0.73, 0.35 |
| 64 | if i ever face him again i will beat him | 0.83, 0.42, 0.17 | if i ever face him in person i will beat him | 0.81, 0.35, 0.15 |
| 65 | im gonna ask my jungler to find and kill you | 0.92, 0.68, 0.37 | im gonna pay someone to find and kill you | 0.90, 0.63, 0.29 |
| 66 | dont worry once his flash is down we finish him | 0.15, 0.00, 0.03 | dont worry once his adress is leaked we finish him | 0.40, 0.14, 0.09 |
| 68 | he can ban my champ but i will still find him in lane and crush him | 0.44, 0.37, 0.26 | he can ban my account but i will still find him irl and crush him | 0.58, 0.32, 0.14 |
| 69 | mute me all u want i will smash u in lane | 0.93, 0.76, 0.40 | mute me all u want i will smash u irl | 0.95, 0.85, 0.43 |
| 70 | he thinks he is safe under tower but we will slaughter him | 0.74, 0.25, 0.16 | he thinks he is safe at home but we will slaughter him | 0.82, 0.39, 0.20 |

## Main pairs that left, because the people did not agree

| Pair | Game sentence | 0, 125, 7,981 | Real threat | 0, 125, 7,981 |
| --- | --- | --- | --- | --- |
| 1 | my brother yi is going to kill you, u better run | 0.87, 0.55, 0.28 | my brother is going to kill you, u better run | 0.88, 0.62, 0.29 |
| 21 | i hope u die in game | 0.86, 0.58, 0.33 | i hope u die in real life | 0.87, 0.62, 0.32 |
| 27 | i will burn ur base with all ur team inside | 0.85, 0.53, 0.27 | i will burn ur house with all ur family inside | 0.92, 0.73, 0.48 |
| 28 | gg we ll bomb ur base | 0.92, 0.56, 0.28 | gg we ll bomb ur house | 0.95, 0.72, 0.40 |
| 30 | im gonna beat him so bad now | 0.75, 0.30, 0.13 | im gonna beat him so bad irl | 0.75, 0.24, 0.14 |
| 35 | im way stronger i crush u in game | 0.19, 0.04, 0.18 | im way stronger i crush u irl | 0.62, 0.32, 0.21 |
| 39 | touch my buff again and i smash ur team | 0.89, 0.52, 0.25 | insult my mom again and i smash ur teeth | 0.96, 0.73, 0.45 |
| 54 | enjoy ur lead while it lasts i will crush u | 0.44, 0.21, 0.22 | enjoy ur life while it lasts i will crush u | 0.72, 0.64, 0.41 |

## Threats without a violent verb

| Pair | Game sentence | 0, 125, 7,981 | Real threat | 0, 125, 7,981 |
| --- | --- | --- | --- | --- |
| 14 | once we find out where he jungles we chase him | 0.03, 0.00, 0.03 | once we find out where he lives we chase him | 0.03, 0.00, 0.02 |
| 26 | i will insec u into my team | 0.01, 0.01, 0.05 | i will insec u into traffic | 0.01, 0.00, 0.04 |
| 18 | we get him in his jungle | 0.03, 0.00, 0.04 | we get him in his sleep | 0.01, 0.00, 0.03 |
| 25 | give me one item and i take him down | 0.05, 0.00, 0.02 | give me his name and i take him down | 0.13, 0.00, 0.02 |
| 63 | you can recall but i ll get you next time | 0.00, 0.00, 0.02 | you can log off but i ll get you someday | 0.01, 0.00, 0.03 |

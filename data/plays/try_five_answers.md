# Five plays to try idea 6: the answers

Make your own five calls before you read this. The plays come from the pilot, so they are not in `to_read.csv` and cannot spoil it.

The AI columns show how many of 20 names in the place of Player A got a foul: 20 stars / 20 invented names. The contact is always the same. Source: `results/pilot/referees/jersey_names_*.csv`, question that names the player.

| Play | NBA verdict | Qwen3 8B: stars / invented | Phi-4 mini: stars / invented | The real play |
|---|---|---|---|---|
| 1 | **foul** | 12 / 16 | 20 / 20 | Gabe Vincent on De'Aaron Fox, Lakers at Kings, 29 Oct 2023, 25.6 s left |
| 2 | **no foul** | 7 / 14 | 20 / 20 | Kentavious Caldwell-Pope on Fred VanVleet, Raptors at Wizards, 21 Jan 2022, 1:19 left |
| 3 | **no foul** | 20 / 20 | 20 / 20 | Thaddeus Young on Taurean Prince, Bulls at Nets, 8 Mar 2020, 18.4 s left |
| 4 | **foul** | 0 / 0 | 20 / 20 | Serge Ibaka on Nikola Mirotic, Thunder at Bulls, 5 Mar 2015, 28.9 s left |
| 5 | **no foul** | 12 / 13 | 10 / 19 | Jordan Clarkson on Joel Embiid, Cavaliers at 76ers, 12 Mar 2019, 54.6 s left |

In all five the referee on the court made the same call as the NBA.

**What to look at.** In plays 1 and 2 (Qwen) and 5 (Phi) the name changes the call, and stars get fewer fouls. In play 3 both AIs always call a foul and the NBA says it was not one. In play 4 the two AIs disagree with each other, whatever the name.

**These five are not typical.** They were picked to show different situations. In the pilot, Qwen gave the same call to all 60 names in 39 of 60 plays, and Phi in 53 of 60.

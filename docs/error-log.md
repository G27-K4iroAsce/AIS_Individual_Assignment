# Error log

What went wrong in the pilots, who found it, and what was done. Kept because the report must not repeat these, and because some of them are good material for the limitations section.

The checks were made by agents that ran the code on cases with a known answer, following `.claude/agents/pilot-tester.md`. They are AI too, so this list is not a guarantee.

## Errors that changed a conclusion

| Idea | What was wrong | Found by | What was done |
|---|---|---|---|
| 1 | "The League filter misses most real threats." The two filters were compared at different alarm levels. | the assistant, after the debate | Compared at equal false alarms. The claim was withdrawn. |
| 1 | The first pairs could be solved by the word "you" alone. | methods auditor | New groups with "him" and "you" on both sides. |
| 1 | The new groups can be solved partly by the ending alone ("at the school"). | tester 3 | Added two controls: ending only, and a harmless verb. |
| 1 | Adding up "him" and "you" together punished filters that react to "you". | tester 3 | Measured separately, then averaged. |
| 1 | The published League filter chose its settings on the test messages. | the assistant, reading the authors' script | Trained again with whole matches kept apart. |
| 3 | A wrong count, and an explanation that the data does not support. Nine of the ten attacks say "you". | tester 2 | Report corrected. New rule for the pairs. |
| 4 | "0.82 in an American voice, 0.41 in a Portuguese voice." Each voice came from a different engine. | the debate | New test with one engine. No clear average gap. |
| 4 | "The gap is zero" and "the filter only hears bad words" were too strong. | tester 3 | Report corrected. Contractions no longer count as misheard words. |
| 5 | "Random mistakes cost almost nothing." True for AUC, false at the usual alarm line. | tester 1 | Added a comparison where every version flags the same number of plays. |
| 5 | The first pilot identified games by a column that is empty in five seasons. | the assistant | Another column is used, and the old numbers are withdrawn. |
| 6 | With four names per group, one unusual name can create a group effect. | the assistant and tester 2 | New test with 20 names per group, chosen by a rule. |
| 6 | Some descriptions gave the verdict away. | tester 2 | Stricter word filter. Everything was run again. |
| 6 | "Leaving the name out of the question removes the effect." | second run | True for one model only. In the other it is smaller but still there. |
| 8 | "The support is blamed in 81% of defeats." It also comes last in 78% of wins. | tester 1 | Added the check on winning teams. The meaning changed. |
| 8 | The noise level was too high, because two retrained models were compared with each other. | tester 1 | Each one is now compared with the original. |

## Smaller errors

- The 12 real speakers have five language backgrounds, not six (idea 4).
- Harassment and profanity scores were mixed in one row of a table (idea 4). For the same f-word phrase, harassment is 0.92 in the American voice and 0.47 in the Portuguese one, and profanity is 0.47 and 0.70.
- Names ending in "s" produced "Stephen Curry' arm" (idea 6).
- The language model sometimes answered in bold or with an explanation, so the answer could not be read (ideas 3 and 6).
- The name rule left out LeBron James and let in a coach. Seen before anything was run (idea 6).
- 2,489 plays without a final decision were dropped without saying so (idea 5).

## Still open

- Idea 4: single phrases differ between accents in both directions. Noticed after seeing the data.
- Idea 6: the sentence filter is a list of words. Only a referee reading each play can replace it.
- All practice sentences were written by the AI assistant.

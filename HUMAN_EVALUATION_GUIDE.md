# Human evaluation — final required activity

This part cannot be honestly completed by software: the scores must come from real people. No ratings have been fabricated.

## Rater 1 (120 lines)
1. Open `results/human_ratings_blinded.csv`.
2. Independently rate every line. Set `rater` to `Rater 1`, `reads_well` to an integer 1–5, and `invents` to `yes` or `no`.
3. Do not open `results/human_rating_key.csv` until both raters have finished. Do not discuss scores with Rater 2.

## Rater 2 (40 lines)
1. Give `results/human_ratings_rater2.csv` to a second person.
2. They independently rate all 40 lines using the same 1–5 and yes/no scales, set `rater` to `Rater 2`, and save the file. They must not see Rater 1 scores or the setting key.

## Calculate results
After the two files are completed, run `python collect_human_evaluation.py`. It validates the ratings, writes `results/human_ratings.csv`, calculates exact agreement for the overlapping 40 lines (separately for readability and invented-fact labels), and creates `results/human_agreement.json`. Then update the People and measures section in `FINDINGS.md` with the measured values and one real example where human judgement disagrees with the automatic fact checker.

Do not guess scores, fill ratings on behalf of other people, or claim agreement before the script has run successfully.

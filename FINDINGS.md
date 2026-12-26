# Findings: tiny announcement generator

## 1. Bug log

| # | File and function | What was wrong | Test that exposed it | Fix |
|---|---|---|---|---|
| 1 | `ngram.py` — `normalise_time` | Time formats and AM/PM conversion were not normalised; `hrs` remained. | `test_times` | Convert valid 12-hour/24-hour and dotted times to `HH:MM`; remove `hrs`. |
| 2 | `ngram.py` — `normalise_line` | HTML tags were not removed and times were not normalised. | `test_entities_tags_and_spaces`, `test_full_line_with_time` | Replace tags with spaces and apply time normalisation in the required order. |
| 3 | `ngram.py` — `clean_corpus` | Duplicate detection happened on raw lines rather than normalised, eligible lines. | `test_clean_rules`, `test_clean_corpus_size` | Normalise, filter empty/cut-off lines, then deduplicate cleaned lines. |
| 4 | `ngram.py` — `tokenize` | Whitespace splitting kept punctuation attached to words. | `test_tokenize`, `test_round_trip_on_corpus` | Use the provided `TOKEN_RE`. |
| 5 | `ngram.py` — `prob` | Add-k denominator omitted vocabulary size. | `test_probabilities_sum_to_one`, `test_unknown_word_is_unk` | Use `count(context) + k * V`. |
| 6 | `ngram.py` — `perplexity` | Used base-10 logarithms while the formula requires natural logs. | `test_perplexity_uses_natural_log` | Use `math.log`. |
| 7 | `ngram.py` — decoding | Temperature divided probabilities rather than raising them to `1/T`; top-k was missing and top-p dropped the threshold-reaching token. | `test_temperature`, `test_top_k`, `test_top_p_keeps_the_token_that_reaches_p` | Implement power temperature, deterministic top-k and inclusive nucleus filtering. |
| 8 | `metrics.py`, `fact_check.py` | Diversity/copy metrics and timetable parsing/checking were unfinished. | `test_distinct_2`, `test_copy_rate`, `test_parse`, `test_valid`, `test_wrong_jetty_or_vessel_is_impossible` | Implemented n-gram uniqueness, exact copy rate and claim matching against timetable rows. |

## 2. Cleaning

| Raw lines | Removed: empty | Removed: cut off | Removed: duplicates | Clean lines |
|---:|---:|---:|---:|---:|
| 3200 | 26 | 54 | 2062 | 1058 |

## 3. Perplexity on held-out lines

| n | k | Perplexity |
|---:|---:|---:|
| 2 | 1.0 | 12.694 |
| 2 | 0.1 | 6.732 |
| 2 | 0.01 | 5.164 |
| 3 | 1.0 | 17.340 |
| 3 | 0.1 | 6.154 |
| 3 | 0.01 | 3.535 |

## 4. Generation (trigram, k = 0.01, 200 lines per setting)

| Setting | Distinct-2 | Copy rate | Valid | Impossible | No claim | Hallucination rate |
|---|---:|---:|---:|---:|---:|---:|
| greedy | 0.0050 | 0.0000 | 200 | 0 | 0 | 0.0000 |
| sample_t1.0 | 0.7227 | 0.0100 | 18 | 38 | 144 | 0.6786 |
| sample_t0.5 | 0.1028 | 0.0400 | 44 | 92 | 64 | 0.6765 |
| sample_t1.5 | 0.9393 | 0.0000 | 3 | 5 | 192 | 0.6250 |
| top_k5 | 0.0699 | 0.0300 | 36 | 70 | 94 | 0.6604 |
| top_p0.9 | 0.5705 | 0.0150 | 27 | 54 | 119 | 0.6667 |

The greedy output was the same for all 200 samples. A sample impossible line from `sample_t1.5` is: “passengers for rajhans ghat will leave from passengers a 15:10 15:20 30 13:00 10:40 09:45 06:00 17:00 notebook smoking mv 17:30 12:15 collect 20 of monthly 3 late 12:30 ridden 10:50 08:10 12:15 19:30 10:00 kanakchampa glasses 30 07:10 18:30”.

## 5. Questions

**Q1.** The trigram with `n=3, k=0.01` had the lowest held-out perplexity: **3.535**. The vocabulary has 275 tokens. With `k=1`, the smoothing mass `k × V` is large, so probability is spread across many words that are unlikely in a particular context. The smaller `k=0.01` applies less smoothing and better preserves the observed context counts in this corpus.

**Q2.** Greedy decoding always chooses the highest-probability next token for each context. Starting from the same empty history therefore follows the same sequence every time, producing one repeated line. Its copy rate is **0.0000**, so none of the 200 generated lines exactly matches a cleaned training line. This is not proof that it contains no memorised phrases; it only means the complete line is not an exact copy.

**Q3.** The measured hallucination rates were **0.6765** at temperature 0.5, **0.6786** at 1.0 and **0.6250** at 1.5. The lower temperature did not make this generator more truthful: its rate was almost the same as 1.0 and slightly higher. Temperature changes the sampling distribution, not the model's access to timetable truth. At 1.5 only 8 lines had a time-and-destination claim, so its rate is based on a small denominator (5 impossible out of 8 claimed lines).

**Q4.** One impossible line is the long `sample_t1.5` example quoted above. A trigram uses only the previous two tokens to choose the next token. It can therefore join a locally plausible continuation after “passengers for”, then choose “rajhans ghat”, and later continue from short two-token contexts with fragments such as times, “notebook”, “smoking” and “mv”. Each local transition may have appeared in the training text, but the model does not check whether the complete combination is a real scheduled departure. The fact checker finds the first time (`15:10`) and destination (`rajhans`) and cannot find a matching timetable row.

**Q5.** The extra experiment changed the model from a trigram (`n=3`) to a four-gram (`n=4`), keeping `k=0.01`, 200 samples and temperature 1.0. The four-gram produced a hallucination rate of **0.4355** (27 impossible out of 62 lines with time-and-destination claims), copy rate **0.0300**, and distinct-2 **0.8427**. Compared with the trigram at temperature 1.0 (hallucination **0.6786**, copy **0.0100**), this run had fewer impossible claims but a slightly higher exact-copy rate. It is one seeded experiment, not proof that four-grams are always safer.

**Q6.** This small model shows that fluent-looking text can be assembled from patterns without checking whether the combined statement is true. A larger language model can have the same basic failure: plausible wording is not evidence that a fact is correct. Before an announcement is read aloud, a staff member should verify its departure time, destination, jetty, vessel and operating-day status against the authoritative live timetable. The system should reject or flag any mismatch and require human approval. Safety-critical announcements should never be published from generated text alone.

## 6. People and measures — human rating still required

A blinded rating sheet is provided at `results/human_ratings_blinded.csv`, containing 20 sampled lines from each of the six settings in shuffled order. `results/human_rating_key.csv` maps the IDs back to settings. Two real raters must independently fill `reads_well` (1–5) and `invents` (yes/no); the second rater should rate at least 40 lines without seeing the setting or the first rater's scores. The companion `results/human_ratings.csv` has the requested `line,setting,rater,reads_well,invents` columns for the final combined records.

**Not completed:** no human scores or inter-rater agreement are claimed here. Do not submit this section as complete until actual ratings have been collected, the CSV has been filled, agreement has been calculated, and one disagreement between human judgement and an automatic measure has been discussed. Fabricating ratings would invalidate the experiment.

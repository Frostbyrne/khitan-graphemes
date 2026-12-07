---
title: "Khitan small script: grapheme distribution predicts sound class (validated), with pre-registered predictions for undeciphered graphemes"
---

# Khitan small script: grapheme distribution predicts sound class

*An internal, falsifiable test on the machine-readable Khitan small script corpus, with pre-registered predictions for the graphemes Kane (2009) left unread.*

Code and data: <https://github.com/Frostbyrne/khitan-graphemes>

## What was done

- **Corpus.**
  - We used every Khitan small script text currently available in Unicode: 8 texts on Wikisource (CC BY-SA 4.0), transcribed after Kane 2009.
  - That gives 3,883 undamaged words (blocks), 9,846 grapheme tokens and 333 grapheme types.
  - We joined these to Kane's (2009) readings as listed by BabelStone. Kane's list covers 99.8% of tokens and leaves 53 corpus graphemes (188 tokens) unread.
  - The machine-readable corpus is released as `data/kss_corpus.json` (CC BY-SA 4.0).
- **Question.** Does a grapheme's *distribution* predict properties of its *sound value*? Distribution here means where it sits in the block (initial, medial, final, alone) and which graphemes precede and follow it (PPMI-weighted).
- **Properties tested:**
  - the value begins with a vowel
  - the value ends with a vowel
  - the value is a pure vowel
  - the value is back-vowel (a/o/u) rather than front (e)
- **Test.**
  - Leave-one-out k-nearest-neighbours (k=5, cosine) over the 198 graphemes that have a Kane phonetic value and occur at least 3 times.
  - Statistic: balanced accuracy.
  - Null: the same procedure with the labels permuted across graphemes (1,000 permutations).

## Results

| Property (Kane value) | n | Balanced accuracy | Null mean / 95th pct | p (perm.) | Min. freq 5 |
|---|---|---|---|---|---|
| Vowel-initial | 198 | **0.70** | 0.50 / 0.56 | ≤0.001 | 0.70, p≤0.001 |
| Vowel-final | 198 | **0.62** | 0.50 / 0.57 | ≤0.001 | 0.62, p=0.003 |
| Pure vowel | 198 | **0.60** | 0.50 / 0.53 | 0.002 | 0.58, p=0.006 |
| Back vs front (harmony) | 148 | **0.74** | 0.50 / 0.54 | ≤0.001 | 0.71, p≤0.001 |

The distributional profile of a Khitan grapheme carries real, transferable information about the *kind* of sound it writes: vowel or consonant onset, open or closed, harmony class. This is the expected signature of a phonographic component in a script with vowel harmony. It also gives a model-independent check that can be applied to any proposed reading.

**Caveat on circularity.** Some of Kane's values were themselves inferred partly from context and vowel harmony, so this test cannot fully separate "the script behaves phonologically" from "Kane's readings are internally consistent". Both are informative, but neither is proof of any single value.

## Pre-registered predictions for unread graphemes

For the 21 graphemes that Kane left unread and that occur at least 3 times, we publish the model's class predictions (vote shares out of 5) **before** any comparison with later readings: `PREREGISTERED_PREDICTIONS.json`.

SHA-256 of the file: `07641e0ca2b88e8671b63748386d8c424c6a6b0d786a2503c9d24f0711a7849f`. It is also attached to release v1.0.

Any future reading of these graphemes can be scored against them. Given the accuracies above, a reading that contradicts a high-vote prediction on several properties deserves scrutiny.

## What we could not do (honest negatives)

- **No temporal held-out test is possible with public data.**
  - The newest values we could map to Unicode (Peng 2023, *Acta Orientalia Hung.* 76: 647–663, using CWJ numbering = Kane numbering for undecimalled glyphs) mostly *revise* graphemes Kane had already read: 066, 160, 282 and 320.
  - The one grapheme Kane left blank (198) occurs once in the corpus.
  - The 2017 CWJ table of 300 values is print-only.
- **Kane vs Peng disputes** (anecdotal, n=4). The class-level out-of-sample predictions:
  - 066 *tủ*/*e*: favour Kane's *tủ*, which matches on 3 of 4 properties against 0 of 4 for *e*.
  - 320 *yỏ*/*bul*: weakly favour Kane.
  - 282 *fẻi*/*ku*: weakly favour Peng's *ku*, on the back vowel.
  - 160 *giỏ*/*pa*: cannot tell them apart.
  - These are not evidence of correctness at this sample size.
- **No lexical (Mongolic cognate) decipherment was attempted.** We found no openly licensed, machine-readable Mongolic comparative lexicon, and Khitan is para-Mongolic, so cognate signal would be weak. This remains the natural next step for anyone with such a lexicon.

## Reproduce

```
./fetch_data.sh && python3 src/parse_kane.py && python3 src/build_corpus.py
python3 src/distributional_test.py 3   # validation + predictions (minimum frequency 3)
python3 src/distributional_test.py 5   # robustness
```

## Sources

- Kane, D. 2009, *The Kitan Language and Script*, Brill. Readings as listed at <https://www.babelstone.co.uk/Khitan/Kane2009List.html>.
- Wikisource Khitan portal (CC BY-SA 4.0): <https://wikisource.org/wiki/Wikisource:Main_Page/Khitan>
- West, A., source mappings for Khitan small script in Unicode: <https://www.babelstone.co.uk/Khitan/KSS_Mappings.pdf>
- Peng, D. 2023, *Acta Orientalia Hung.* 76(4): 647–663: <https://real.mtak.hu/191998/1/062-article-p647.pdf>
- Apatóczky & Kempf 2017, *Acta Orientalia Hung.* 70(2): <https://real.mtak.hu/56019/1/062.2017.70.2.1.pdf>

*Prepared with AI assistance (Claude). Corrections welcome via issues.*

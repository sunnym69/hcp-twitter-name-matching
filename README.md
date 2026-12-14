# HCP Twitter/X Name Matching — Phase 1

Matches HCP names against candidate Twitter/X search results and
keeps only the candidates whose name plausibly matches, based on a
tunable fuzzy-match threshold.

## Folder structure

```
twitter_name_match/
├── config/
│   └── settings.py        # paths + NAME_MATCH_THRESHOLD (the one number to tune)
├── utils/
│   ├── name_parser.py      # (title, url) -> display_name, handle, record_type
│   └── matcher.py           # normalizes + scores two names (0-100)
├── phase1/
│   └── run_phase1.py        # entry point — run this
├── data/
│   ├── input/
│   │   └── hcp_search_results.csv   # <- put your real CSV here
│   └── output/
│       ├── phase1_matched_candidates.csv     # candidates that PASSED
│       └── phase1_all_scored_candidates.csv  # everything, pass + fail (for tuning)
└── requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
```

## Run

1. Put your real CSV at `data/input/hcp_search_results.csv`
   (or point `INPUT_CSV` in `config/settings.py` at a different file/path).
2. From the project root:
   ```bash
   python phase1/run_phase1.py
   ```
3. Check `data/output/phase1_matched_candidates.csv`.

## Tuning the threshold

Open `config/settings.py` and change `NAME_MATCH_THRESHOLD` (0-100).
Then re-run. Use `phase1_all_scored_candidates.csv` (includes
failures) to see what score borderline cases got, so you can decide
where to draw the line.

## Known limitation to be aware of (found while testing on your sample)

Token-set matching gives full credit when the SET of words overlaps,
which means two people who happen to share a surname but have a
*different* first name can still score high — e.g. in the sample
data, "Emma Walkinshaw" scored 80 against a candidate named
"James Walkinshaw" (different person, shared surname). This passed
threshold 80 with the current logic.

If you want, the next iteration can add a check that requires the
first-name tokens to also overlap (not just any token), which would
catch this specific failure mode without losing the "missing middle
name" tolerance you asked for. Flagging this now rather than baking
in a fix you didn't ask for yet — see the last message in chat.

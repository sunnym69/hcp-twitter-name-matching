"""
PURPOSE OF THIS FILE
---------------------
This is the Phase 1 entry point -- the only script you actually run.
It does the "Does URL pass the threshold?" box from your flowchart:

  1. Read your wide CSV (one HCP per row, result_1..result_10 as
     title/url pairs).
  2. For each HCP, walk through each of their up-to-10 candidate
     search results.
  3. Parse each (title, url) into a display_name + handle + record_type
     (utils/name_parser.py).
  4. Score display_name against the HCP's full_name (utils/matcher.py).
  5. Keep only candidates scoring >= NAME_MATCH_THRESHOLD.
  6. Write ALL surviving candidates (not just the best one) to a long
     -format output CSV, ranked by score within each HCP.

HOW TO RUN
-----------
1. Put your real CSV at:  data/input/hcp_search_results.csv
   (or edit INPUT_CSV in config/settings.py to point elsewhere)
2. From the project root folder, run:
       python phase1/run_phase1.py
3. Results land at: data/output/phase1_matched_candidates.csv
"""

import sys
from pathlib import Path

# Make the project root importable when this script is run directly
# (i.e. `python phase1/run_phase1.py` from anywhere).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd

from config.settings import (
    INPUT_CSV,
    OUTPUT_CSV,
    NUM_RESULT_SLOTS,
    NAME_MATCH_THRESHOLD,
)
from utils.name_parser import parse_candidate
from utils.matcher import name_match_score


def load_input(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"Couldn't find input CSV at {path}\n"
            f"Put your file there, or update INPUT_CSV in config/settings.py"
        )
    # dtype=str keeps auxo_id etc. as text so nothing gets mangled
    # (e.g. leading characters in IDs, or numbers-that-look-like-floats).
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def extract_candidates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Reshape wide (result_1..result_10) rows into one row per
    (HCP, candidate) pair, with parsing + scoring already applied.
    """
    rows = []

    for _, hcp in df.iterrows():
        full_name = hcp.get("full_name", "")

        for slot in range(1, NUM_RESULT_SLOTS + 1):
            title = hcp.get(f"result_{slot}_title", "")
            url = hcp.get(f"result_{slot}_url", "")

            if not url:
                continue  # empty slot, nothing to score

            parsed = parse_candidate(title, url)

            # If we couldn't extract a display name at all, we still
            # fall back to scoring against the handle itself -- some
            # handles are literally the person's name run together
            # (e.g. "iamjamesmclaren"), so it's worth a shot rather
            # than silently dropping the candidate.
            name_to_score = parsed.display_name or parsed.handle or ""
            score = name_match_score(full_name, name_to_score)

            rows.append(
                {
                    "auxo_id": hcp.get("auxo_id", ""),
                    "geography": hcp.get("geography", ""),
                    "full_name": full_name,
                    "specialty_group": hcp.get("specialty_group", ""),
                    "result_slot": slot,
                    "title": title,
                    "url": url,
                    "record_type": parsed.record_type,
                    "extracted_display_name": parsed.display_name or "",
                    "extracted_handle": parsed.handle or "",
                    "match_score": round(score, 1),
                }
            )

    return pd.DataFrame(rows)


def filter_and_rank(candidates: pd.DataFrame, threshold: float) -> pd.DataFrame:
    passed = candidates[candidates["match_score"] >= threshold].copy()

    # Rank candidates within each HCP by score, best first.
    passed.sort_values(
        by=["auxo_id", "match_score"], ascending=[True, False], inplace=True
    )
    passed["rank_within_hcp"] = passed.groupby("auxo_id").cumcount() + 1

    return passed


def main():
    print(f"Reading input from: {INPUT_CSV}")
    df = load_input(INPUT_CSV)
    print(f"Loaded {len(df)} HCP rows.")

    print("Extracting and scoring candidates from result_1..result_10 ...")
    candidates = extract_candidates(df)
    print(f"Found {len(candidates)} non-empty candidate results total.")

    print(f"Filtering to score >= {NAME_MATCH_THRESHOLD} ...")
    passed = filter_and_rank(candidates, NAME_MATCH_THRESHOLD)
    print(f"{len(passed)} candidates passed the threshold "
          f"across {passed['auxo_id'].nunique()} unique HCPs.")

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    passed.to_csv(OUTPUT_CSV, index=False)
    print(f"Written to: {OUTPUT_CSV}")

    # Also write out everything that was scored (pass AND fail) so you
    # can eyeball borderline cases and tune NAME_MATCH_THRESHOLD.
    debug_path = OUTPUT_CSV.parent / "phase1_all_scored_candidates.csv"
    candidates.sort_values(
        by=["auxo_id", "match_score"], ascending=[True, False]
    ).to_csv(debug_path, index=False)
    print(f"All scored candidates (incl. failed) written to: {debug_path}")


if __name__ == "__main__":
    main()

"""
All the knobs you'll want to turn live here, in one place, so you
never have to hunt through the actual logic files to change a path
or a threshold.
"""

from pathlib import Path

# ── Folder layout ─────────────────────────────────────────────────
# PROJECT_ROOT = .../twitter_name_match  (this file's grandparent folder)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
INPUT_DIR = DATA_DIR / "input"
OUTPUT_DIR = DATA_DIR / "output"

# Drop your real, full-size CSV here and update the filename below
# (or just always name your file "hcp_search_results.csv").
INPUT_CSV = INPUT_DIR / "hcp_search_results.csv"
OUTPUT_CSV = OUTPUT_DIR / "phase1_matched_candidates.csv"

# ── Matching ──────────────────────────────────────────────────────
# How many result_N columns exist in the input (result_1 .. result_10).
NUM_RESULT_SLOTS = 10

# Candidates scoring >= this on the token-set fuzzy ratio (0-100) are KEPT.
# This is the single number you'll tune after reviewing real output.
# Start high (e.g. 80) and loosen it if you're missing true matches;
# tighten it if you're seeing obviously wrong people pass through.
NAME_MATCH_THRESHOLD = 80

"""
PURPOSE OF THIS FILE
---------------------
Your search results come as raw (title, url) pairs from Google/Bing,
e.g.:
    title: "James McLaren (@iamjamesmclaren) / Posts / X - Twitter"
    url:   "https://x.com/iamjamesmclaren"

But not every result is a clean profile page. Some are individual
TWEETS, e.g.:
    title: "Zaki Hasan on Twitter: \"@tariq_raouf @chrisvognar ...\""
    url:   "https://twitter.com/zakiscorner/status/1503925706291499009"

If we naively regex the title for "(@handle)", a tweet title like
that would either match nothing, or worse, could accidentally grab
the WRONG @handle (the person being replied to, not the tweet's
author). So this file's job is:

  1. Look at the URL first to decide: is this a PROFILE page or a
     TWEET (status) page? The URL structure is more reliable than
     the title for this.
  2. Based on that, extract the display name and the real handle
     using the right pattern for that record type.
  3. Never guess -- if nothing matches cleanly, return None fields
     rather than a wrong answer. A blank is safer than a false
     positive here.
"""

import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class ParsedCandidate:
    display_name: Optional[str]   # e.g. "James McLaren"
    handle: Optional[str]         # e.g. "iamjamesmclaren" (no @)
    record_type: str              # "profile", "tweet", or "unknown"


# --- URL patterns -----------------------------------------------------
# A profile URL looks like  twitter.com/<handle>  or  x.com/<handle>
# with nothing (or only a trailing slash) after the handle.
_PROFILE_URL_RE = re.compile(
    r"^https?://(?:www\.)?(?:twitter|x)\.com/([A-Za-z0-9_]{1,15})/?$"
)

# A tweet/status URL looks like  twitter.com/<handle>/status/<id>
_STATUS_URL_RE = re.compile(
    r"^https?://(?:www\.)?(?:twitter|x)\.com/([A-Za-z0-9_]{1,15})/status/\d+"
)

# --- Title patterns -----------------------------------------------------
# Profile title, the common Google-indexed shape:
#   "Display Name (@handle) / Posts / X - Twitter"
#   "Display Name (@handle) / Twitter"
#   "Display Name (@handle) | X"
_PROFILE_TITLE_RE = re.compile(
    r"^(?P<name>.+?)\s*\(@(?P<handle>[A-Za-z0-9_]{1,15})\)"
)

# Tweet title, the common shape:
#   "Display Name on Twitter: "the tweet text...""
#   "Display Name on X: "the tweet text...""
_TWEET_TITLE_RE = re.compile(
    r"^(?P<name>.+?)\s+on\s+(?:Twitter|X)\s*:"
)


def parse_candidate(title: str, url: str) -> ParsedCandidate:
    """
    Given one (title, url) search-result pair, return the best-effort
    display_name / handle / record_type we can extract.
    """
    title = (title or "").strip()
    url = (url or "").strip()

    if not url:
        return ParsedCandidate(None, None, "unknown")

    # Step 1: classify the URL. This drives everything else.
    profile_match = _PROFILE_URL_RE.match(url)
    status_match = _STATUS_URL_RE.match(url)

    if profile_match:
        record_type = "profile"
        url_handle = profile_match.group(1)
    elif status_match:
        record_type = "tweet"
        url_handle = status_match.group(1)
    else:
        # Doesn't look like a twitter/x URL at all, or an unrecognised
        # shape (e.g. /i/web/status/..., /hashtag/..., /search?q=...).
        return ParsedCandidate(None, None, "unknown")

    # Step 2: extract the display name from the title using the
    # pattern that matches this record_type. The URL's handle is
    # always trusted over anything parsed from the title, since the
    # URL can't lie about whose profile/tweet this is.
    display_name = None

    if record_type == "profile":
        m = _PROFILE_TITLE_RE.match(title)
        if m:
            display_name = m.group("name").strip()
            # Sanity check: the handle in the title should match the
            # handle in the URL. If they disagree, trust the URL and
            # don't trust a title that looks malformed/spliced.
            if m.group("handle").lower() != url_handle.lower():
                display_name = None
    else:  # record_type == "tweet"
        m = _TWEET_TITLE_RE.match(title)
        if m:
            display_name = m.group("name").strip()
        # NOTE: we deliberately do NOT look for "(@handle)" anywhere
        # else in a tweet title -- that's how you'd accidentally pick
        # up "@tariq_raouf" (someone being replied to) instead of the
        # tweet's actual author.

    return ParsedCandidate(
        display_name=display_name,
        handle=url_handle,
        record_type=record_type,
    )

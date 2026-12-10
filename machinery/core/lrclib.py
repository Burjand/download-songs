"""
lrclib.py - talking to LRCLIB (lrclib.net), the free lyrics database.

No account and no API key. LRCLIB asks apps to identify themselves in the
User-Agent; the short pause between requests keeps the load polite.
"""

import json
import urllib.error
import urllib.parse
import urllib.request

from .. import __version__
from .progress import NO_CANCEL, CancelToken

API = "https://lrclib.net/api"
USER_AGENT = f"download-songs/{__version__} (https://github.com/Burjand/download-songs)"
API_PAUSE = 0.3  # seconds before each request

# What a network problem looks like: lyrics.py catches these and retries next run.
NETWORK_ERRORS = (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError)


def api_get(endpoint: str, cancel: CancelToken = NO_CANCEL, **params):
    """GET an LRCLIB endpoint ("get" or "search"): the parsed JSON, or None if
    LRCLIB has nothing (404). Network problems raise one of NETWORK_ERRORS."""
    url = f"{API}/{endpoint}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    cancel.sleep(API_PAUSE)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise

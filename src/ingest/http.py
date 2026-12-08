"""The one function every stats.nba.com request goes through.

fetch() applies the agreed pacing (timeout 30 s, >= 0.8 s between calls, exponential backoff, at most 5 retries),
caches every successful raw response under data/raw/<Endpoint>/<key>.json, skips cached requests, and appends
every failure to data/raw/failures.jsonl.

The cache key is the endpoint plus its sorted *nba_api Python* parameters, so the same request always maps to
the same file whatever order the arguments were given in.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable

RAW_DIR = os.environ.get("NBA_RAW_DIR", "data/raw")
TIMEOUT = 30
MIN_INTERVAL = 0.8
MAX_RETRIES = 5
BACKOFF_BASE = 2.0  # seconds; waits 2, 4, 8, 16, 32 before retries 1..5


class NonRetryableError(Exception):
    """The server answered, but the answer says the request itself is wrong (retrying won't help)."""


class RequestFailed(Exception):
    """All attempts failed. The failure is in failures.jsonl."""


@dataclass
class RawResponse:
    text: str
    status_code: int | None
    url: str | None


def nba_api_client(endpoint: str, params: dict, timeout: float) -> RawResponse:
    """Send one request with nba_api's own HTTP layer (headers, parameter names) and return the raw text."""
    from nba_api.stats import endpoints
    from nba_api.stats.library.http import NBAStatsHTTP

    ep = getattr(endpoints, endpoint)(get_request=False, timeout=timeout, **params)
    r = NBAStatsHTTP().send_api_request(endpoint=ep.endpoint, parameters=ep.parameters, timeout=timeout)
    return RawResponse(text=r.get_response(), status_code=r._status_code, url=r.get_url())


def cache_key(endpoint: str, params: dict) -> str:
    canon = json.dumps({"endpoint": endpoint, "params": dict(sorted(params.items()))}, sort_keys=True, default=str)
    return hashlib.sha1(canon.encode()).hexdigest()[:20]


def cache_path(endpoint: str, params: dict, raw_dir: str = RAW_DIR) -> str:
    return os.path.join(raw_dir, endpoint, cache_key(endpoint, params) + ".json")


def validate(text: str, status_code: int | None) -> dict:
    """Return the parsed JSON, or raise. Retryable problems raise ValueError; request errors NonRetryableError."""
    if status_code is not None and status_code in (400, 404):
        raise NonRetryableError(f"HTTP {status_code}: {text[:200]}")
    if status_code is not None and status_code >= 400:
        raise ValueError(f"HTTP {status_code}")
    if not text or not text.strip():
        raise ValueError("empty body")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"not JSON: {text[:120]!r}") from e
    if not isinstance(data, dict) or not data:
        raise ValueError(f"unexpected JSON: {text[:120]!r}")
    if "resultSets" in data or "resultSet" in data:
        return data
    if any(k.startswith("boxScore") or k == "meta" for k in data):  # V3 box scores
        return data
    # e.g. {"GROUP_ID": ["Invalid parameters"]}: the server rejected the parameters
    raise NonRetryableError(f"error object: {text[:200]}")


def empty_box_score(data: dict) -> bool:
    """A V3 box score with no players on either team: nba.com has not published it yet (2026-12-08: the tracking box
    score of a game played the night before came back empty twice). Never cached, so the next run asks again."""
    box = next((v for k, v in data.items() if k.startswith("boxScore") and isinstance(v, dict)), None)
    if box is None:
        return False
    return not any((box.get(side) or {}).get("players") for side in ("homeTeam", "awayTeam"))


class Fetcher:
    def __init__(self, client: Callable[[str, dict, float], RawResponse] = nba_api_client, raw_dir: str = RAW_DIR,
                 sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic,
                 min_interval: float = MIN_INTERVAL, max_retries: int = MAX_RETRIES,
                 backoff_base: float = BACKOFF_BASE, timeout: float = TIMEOUT):
        self.client, self.raw_dir, self.sleep, self.clock = client, raw_dir, sleep, clock
        self.min_interval, self.max_retries, self.backoff_base, self.timeout = \
            min_interval, max_retries, backoff_base, timeout
        self._last_call = None
        self.stats = {"cached": 0, "fetched": 0, "failed": 0, "retries": 0, "empty": 0}

    def _pace(self):
        if self._last_call is not None:
            wait = self.min_interval - (self.clock() - self._last_call)
            if wait > 0:
                self.sleep(wait)
        self._last_call = self.clock()

    def _log_failure(self, endpoint, params, error, attempts):
        os.makedirs(self.raw_dir, exist_ok=True)
        with open(os.path.join(self.raw_dir, "failures.jsonl"), "a") as fh:
            fh.write(json.dumps({"time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                 "endpoint": endpoint, "params": params, "error": error,
                                 "attempts": attempts}, default=str) + "\n")

    def is_cached(self, endpoint: str, params: dict) -> bool:
        return os.path.exists(cache_path(endpoint, params, self.raw_dir))

    def fetch(self, endpoint: str, params: dict) -> dict:
        """Return the raw JSON response as a dict, from cache if present."""
        path = cache_path(endpoint, params, self.raw_dir)
        if os.path.exists(path):
            self.stats["cached"] += 1
            with open(path) as fh:
                return json.load(fh)["response"]

        last_error = None
        for attempt in range(self.max_retries + 1):
            if attempt:
                self.stats["retries"] += 1
                self.sleep(self.backoff_base * 2 ** (attempt - 1))
            self._pace()
            try:
                raw = self.client(endpoint, params, self.timeout)
                data = validate(raw.text, raw.status_code)
            except NonRetryableError as e:
                last_error = f"NonRetryable: {e}"
                break
            except Exception as e:  # network errors, timeouts, throttling, bad bodies: retry
                last_error = f"{type(e).__name__}: {str(e)[:300]}"
                continue
            if empty_box_score(data):
                self.stats["empty"] += 1
                self._log_failure(endpoint, params, "empty box score (not published yet): not cached", attempt + 1)
                return data
            os.makedirs(os.path.dirname(path), exist_ok=True)
            tmp = path + ".tmp"
            with open(tmp, "w") as fh:
                json.dump({"endpoint": endpoint, "params": params, "url": raw.url,
                           "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                           "response": data}, fh)
            os.replace(tmp, path)  # atomic: an interrupted run never leaves a half-written cache file
            self.stats["fetched"] += 1
            return data

        self.stats["failed"] += 1
        self._log_failure(endpoint, params, last_error, attempt + 1)
        raise RequestFailed(f"{endpoint} {params}: {last_error}")


def result_sets(endpoint: str, response: dict) -> dict[str, dict]:
    """Data sets of a cached response as {name: {"headers": [...], "data": [[...]]}}, via nba_api's parser."""
    from nba_api.stats.library.http import NBAStatsResponse

    r = NBAStatsResponse(response=json.dumps(response), status_code=200, url=None)
    if endpoint.startswith("BoxScore") and endpoint.endswith("V3"):
        from nba_api.stats import endpoints
        return r.get_data_sets(getattr(endpoints, endpoint)(get_request=False, game_id="0").endpoint)
    return r.get_data_sets()

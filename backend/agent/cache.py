"""
Tool Result Cache — Avoids redundant DB calls within the same session.
If the agent calls db_get_project_info("VTP Bellissimo") twice,
the second call returns instantly from memory.
"""

import hashlib
import json
import time
from functools import wraps

class ToolCache:
    def __init__(self, ttl_seconds: int = 300):
        self._cache = {}
        self._ttl = ttl_seconds
        self._hits = 0
        self._misses = 0

    def _make_key(self, fn_name: str, args: dict) -> str:
        raw = f"{fn_name}:{json.dumps(args, sort_keys=True)}"
        return hashlib.md5(raw.encode()).hexdigest()

    def get(self, fn_name: str, args: dict):
        key = self._make_key(fn_name, args)
        if key in self._cache:
            entry = self._cache[key]
            if time.time() - entry['ts'] < self._ttl:
                self._hits += 1
                return entry['result']
            else:
                del self._cache[key]
        self._misses += 1
        return None

    def set(self, fn_name: str, args: dict, result):
        key = self._make_key(fn_name, args)
        self._cache[key] = {'result': result, 'ts': time.time()}

    def clear(self):
        self._cache.clear()
        self._hits = 0
        self._misses = 0

    @property
    def stats(self):
        return {
            "cache_hits": self._hits,
            "cache_misses": self._misses,
            "cached_entries": len(self._cache)
        }

# Global shared cache instance
tool_cache = ToolCache(ttl_seconds=300)

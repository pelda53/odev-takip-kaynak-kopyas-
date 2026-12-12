"""Basit giriş denemesi sınırlayıcı (kaba kuvvet saldırılarına karşı)."""
import threading
import time
from collections import defaultdict, deque


class LoginLimiter:
    def __init__(self, max_attempts, window_seconds, clock=time.monotonic):
        self.max_attempts = max_attempts
        self.window = window_seconds
        self.clock = clock
        self._hits = defaultdict(deque)
        self._lock = threading.Lock()

    def _purge(self, key):
        limit = self.clock() - self.window
        hits = self._hits[key]
        while hits and hits[0] < limit:
            hits.popleft()
        return hits

    def blocked(self, key):
        with self._lock:
            return len(self._purge(key)) >= self.max_attempts

    def fail(self, key):
        with self._lock:
            self._purge(key).append(self.clock())

    def reset(self, key):
        with self._lock:
            self._hits.pop(key, None)


SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'"
    ),
}

import time
import threading
import sqlite3
import json
import os
import math
from typing import Any, Dict, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'cache.db')


class InMemoryCache:
    def __init__(self):
        # store: key -> { value, expires_at }
        self._store: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cache (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                expires_at REAL
            )
            """
        )
        self._conn.commit()
        self._load_from_db()

    def _load_from_db(self):
        now = time.time()
        cur = self._conn.cursor()
        cur.execute("SELECT key, value, expires_at FROM cache")
        rows = cur.fetchall()
        to_delete = []
        with self._lock:
            for key, value_text, expires_at in rows:
                if expires_at is not None and now > expires_at:
                    to_delete.append((key,))
                    continue
                try:
                    value = json.loads(value_text)
                except Exception:
                    # if value can't be parsed, store raw string
                    value = value_text
                self._store[key] = {"value": value, "expires_at": expires_at}
        if to_delete:
            cur.executemany("DELETE FROM cache WHERE key = ?", to_delete)
            self._conn.commit()

    def _save_to_db(self, key: str, value: Any, expires_at: Optional[float]) -> None:
        value_text = json.dumps(value)
        cur = self._conn.cursor()
        cur.execute(
            "INSERT OR REPLACE INTO cache (key, value, expires_at) VALUES (?, ?, ?)",
            (key, value_text, expires_at),
        )
        self._conn.commit()

    def _delete_from_db(self, key: str) -> None:
        cur = self._conn.cursor()
        cur.execute("DELETE FROM cache WHERE key = ?", (key,))
        self._conn.commit()

    def _clear_db(self) -> None:
        cur = self._conn.cursor()
        cur.execute("DELETE FROM cache")
        self._conn.commit()

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        expires_at = None
        if ttl is not None:
            expires_at = time.time() + max(0, ttl)
        with self._lock:
            self._store[key] = {"value": value, "expires_at": expires_at}
            # persist
            try:
                self._save_to_db(key, value, expires_at)
            except Exception:
                # persistence should not break functionality
                pass

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            item = self._store.get(key)
            if not item:
                return None
            if item["expires_at"] is not None and time.time() > item["expires_at"]:
                # expired: remove from memory and db
                del self._store[key]
                try:
                    self._delete_from_db(key)
                except Exception:
                    pass
                return None
            return item["value"]

    def has(self, key: str) -> bool:
        with self._lock:
            item = self._store.get(key)
            if not item:
                return False
            if item["expires_at"] is not None and time.time() > item["expires_at"]:
                # expired
                del self._store[key]
                try:
                    self._delete_from_db(key)
                except Exception:
                    pass
                return False
            return True

    def delete(self, key: str) -> bool:
        with self._lock:
            existed = self._store.pop(key, None) is not None
            try:
                self._delete_from_db(key)
            except Exception:
                pass
            return existed

    def clear(self) -> None:
        with self._lock:
            self._store.clear()
            try:
                self._clear_db()
            except Exception:
                pass

    def keys(self):
        with self._lock:
            now = time.time()
            keys = []
            to_delete = []
            for k, v in list(self._store.items()):
                if v["expires_at"] is not None and now > v["expires_at"]:
                    to_delete.append(k)
                    continue
                keys.append(k)
            for k in to_delete:
                self._store.pop(k, None)
                try:
                    self._delete_from_db(k)
                except Exception:
                    pass
            return keys

    def size(self) -> int:
        # cleanup expired
        _ = self.keys()
        with self._lock:
            return len(self._store)

    def ttl(self, key: str) -> Optional[int]:
        with self._lock:
            item = self._store.get(key)
            if not item:
                return None
            if item["expires_at"] is None:
                return None
            remaining = max(0, math.ceil(item["expires_at"] - time.time()))
            if remaining == 0:
                # expired; remove
                del self._store[key]
                try:
                    self._delete_from_db(key)
                except Exception:
                    pass
                return None
            return remaining


cache = InMemoryCache()

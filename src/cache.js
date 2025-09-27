class InMemoryCache {
  constructor() {
    // store structure: { key: { value, expiresAt } }
    this.store = new Map();
  }

  set(key, value, ttlSeconds = null) {
    const now = Date.now();
    let expiresAt = null;
    if (ttlSeconds != null) {
      expiresAt = now + Math.max(0, ttlSeconds) * 1000;
    }
    this.store.set(key, { value, expiresAt });
    return true;
  }

  get(key) {
    const item = this.store.get(key);
    if (!item) return null;
    if (item.expiresAt && Date.now() > item.expiresAt) {
      this.store.delete(key);
      return null;
    }
    return item.value;
  }

  has(key) {
    const item = this.store.get(key);
    if (!item) return false;
    if (item.expiresAt && Date.now() > item.expiresAt) {
      this.store.delete(key);
      return false;
    }
    return true;
  }

  delete(key) {
    return this.store.delete(key);
  }

  clear() {
    this.store.clear();
  }

  keys() {
    const keys = [];
    const now = Date.now();
    for (const [k, v] of this.store.entries()) {
      if (v.expiresAt && now > v.expiresAt) {
        this.store.delete(k);
        continue;
      }
      keys.push(k);
    }
    return keys;
  }

  size() {
    // cleanup expired
    this.keys();
    return this.store.size;
  }

  ttl(key) {
    const item = this.store.get(key);
    if (!item) return null;
    if (!item.expiresAt) return null;
    const remaining = Math.max(0, Math.ceil((item.expiresAt - Date.now()) / 1000));
    if (remaining === 0) this.store.delete(key);
    return remaining;
  }
}

module.exports = InMemoryCache;

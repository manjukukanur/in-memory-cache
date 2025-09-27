# In-memory Cache Service (Flask + SQLite)

Lightweight in-memory key-value cache with optional TTL and SQLite persistence.

## Prerequisites
- macOS (instructions use zsh)
- Python 3.11+ (3.13 used in development; if you encounter binary build issues prefer 3.11 or 3.12)
- Git (optional)

## Setup
1. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies

```bash
pip install -r requirements.txt
```

## Running the app
Start the Flask development server (binds to 127.0.0.1:8000):

```bash
python -m app.main
```

Alternatively run with gunicorn for production-like behavior:

```bash
gunicorn 'app.main:app' --bind 127.0.0.1:8000
```

## Testing
Run the unit test suite with pytest:

```bash
pytest -q
```

## Persistence
- The service persists cache entries to a SQLite database file named `cache.db` located at the project root.
- On startup the service will load non-expired entries from the DB.
- Expired entries are removed on access/cleanup.

## API
Base URL: `http://127.0.0.1:8000`

- POST /cache/{key}
  - Body (JSON): `{ "value": <any>, "ttl": <seconds, optional> }`
  - Response: `201 Created` with `{ key, value, ttl }` on success

- GET /cache/{key}
  - Response: `200 OK` with `{ key, value, ttl }` or `404` if not found/expired

- DELETE /cache/{key}
  - Response: `204 No Content` or `404` if missing

- GET /cache
  - Response: `{ "keys": [...], "size": <n> }`

- GET /cache/entries
  - Response: `{ "entries": { "key1": { "value": ..., "ttl": ... }, ... } }`
  - Returns a mapping of non-expired keys to their values and remaining TTLs

- DELETE /cache
  - Clears cache (in-memory + DB), returns `204`

- GET /cache/{key}/ttl
  - Returns `{ key, ttl }` or `404`

- GET /health
  - Returns `{ "status": "ok" }`

## Example curl commands
Set a value:

```bash
curl -i -X POST http://127.0.0.1:8000/cache/myKey \
  -H "Content-Type: application/json" \
  -d '{"value":"hello","ttl":60}'
```

Get a value:

```bash
curl -i http://127.0.0.1:8000/cache/myKey
```

List entries (key->value map):

```bash
curl -i http://127.0.0.1:8000/cache/entries
```

Delete a key:

```bash
curl -i -X DELETE http://127.0.0.1:8000/cache/myKey
```

Inspect persisted DB (SQLite):

```bash
sqlite3 cache.db "SELECT key, value, expires_at FROM cache;"
```

## Troubleshooting
- If `pip install -r requirements.txt` fails due to binary wheel build errors (rare with this Flask-based setup), prefer using Python 3.11/3.12 or install required build toolchains.
- If endpoints return `404` for a key, ensure you created the key with POST and the TTL (if set) hasn't expired.

## Security & Scanning
- To scan dependencies with Snyk you must authenticate (`snyk auth`). You can run `npx snyk test --all-projects` after authentication.
- Quick local audit (no auth):
  - Install pip-audit: `python -m pip install pip-audit`
  - Run: `python -m pip_audit -r requirements.txt`

## Extending
- You can switch to FastAPI (previous prototype) if you need automatic request validation and OpenAPI generation; note that Pydantic/pydantic-core may require building native wheels on some Python versions.
- Add authentication, metrics, or background TTL eviction as needed.

## License
MIT

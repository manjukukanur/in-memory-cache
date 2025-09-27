from flask import Flask, request, jsonify, abort
from typing import Any, Optional
from .cache import cache

app = Flask(__name__)


@app.route('/cache/<key>', methods=['POST'])
def set_value(key):
    body = request.get_json(silent=True)
    if not body or 'value' not in body:
        return jsonify({'detail': 'value is required'}), 400
    value = body.get('value')
    ttl = body.get('ttl')
    try:
        if ttl is not None:
            ttl = int(ttl)
    except Exception:
        return jsonify({'detail': 'ttl must be integer seconds'}), 400
    cache.set(key, value, ttl)
    return jsonify({'key': key, 'value': value, 'ttl': ttl}), 201


@app.route('/cache/<key>', methods=['GET'])
def get_value(key):
    if not cache.has(key):
        return jsonify({'detail': 'not found'}), 404
    return jsonify({'key': key, 'value': cache.get(key), 'ttl': cache.ttl(key)})


@app.route('/cache/<key>', methods=['DELETE'])
def delete_key(key):
    ok = cache.delete(key)
    if not ok:
        return jsonify({'detail': 'not found'}), 404
    return ('', 204)


@app.route('/cache', methods=['GET'])
def list_keys():
    return jsonify({'keys': cache.keys(), 'size': cache.size()})


@app.route('/cache/entries', methods=['GET'])
def list_entries():
    # Return dict of key -> { value, ttl } for all non-expired entries
    entries = {}
    for k in cache.keys():
        # fetch value and ttl; cache.get may return None if expired between keys() and get()
        v = cache.get(k)
        if v is None and not cache.has(k):
            continue
        entries[k] = {"value": v, "ttl": cache.ttl(k)}
    return jsonify({"entries": entries})


@app.route('/cache', methods=['DELETE'])
def clear_cache():
    cache.clear()
    return ('', 204)


@app.route('/cache/<key>/ttl', methods=['GET'])
def get_ttl(key):
    if not cache.has(key):
        return jsonify({'detail': 'not found'}), 404
    return jsonify({'key': key, 'ttl': cache.ttl(key)})


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8000, debug=True)

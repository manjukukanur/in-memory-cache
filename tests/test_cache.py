import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import time
from app.main import app

client = app.test_client()


def setup_function():
    client.delete('/cache')


def test_set_get():
    r = client.post('/cache/foo', json={'value': 'bar'})
    assert r.status_code == 201
    r = client.get('/cache/foo')
    assert r.status_code == 200
    assert r.get_json() == {'key': 'foo', 'value': 'bar', 'ttl': None}


def test_missing_value():
    r = client.post('/cache/bad', json={})
    assert r.status_code == 422 or r.status_code == 400


def test_delete():
    client.post('/cache/x', json={'value': 1})
    r = client.delete('/cache/x')
    assert r.status_code == 204
    r = client.get('/cache/x')
    assert r.status_code == 404


def test_ttl_expires():
    client.post('/cache/t1', json={'value': 'v', 'ttl': 1})
    r = client.get('/cache/t1')
    assert r.status_code == 200
    assert r.get_json()['ttl'] >= 0
    time.sleep(1.5)
    r = client.get('/cache/t1')
    assert r.status_code == 404


def test_list_and_size():
    client.post('/cache/a', json={'value': '1'})
    client.post('/cache/b', json={'value': '2'})
    r = client.get('/cache')
    assert r.status_code == 200
    assert r.get_json()['size'] == 2
    assert sorted(r.get_json()['keys']) == ['a', 'b']


def test_ttl_endpoint():
    client.post('/cache/z', json={'value': 'v', 'ttl': 2})
    r = client.get('/cache/z/ttl')
    assert r.status_code == 200
    assert r.get_json()['ttl'] >= 0


def test_list_entries():
    client.post('/cache/e1', json={'value': 'v1'})
    client.post('/cache/e2', json={'value': 'v2', 'ttl': 5})
    r = client.get('/cache/entries')
    assert r.status_code == 200
    body = r.get_json()
    assert 'entries' in body
    assert 'e1' in body['entries'] and 'e2' in body['entries']
    assert body['entries']['e1']['value'] == 'v1'
    assert body['entries']['e2']['value'] == 'v2'

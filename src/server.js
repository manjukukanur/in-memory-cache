const express = require('express');
const InMemoryCache = require('./cache');

const app = express();
app.use(express.json());

const cache = new InMemoryCache();

// Set a value: POST /cache/:key  body: { value, ttl }
app.post('/cache/:key', (req, res) => {
  const key = req.params.key;
  const { value, ttl } = req.body;
  if (value === undefined) {
    return res.status(400).json({ error: 'value is required' });
  }
  cache.set(key, value, ttl);
  res.status(201).json({ key, value, ttl: ttl || null });
});

// Get a value: GET /cache/:key
app.get('/cache/:key', (req, res) => {
  const key = req.params.key;
  if (!cache.has(key)) return res.status(404).json({ error: 'not found' });
  const value = cache.get(key);
  res.json({ key, value, ttl: cache.ttl(key) });
});

// Delete a key: DELETE /cache/:key
app.delete('/cache/:key', (req, res) => {
  const key = req.params.key;
  const ok = cache.delete(key);
  if (!ok) return res.status(404).json({ error: 'not found' });
  res.status(204).end();
});

// List keys: GET /cache
app.get('/cache', (req, res) => {
  res.json({ keys: cache.keys(), size: cache.size() });
});

// Clear cache: DELETE /cache
app.delete('/cache', (req, res) => {
  cache.clear();
  res.status(204).end();
});

// TTL: GET /cache/:key/ttl
app.get('/cache/:key/ttl', (req, res) => {
  const key = req.params.key;
  if (!cache.has(key)) return res.status(404).json({ error: 'not found' });
  res.json({ key, ttl: cache.ttl(key) });
});

// Health
app.get('/health', (req, res) => res.json({ status: 'ok' }));

if (require.main === module) {
  const port = process.env.PORT || 3000;
  app.listen(port, () => console.log(`Cache service running on port ${port}`));
}

module.exports = app;

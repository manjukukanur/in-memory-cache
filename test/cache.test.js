const request = require('supertest');
const app = require('../src/server');

describe('Cache API', () => {
  beforeEach(async () => {
    await request(app).delete('/cache');
  });

  test('set and get value', async () => {
    await request(app).post('/cache/foo').send({ value: 'bar' }).expect(201);
    const res = await request(app).get('/cache/foo').expect(200);
    expect(res.body).toEqual({ key: 'foo', value: 'bar', ttl: null });
  });

  test('missing value on set returns 400', async () => {
    await request(app).post('/cache/bad').send({}).expect(400);
  });

  test('delete key', async () => {
    await request(app).post('/cache/x').send({ value: 1 }).expect(201);
    await request(app).delete('/cache/x').expect(204);
    await request(app).get('/cache/x').expect(404);
  });

  test('ttl works and expires', async () => {
    await request(app).post('/cache/t1').send({ value: 'v', ttl: 1 }).expect(201);
    const res1 = await request(app).get('/cache/t1').expect(200);
    expect(res1.body.ttl).toBeGreaterThanOrEqual(0);
    // wait 1.5s
    await new Promise((r) => setTimeout(r, 1500));
    await request(app).get('/cache/t1').expect(404);
  }, 10000);

  test('list keys and size', async () => {
    await request(app).post('/cache/a').send({ value: '1' }).expect(201);
    await request(app).post('/cache/b').send({ value: '2' }).expect(201);
    const res = await request(app).get('/cache').expect(200);
    expect(res.body.size).toBe(2);
    expect(res.body.keys.sort()).toEqual(['a', 'b']);
  });

  test('ttl endpoint', async () => {
    await request(app).post('/cache/z').send({ value: 'v', ttl: 2 }).expect(201);
    const res = await request(app).get('/cache/z/ttl').expect(200);
    expect(res.body.ttl).toBeGreaterThanOrEqual(0);
  });
});

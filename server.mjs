import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { parseInstruction } from './parser.mjs';

const host = process.env.HOST || '127.0.0.1';
const port = Number(process.env.PORT || 3002);
const maxBodyBytes = 32 * 1024;

function send(res, status, payload) {
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff'
  });
  res.end(JSON.stringify(payload));
}

async function sendDemoPage(res) {
  try {
    const html = await readFile(new URL('./index.html', import.meta.url), 'utf8');
    res.writeHead(200, {
      'Content-Type': 'text/html; charset=utf-8',
      'Cache-Control': 'no-store',
      'X-Content-Type-Options': 'nosniff'
    });
    res.end(html);
  } catch {
    send(res, 500, { error: 'Could not load the demo page.' });
  }
}

async function readJson(req) {
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > maxBodyBytes) throw new Error('Request body is too large.');
    chunks.push(chunk);
  }
  try {
    return JSON.parse(Buffer.concat(chunks).toString('utf8'));
  } catch {
    throw new Error('Request body must be valid JSON.');
  }
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url || '/', `http://${req.headers.host || 'localhost'}`);
  if (req.method === 'GET' && url.pathname === '/') {
    return sendDemoPage(res);
  }
  if (req.method === 'GET' && url.pathname === '/health') {
    return send(res, 200, { status: 'ok', parser: 'rule-based-pilot' });
  }
  if (req.method === 'POST' && url.pathname === '/parse') {
    let body;
    try {
      body = await readJson(req);
      if (typeof body.instruction !== 'string' || !body.instruction.trim()) {
        return send(res, 400, { error: 'Provide a non-empty instruction string.' });
      }
      if (body.instruction.length > 5000) {
        return send(res, 413, { error: 'Instruction must be 5000 characters or fewer.' });
      }
      return send(res, 200, parseInstruction(body.instruction));
    } catch (error) {
      return send(res, 400, { error: error.message || 'Could not parse request.' });
    }
  }
  return send(res, 404, { error: 'Route not found.' });
});

server.listen(port, host, () => {
  console.log(`Recipe instruction API listening at http://${host}:${port}`);
});

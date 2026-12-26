// Zero-dependency Node.js 18+ client for API Canvas (https://apihuabu.cc/?lang=en)
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

export const DEFAULT_BASE_URL = (process.env.API_CANVAS_BASE_URL || 'https://api.apihuabu.cc').replace(/\/$/, '');
const TERMINAL = new Set(['completed', 'failed', 'interrupted', 'review']);

export function loadDotEnv(filePath = '.env') {
  if (!fs.existsSync(filePath)) return;
  for (const rawLine of fs.readFileSync(filePath, 'utf8').split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line || line.startsWith('#') || !line.includes('=')) continue;
    const idx = line.indexOf('=');
    const k = line.slice(0, idx).trim();
    const v = line.slice(idx + 1).trim().replace(/^["']|["']$/g, '');
    if (!process.env[k]) process.env[k] = v;
  }
}

export class ApiCanvasNodeClient {
  constructor(apiKey = process.env.API_CANVAS_KEY, baseUrl = DEFAULT_BASE_URL) {
    loadDotEnv();
    const key = String(apiKey || process.env.API_CANVAS_KEY || '').trim();
    if (!key) {
      throw new Error('Missing API_CANVAS_KEY. Set it in .env or env vars (https://apihuabu.cc/?lang=en).');
    }
    this.apiKey = key;
    this.baseUrl = String(baseUrl || DEFAULT_BASE_URL).replace(/\/$/, '');
  }

  async request(method, reqPath, body) {
    const headers = { Authorization: `Bearer ${this.apiKey}` };
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    const res = await fetch(`${this.baseUrl}${reqPath}`, {
      method,
      headers,
      ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `HTTP ${res.status} on ${method} ${reqPath}`);
    return data;
  }

  async pickGreenModel(kind = 'video', keyword = '') {
    const res = await this.request('GET', `/v1/models?kind=${encodeURIComponent(kind)}&status=green`);
    const list = res.data || [];
    if (!list.length) throw new Error(`No green models found for kind=${kind}`);
    const kw = keyword.trim().toLowerCase();
    if (kw) {
      const hit = list.find((m) => `${m.id} ${m.name} ${m.groupKey || ''}`.toLowerCase().includes(kw));
      if (hit) return hit;
    }
    return list[0];
  }

  async quote(payload) {
    return this.request('POST', '/v1/quote', payload);
  }

  async submit(endpoint, payload) {
    const body = { ...payload };
    if (!body.requestKey) body.requestKey = `node-${crypto.randomBytes(8).toString('hex')}`;
    return this.request('POST', endpoint, body);
  }

  async waitBatch(taskIds, intervalMs = 4000) {
    const pending = [...new Set(taskIds)];
    const results = new Map();
    while (pending.length) {
      const batch = pending.slice(0, 100);
      const res = await fetch(`${this.baseUrl}/v1/tasks/query`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${this.apiKey}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ taskIds: batch }),
      });
      if (res.status === 429) {
        const waitSec = Number(res.headers.get('Retry-After') || 4);
        await new Promise((r) => setTimeout(r, waitSec * 1000));
        continue;
      }
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || `HTTP ${res.status} querying tasks`);
      for (const item of data.items || []) {
        if (TERMINAL.has(item.status)) {
          results.set(item.id, item);
          const idx = pending.indexOf(item.id);
          if (idx >= 0) pending.splice(idx, 1);
        }
      }
      if (pending.length) await new Promise((r) => setTimeout(r, intervalMs));
    }
    return results;
  }

  async downloadOutputs(task, outDir = 'outputs', prefix = '') {
    fs.mkdirSync(outDir, { recursive: true });
    const saved = [];
    for (let i = 0; i < (task.outputs || []).length; i++) {
      const out = task.outputs[i];
      const dl = await this.request('POST', `/v1/assets/${out.assetId}/download`, {});
      // IMPORTANT: Do NOT pass Authorization header to signed download URL
      const fileRes = await fetch(dl.url);
      if (!fileRes.ok) throw new Error(`Download failed: HTTP ${fileRes.status}`);
      const buf = Buffer.from(await fileRes.arrayBuffer());
      const ext = out.kind === 'video' ? 'mp4' : out.kind === 'audio' ? 'm4a' : 'png';
      const target = path.join(outDir, `${prefix}${task.id}_${i}.${ext}`);
      fs.writeFileSync(target, buf);
      saved.push(target);
    }
    return saved;
  }
}

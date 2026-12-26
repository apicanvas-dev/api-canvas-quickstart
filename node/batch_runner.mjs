import fs from 'node:fs';
import { ApiCanvasNodeClient } from './apicanvas.mjs';

const inputPath = process.argv[2] || 'python/sample_shots.json';
const outDir = process.argv[3] || 'outputs';
const shots = JSON.parse(fs.readFileSync(inputPath, 'utf8'));

const client = new ApiCanvasNodeClient();
const defaultModels = {};
const submitted = [];

for (const shot of shots) {
  const kind = shot.kind || 'video';
  let modelId = shot.modelId;
  if (!modelId) {
    if (!defaultModels[kind]) {
      const kw = kind === 'video' ? 'seedance' : kind === 'audio' ? 'suno' : 'seedream';
      defaultModels[kind] = (await client.pickGreenModel(kind, kw)).id;
    }
    modelId = defaultModels[kind];
  }
  const endpoint =
    kind === 'video' ? '/v1/videos/generations' :
    kind === 'image' ? '/v1/images/generations' :
    kind === 'audio' ? '/v1/audio/generations' : '/v1/generations';

  const { shotId, kind: _kind, ...rest } = shot;
  const task = await client.submit(endpoint, {
    ...rest,
    modelId,
    requestKey: rest.requestKey || `node-batch-${shotId}`,
  });
  console.log(`[${shotId}] queued -> ${task.id}`);
  submitted.push({ shotId, taskId: task.id });
}

const results = await client.waitBatch(submitted.map((s) => s.taskId));
for (const { shotId, taskId } of submitted) {
  const res = results.get(taskId);
  if (res?.status === 'completed') {
    const saved = await client.downloadOutputs(res, outDir, `${shotId}_`);
    console.log(`[${shotId}] DONE ->`, saved);
  } else {
    console.log(`[${shotId}] FAILED (auto-refunded):`, res?.status, res?.error);
  }
}

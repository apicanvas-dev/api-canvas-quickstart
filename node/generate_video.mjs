import { ApiCanvasNodeClient } from './apicanvas.mjs';

const prompt = process.argv[2] || 'Slow cinematic dolly-in on a neon rain-soaked street, natural reflections';
const client = new ApiCanvasNodeClient();

const model = await client.pickGreenModel('video', 'seedance');
const payload = {
  modelId: model.id,
  prompt,
  ratio: '16:9',
  size: '720P',
  duration: 5,
};

const q = await client.quote(payload);
console.log(`Model: ${model.id} (${model.name}) | Estimated cost: CNY ${q.amountYuan} (${q.coins} credits)`);

const task = await client.submit('/v1/videos/generations', payload);
console.log(`Submitted task ${task.id}, polling...`);

const map = await client.waitBatch([task.id]);
const done = map.get(task.id);
if (done.status !== 'completed') {
  throw new Error(`Task failed (auto-refunded): ${done.status} ${done.error || ''}`);
}

const files = await client.downloadOutputs(done, 'outputs');
console.log('Saved:', files);

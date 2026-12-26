# API Canvas Quickstart (Python & Node.js)

[中文说明](./README_CN.md) | **English**

Production-ready **Python** and **Node.js 18+** starter templates for **[API Canvas](https://apihuabu.cc/?lang=en)** — unified REST API for **text-to-video & image-to-video**, **2K/4K video upscaling**, **commercial & stylized image generation**, and **AI music & SFX** across **500+ multimodal generation endpoints**.

## Highlights
- **Instant 0-Second Auto-Refund** on failed or rejected jobs
- **Pre-Flight Quote (`POST /v1/quote`)** so you know exact cost before queuing
- **Dynamic Green Model Discovery (`GET /v1/models?status=green`)** — zero hardcoded dead routes
- **Idempotent `requestKey`** & **Batch Task Polling (`POST /v1/tasks/query`)** for high-concurrency pipelines
- **Zero Heavy Dependencies**: Python uses `requests` only; Node.js 18+ uses built-in `fetch` with **zero npm dependencies**!

## 1. Setup

1. Create an account & copy your API key (`sk-hb-...`) at **[https://apihuabu.cc/?lang=en](https://apihuabu.cc/?lang=en)**.
2. Copy `.env.example` to `.env` and fill in `API_CANVAS_KEY`:
   ```bash
   cp .env.example .env
   ```

## 2. Run with Python

```bash
pip install -r python/requirements.txt

# Generate a single text-to-video & image-to-video clip (auto-picks a healthy green endpoint)
python python/generate_video.py --prompt "Slow cinematic dolly-in on a neon rain-soaked street" --duration 5 --size 720P

# Generate commercial & stylized images
python python/generate_image.py --prompt "Editorial studio portrait, soft volumetric rim light" --ratio 16:9

# Generate AI music & SFX / BGM
python python/generate_music.py --prompt "Warm acoustic guitar and piano soundtrack" --instrumental

# Run a batch storyboard JSON with concurrent submission + batch polling (POST /v1/tasks/query)
python python/batch_storyboard.py --input python/sample_shots.json --out outputs/
```

## 3. Run with Node.js (18+, Zero Dependencies)

```bash
# Single video generation
node node/generate_video.mjs "Slow cinematic dolly-in on a neon rain-soaked street"

# Batch runner using POST /v1/tasks/query
node node/batch_runner.mjs python/sample_shots.json outputs/
```

## License
MIT

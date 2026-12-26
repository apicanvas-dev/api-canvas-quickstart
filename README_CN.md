# API画布（API Canvas）Python & Node.js 极速接入与批量生产脚手架

**中文说明** | [English](./README.md)

开箱即用的 **Python** 与 **Node.js 18+**（零第三方依赖）生产级调用模板，直接对接 **[API画布（apihuabu.cc）](https://apihuabu.cc/)** 500+ 图像、视频与音频模型线路（Seedance 2.6/2.5、Kling 4.5、Wan 3.0、Midjourney v8.2、Seedream 5.5、Suno V6.1），支持 **失败 0 秒自动退币**、提交前精准报价、幂等重试与 100 并发批量轮询。

## 快速开始

1. 访问 **[https://apihuabu.cc/](https://apihuabu.cc/)** 邮箱注册并生成 `sk-hb-...` API Key。
2. 配置环境变量 `API_CANVAS_KEY`（参考 `.env.example`）。

### Python 示例
```bash
pip install -r python/requirements.txt
python python/generate_video.py --prompt "镜头缓缓推进，雨夜霓虹街头，电影级光影" --duration 5 --size 720P
python python/batch_storyboard.py --input python/sample_shots.json --out outputs/
```

### Node.js 18+ 示例（零依赖）
```bash
node node/generate_video.mjs "镜头缓缓推进，雨夜霓虹街头，电影级光影"
node node/batch_runner.mjs python/sample_shots.json outputs/
```

> 个人桌面创作者（Windows）可直接访问 **[https://aigchb.com/](https://aigchb.com/)** 使用 H 画布桌面工作台。

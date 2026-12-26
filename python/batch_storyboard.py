"""Batch storyboard runner using idempotent requestKeys & POST /v1/tasks/query."""

import argparse
import json
from apicanvas_client import ApiCanvas


def main() -> None:
    p = argparse.ArgumentParser(description="Run batch storyboard JSON via API Canvas")
    p.add_argument("--input", default="python/sample_shots.json")
    p.add_argument("--out", default="outputs")
    args = p.parse_args()

    with open(args.input, "r", encoding="utf-8") as fp:
        shots = json.load(fp)

    client = ApiCanvas()
    default_models = {}
    submitted = []

    for shot in shots:
        kind = shot.get("kind", "video")
        model_id = shot.get("modelId")
        if not model_id:
            if kind not in default_models:
                kw = "seedance" if kind == "video" else ("suno" if kind == "audio" else "seedream")
                default_models[kind] = client.pick_green_model(kind, kw)["id"]
            model_id = default_models[kind]

        endpoint = {
            "video": "/v1/videos/generations",
            "image": "/v1/images/generations",
            "audio": "/v1/audio/generations",
        }.get(kind, "/v1/generations")

        payload = {k: v for k, v in shot.items() if k not in ("shotId", "kind")}
        payload["modelId"] = model_id
        payload.setdefault("requestKey", f"batch-{shot['shotId']}")
        task = client.submit(endpoint, payload)
        print(f"[{shot['shotId']}] queued -> {task['id']} (CNY {task.get('amountYuan')})")
        submitted.append((shot["shotId"], task["id"]))

    results = client.wait_batch([tid for _, tid in submitted])
    for shot_id, tid in submitted:
        res = results[tid]
        if res["status"] == "completed":
            saved = client.download_outputs(res, args.out, prefix=f"{shot_id}_")
            print(f"[{shot_id}] DONE -> {saved}")
        else:
            print(f"[{shot_id}] FAILED (auto-refunded): {res['status']} {res.get('error')}")


if __name__ == "__main__":
    main()

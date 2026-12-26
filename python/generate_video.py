"""Generate a video via API Canvas (auto-selects a healthy green video endpoint)."""

import argparse
from apicanvas_client import ApiCanvas


def main() -> None:
    p = argparse.ArgumentParser(description="Generate AI video via API Canvas")
    p.add_argument("--prompt", required=True)
    p.add_argument("--model-id", default="", help="Optional exact modelId; auto-picks green model if omitted")
    p.add_argument("--keyword", default="", help="Optional keyword filter when auto-picking model")
    p.add_argument("--ratio", default="16:9")
    p.add_argument("--size", default="720P")
    p.add_argument("--duration", type=int, default=5)
    p.add_argument("--image-url", action="append", default=[], help="Optional HTTPS reference image URL(s)")
    p.add_argument("--out", default="outputs")
    args = p.parse_args()

    client = ApiCanvas()
    model_id = args.model_id.strip() or client.pick_green_model("video", args.keyword)["id"]
    payload = {
        "modelId": model_id,
        "prompt": args.prompt,
        "ratio": args.ratio,
        "size": args.size,
        "duration": args.duration,
    }
    if args.image_url:
        payload["image_urls"] = args.image_url

    q = client.quote(payload)
    print(f"Model: {model_id} | Estimated cost: CNY {q.get('amountYuan')} ({q.get('coins')} credits)")

    task = client.submit("/v1/videos/generations", payload)
    print(f"Submitted task: {task['id']} — polling...")
    done = client.wait_single(task["id"])
    if done["status"] != "completed":
        raise SystemExit(f"Failed (auto-refunded): {done['status']} {done.get('error')}")

    files = client.download_outputs(done, args.out)
    print("Saved:", files)


if __name__ == "__main__":
    main()

"""Generate images via API Canvas (auto-selects a healthy green image endpoint)."""

import argparse
from apicanvas_client import ApiCanvas


def main() -> None:
    p = argparse.ArgumentParser(description="Generate AI image via API Canvas")
    p.add_argument("--prompt", required=True)
    p.add_argument("--model-id", default="")
    p.add_argument("--keyword", default="", help="Optional keyword filter when auto-picking model")
    p.add_argument("--ratio", default="16:9")
    p.add_argument("--size", default="2K")
    p.add_argument("--out", default="outputs")
    args = p.parse_args()

    client = ApiCanvas()
    model_id = args.model_id.strip() or client.pick_green_model("image", args.keyword)["id"]
    payload = {
        "modelId": model_id,
        "prompt": args.prompt,
        "ratio": args.ratio,
        "size": args.size,
    }
    q = client.quote(payload)
    print(f"Model: {model_id} | Estimated cost: CNY {q.get('amountYuan')} ({q.get('coins')} credits)")

    task = client.submit("/v1/images/generations", payload)
    done = client.wait_single(task["id"], interval=3.0)
    if done["status"] != "completed":
        raise SystemExit(f"Failed (auto-refunded): {done['status']} {done.get('error')}")

    files = client.download_outputs(done, args.out)
    print("Saved:", files)


if __name__ == "__main__":
    main()

"""Generate music or SFX via API Canvas (auto-selects a healthy green audio endpoint)."""

import argparse
from apicanvas_client import ApiCanvas


def main() -> None:
    p = argparse.ArgumentParser(description="Generate AI music/audio via API Canvas")
    p.add_argument("--prompt", required=True)
    p.add_argument("--model-id", default="")
    p.add_argument("--mode", choices=["inspiration", "custom", "sound"], default="inspiration")
    p.add_argument("--instrumental", action="store_true")
    p.add_argument("--tags", default="cinematic, orchestral")
    p.add_argument("--out", default="outputs")
    args = p.parse_args()

    client = ApiCanvas()
    model_id = args.model_id.strip() or client.pick_green_model("audio", "")["id"]
    payload = {
        "modelId": model_id,
        "audioMode": args.mode,
        "make_instrumental": args.instrumental,
        "tags": args.tags,
    }
    if args.mode == "inspiration":
        payload["gpt_description_prompt"] = args.prompt
    else:
        payload["prompt"] = args.prompt

    task = client.submit("/v1/audio/generations", payload)
    done = client.wait_single(task["id"], interval=4.0)
    if done["status"] != "completed":
        raise SystemExit(f"Failed (auto-refunded): {done['status']} {done.get('error')}")

    files = client.download_outputs(done, args.out)
    print("Saved:", files)


if __name__ == "__main__":
    main()

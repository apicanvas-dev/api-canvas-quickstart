"""Shared Python client for API Canvas (https://apihuabu.cc/?lang=en)."""

from __future__ import annotations

import os
import time
import uuid
from typing import Any, Dict, List, Optional

import requests

BASE_URL = os.getenv("API_CANVAS_BASE_URL", "https://api.apihuabu.cc").rstrip("/")
TERMINAL = {"completed", "failed", "interrupted", "review"}


def load_dotenv(path: str = ".env") -> None:
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as fp:
        for line in fp:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


class ApiCanvas:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None) -> None:
        load_dotenv()
        self.api_key = (api_key or os.getenv("API_CANVAS_KEY", "")).strip()
        if not self.api_key:
            raise RuntimeError("Set API_CANVAS_KEY in .env or environment (get one at https://apihuabu.cc/?lang=en).")
        self.base_url = (base_url or os.getenv("API_CANVAS_BASE_URL", BASE_URL)).rstrip("/")
        self.headers = {"Authorization": f"Bearer {self.api_key}"}

    def pick_green_model(self, kind: str, keyword: str = "") -> Dict[str, Any]:
        resp = requests.get(
            f"{self.base_url}/v1/models",
            params={"kind": kind, "status": "green"},
            headers=self.headers,
            timeout=20,
        )
        resp.raise_for_status()
        models: List[Dict[str, Any]] = resp.json().get("data") or []
        if not models:
            raise RuntimeError(f"No healthy green models available for kind={kind}")
        kw = keyword.strip().lower()
        if kw:
            matched = [m for m in models if kw in f"{m.get('id','')} {m.get('name','')} {m.get('groupKey','')}".lower()]
            if matched:
                return matched[0]
        return models[0]

    def quote(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        resp = requests.post(f"{self.base_url}/v1/quote", headers=self.headers, json=payload, timeout=20)
        resp.raise_for_status()
        return resp.json()

    def submit(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        body = dict(payload)
        body.setdefault("requestKey", f"qs-{uuid.uuid4().hex[:16]}")
        resp = requests.post(f"{self.base_url}{endpoint}", headers=self.headers, json=body, timeout=30)
        resp.raise_for_status()
        return resp.json()

    def wait_single(self, task_id: str, interval: float = 4.0) -> Dict[str, Any]:
        while True:
            resp = requests.get(f"{self.base_url}/v1/tasks/{task_id}", headers=self.headers, timeout=20)
            if resp.status_code == 429:
                time.sleep(int(resp.headers.get("Retry-After", "4")))
                continue
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") in TERMINAL:
                return data
            time.sleep(interval)

    def wait_batch(self, task_ids: List[str], interval: float = 4.0) -> Dict[str, Dict[str, Any]]:
        """Efficient batch polling via POST /v1/tasks/query (up to 100 IDs per call)."""
        pending = list(dict.fromkeys(task_ids))
        results: Dict[str, Dict[str, Any]] = {}
        while pending:
            chunk = pending[:100]
            resp = requests.post(
                f"{self.base_url}/v1/tasks/query",
                headers=self.headers,
                json={"taskIds": chunk},
                timeout=25,
            )
            if resp.status_code == 429:
                time.sleep(int(resp.headers.get("Retry-After", "4")))
                continue
            resp.raise_for_status()
            for item in resp.json().get("items") or []:
                tid = item["id"]
                if item.get("status") in TERMINAL:
                    results[tid] = item
                    if tid in pending:
                        pending.remove(tid)
            if pending:
                time.sleep(interval)
        return results

    def download_outputs(self, task: Dict[str, Any], out_dir: str, prefix: str = "") -> List[str]:
        os.makedirs(out_dir, exist_ok=True)
        saved: List[str] = []
        for idx, out in enumerate(task.get("outputs") or []):
            dl = requests.post(
                f"{self.base_url}/v1/assets/{out['assetId']}/download",
                headers=self.headers,
                json={},
                timeout=20,
            )
            dl.raise_for_status()
            signed_url = dl.json()["url"]
            ext = "mp4" if out.get("kind") == "video" else ("m4a" if out.get("kind") == "audio" else "png")
            out_path = os.path.join(out_dir, f"{prefix}{task['id']}_{idx}.{ext}")
            # IMPORTANT: Never send Authorization header to signed storage URL
            with requests.get(signed_url, stream=True, timeout=180) as stream:
                stream.raise_for_status()
                with open(out_path, "wb") as fp:
                    for block in stream.iter_content(chunk_size=65536):
                        if block:
                            fp.write(block)
            saved.append(out_path)
        return saved

import os
import sys
import time
import json
import base64
import requests
from pathlib import Path
from PIL import Image
from io import BytesIO
from dotenv import load_dotenv
from tencentcloud.common import credential
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.common.abstract_client import AbstractClient

load_dotenv(".env.local")

SECRET_ID = os.environ["TENCENT_SECRET_ID"]
SECRET_KEY = os.environ["TENCENT_SECRET_KEY"]

CRED = credential.Credential(SECRET_ID, SECRET_KEY)
HTTP_PROFILE = HttpProfile(endpoint="hunyuan.intl.tencentcloudapi.com", reqTimeout=120)
CLIENT_PROFILE = ClientProfile(httpProfile=HTTP_PROFILE)
CLIENT = AbstractClient(CRED, "ap-singapore", CLIENT_PROFILE)
CLIENT._apiVersion = "2023-09-01"
CLIENT._endpoint = "hunyuan.intl.tencentcloudapi.com"
CLIENT._service = "hunyuan"

OUT_DIR = Path("public/models/v2")
OUT_DIR.mkdir(parents=True, exist_ok=True)
MANIFEST_PATH = OUT_DIR / "hunyuan3d_manifest.json"


def load_manifest():
    if MANIFEST_PATH.exists():
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    return {}


def save_manifest(data):
    MANIFEST_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def prepare_clean_image_b64(src_path: str, target_size: int = 1024) -> str:
    """Ensure pure #FFFFFF background, RGB mode, clean centered padding, and optimal resolution."""
    im = Image.open(src_path)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im).convert("RGB")
    else:
        im = im.convert("RGB")

    # Upscale cleanly with Lanczos if smaller than 768px so Hunyuan3D gets crisp edges
    if max(im.size) < target_size:
        im = im.resize((target_size, target_size), Image.Resampling.LANCZOS)
    elif max(im.size) > 2048:
        im.thumbnail((2048, 2048), Image.Resampling.LANCZOS)

    buf = BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def run_batch(jobs):
    """
    jobs: list of dicts with keys:
      - slug: filename stem (e.g. 'mascot-cat-y2k')
      - image_path: path to clean white-bg studio image
      - mode: 'pro' or 'rapid'
    """
    manifest = load_manifest()
    pending = []

    for job in jobs:
        slug = job["slug"]
        out_glb = OUT_DIR / f"{slug}.glb"
        if out_glb.exists() and out_glb.stat().st_size > 10_000:
            print(f"[CACHED] {out_glb} ({out_glb.stat().st_size // 1024} KB) — skipping API call to save credits!")
            continue

        b64 = prepare_clean_image_b64(job["image_path"])
        mode = job.get("mode", "pro")
        if mode == "pro":
            submit_act = "SubmitHunyuanTo3DProJob"
            query_act = "QueryHunyuanTo3DProJob"
            params = {
                "ImageBase64": b64,
                "EnablePBR": True,
            }
        else:
            submit_act = "SubmitHunyuanTo3DRapidJob"
            query_act = "QueryHunyuanTo3DRapidJob"
            params = {
                "ImageBase64": b64,
                "EnablePBR": True,
                "ResultFormat": "GLB",
            }

        print(f"[SUBMIT] {slug} via {submit_act}...")
        resp = CLIENT.call_json(submit_act, params)["Response"]
        job_id = resp["JobId"]
        print(f"  -> JobId = {job_id}")
        pending.append({
            "slug": slug,
            "job_id": job_id,
            "query_act": query_act,
            "mode": mode,
            "image_path": job["image_path"],
            "submitted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        })

    # Poll all submitted jobs in this batch until completion
    while pending:
        time.sleep(10)
        still_running = []
        for item in pending:
            qresp = CLIENT.call_json(item["query_act"], {"JobId": item["job_id"]})["Response"]
            status = qresp.get("Status", "")
            print(f"  [{item['slug']}] JobId={item['job_id']} Status={status}")
            if status == "DONE":
                files_3d = qresp.get("ResultFile3Ds") or []
                glb_url = None
                preview_url = None
                for f3d in files_3d:
                    ftype = (f3d.get("Type") or "").upper()
                    furl = f3d.get("Url") or ""
                    if ftype == "GLB" or ".glb" in furl.lower():
                        glb_url = furl
                    if f3d.get("PreviewImageUrl"):
                        preview_url = f3d["PreviewImageUrl"]
                if not glb_url and files_3d:
                    glb_url = files_3d[0].get("Url")

                if glb_url:
                    r = requests.get(glb_url, timeout=180)
                    r.raise_for_status()
                    out_glb = OUT_DIR / f"{item['slug']}.glb"
                    out_glb.write_bytes(r.content)
                    if preview_url:
                        pr = requests.get(preview_url, timeout=60)
                        if pr.ok:
                            (OUT_DIR / f"{item['slug']}_preview.png").write_bytes(pr.content)
                    manifest[item["slug"]] = {
                        "jobId": item["job_id"],
                        "mode": item["mode"],
                        "glbPath": f"/models/v2/{item['slug']}.glb",
                        "sizeBytes": len(r.content),
                        "completedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    }
                    save_manifest(manifest)
                    print(f"[SAVED] {out_glb} ({len(r.content) // 1024} KB)")
                else:
                    print(f"[WARN] DONE but no GLB URL in {qresp}")
            elif status in ("FAIL", "FAILED"):
                print(f"[FAIL] {item['slug']}: {qresp}")
            else:
                still_running.append(item)
        pending = still_running


if __name__ == "__main__":
    batch_file = sys.argv[1]
    batch_jobs = json.loads(Path(batch_file).read_text(encoding="utf-8"))
    run_batch(batch_jobs)

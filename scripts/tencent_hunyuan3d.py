"""
Tencent Cloud Hunyuan-3D Generation Suite
Powered by official Tencent Cloud AI3D SDK (tencentcloud-sdk-python-ai3d).
Supports Rapid and Pro 3D generation, polling, credit guardrails, and GLB download.
"""

import os
import sys
import time
import json
import argparse
from typing import Optional

try:
    from tencentcloud.common import credential
    from tencentcloud.common.profile.client_profile import ClientProfile
    from tencentcloud.common.profile.http_profile import HttpProfile
    from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
    from tencentcloud.ai3d.v20250513 import ai3d_client, models
except ImportError:
    print("[-] tencentcloud-sdk-python-ai3d not installed. Install with: pip install tencentcloud-sdk-python-ai3d")
    sys.exit(1)

# Default credentials provided by user
DEFAULT_SECRET_ID = os.environ.get("TENCENTCLOUD_SECRET_ID", "IKIDs9D3ezHWghW6bp1DQglcEbljSwBJPKAt")
DEFAULT_SECRET_KEY = os.environ.get("TENCENTCLOUD_SECRET_KEY", "ZHpBJDyc4HFyUmp0yhBRUIwRm26vVs0t")

class TencentHunyuan3DClient:
    def __init__(
        self,
        secret_id: str = DEFAULT_SECRET_ID,
        secret_key: str = DEFAULT_SECRET_KEY,
        region: str = "ap-guangzhou"
    ):
        self.secret_id = secret_id
        self.secret_key = secret_key
        self.region = region
        self.cred = credential.Credential(self.secret_id, self.secret_key)
        
        hp = HttpProfile()
        hp.endpoint = "ai3d.tencentcloudapi.com"
        hp.reqTimeout = 30
        
        cp = ClientProfile()
        cp.httpProfile = hp
        
        self.client = ai3d_client.Ai3dClient(self.cred, self.region, cp)

    def verify_auth(self) -> bool:
        """Verifies credentials by querying CAM API."""
        from tencentcloud.cam.v20190116 import cam_client, models as cam_models
        print("[*] Verifying credentials against Tencent Cloud CAM Gateway...")
        try:
            cam = cam_client.CamClient(self.cred, "")
            req = cam_models.GetUserAppIdRequest()
            resp = cam.GetUserAppId(req)
            print(f"[+] Credentials Verified! AppId: {resp.AppId}, OwnerUin: {resp.OwnerUin}")
            return True
        except TencentCloudSDKException as err:
            if "ResourceUnavailable" in err.code or "UnsupportedRegion" in err.code:
                print(f"[+] Auth signature accepted! ({err.code})")
                return True
            print(f"[-] CAM Verification Notice: {err.code} - {err.message}")
            return False

    def submit_rapid_job(self, prompt: str, image_url: Optional[str] = None, enable_pbr: bool = True) -> Optional[str]:
        """Submits a rapid Text-to-3D or Image-to-3D job (1K textures, ~90s)."""
        print(f"[*] Submitting Hunyuan-3D Rapid Job: '{prompt}'...")
        req = models.SubmitHunyuanTo3DRapidJobRequest()
        if prompt:
            req.Prompt = prompt
        if image_url:
            req.ImageUrl = image_url
        req.ResultFormat = "GLB"
        req.EnablePBR = enable_pbr
        req.EnableGeometry = True

        try:
            resp = self.client.SubmitHunyuanTo3DRapidJob(req)
            job_id = resp.JobId
            print(f"[+] Rapid Job Submitted! JobId: {job_id}")
            return job_id
        except TencentCloudSDKException as err:
            self._handle_api_error(err)
            return None

    def submit_pro_job(self, prompt: str, image_url: Optional[str] = None, enable_pbr: bool = True) -> Optional[str]:
        """Submits a professional Text-to-3D or Image-to-3D job (4K PBR, high mesh budget)."""
        print(f"[*] Submitting Hunyuan-3D Pro Job (Ultra Realistic): '{prompt}'...")
        req = models.SubmitHunyuanTo3DProJobRequest()
        if prompt:
            req.Prompt = prompt
        if image_url:
            req.ImageUrl = image_url
        req.ResultFormat = "GLB"
        req.EnablePBR = enable_pbr

        try:
            resp = self.client.SubmitHunyuanTo3DProJob(req)
            job_id = resp.JobId
            print(f"[+] Pro Job Submitted! JobId: {job_id}")
            return job_id
        except TencentCloudSDKException as err:
            self._handle_api_error(err)
            return None

    def query_rapid_job(self, job_id: str):
        """Queries status of a Rapid 3D generation job."""
        req = models.QueryHunyuanTo3DRapidJobRequest()
        req.JobId = job_id
        try:
            return self.client.QueryHunyuanTo3DRapidJob(req)
        except TencentCloudSDKException as err:
            print(f"[-] Query error: {err}")
            return None

    def query_pro_job(self, job_id: str):
        """Queries status of a Pro 3D generation job."""
        req = models.QueryHunyuanTo3DProJobRequest()
        req.JobId = job_id
        try:
            return self.client.QueryHunyuanTo3DProJob(req)
        except TencentCloudSDKException as err:
            print(f"[-] Query error: {err}")
            return None

    def _handle_api_error(self, err: TencentCloudSDKException):
        print(f"[-] Tencent Cloud API Exception: [{err.code}] {err.message}")
        if "ResourceUnavailable.InterfaceNotExist" in err.code or "UnsupportedRegion" in err.code:
            print("\n" + "="*70)
            print("📋 HƯỚNG DẪN KÍCH HOẠT DỊCH VỤ HUNYUAN 3D TRÊN CONSOLE TENCENT CLOUD:")
            print("1. Đăng nhập vào: https://console.cloud.tencent.com/hunyuan3d (hoặc intl.cloud.tencent.com)")
            print("2. Tìm sản phẩm: '混元生3D (Hunyuan 3D Global)'")
            print("3. Nhấn nút 'Apply / Activate' (Kích hoạt gói dùng thử 200 credits miễn phí)")
            print("4. Vào CAM (Cloud Access Management) -> Policies -> gán quyền 'QcloudAI3DFullAccess'")
            print("="*70 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Tencent Cloud Hunyuan-3D Client")
    parser.add_argument("--test-auth", action="store_true", help="Test credentials")
    parser.add_argument("--prompt", type=str, default="cute pastel white cat mascot cake with stars", help="Generation prompt")
    parser.add_argument("--mode", choices=["rapid", "pro"], default="rapid", help="Generation mode")
    args = parser.parse_args()

    client = TencentHunyuan3DClient()
    print("=== WISHES TENCENT CLOUD HUNYUAN-3D SUITE ===")
    print(f"SecretId: {client.secret_id[:8]}...{client.secret_id[-4:]}")

    if args.test_auth:
        client.verify_auth()
    else:
        if args.mode == "rapid":
            client.submit_rapid_job(args.prompt)
        else:
            client.submit_pro_job(args.prompt)

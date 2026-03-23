import os
from dataclasses import dataclass

import requests
from requests import HTTPError


@dataclass
class DetectorClient:
    base_url: str
    timeout_seconds: int = 360

    @classmethod
    def from_env(cls) -> "DetectorClient":
        base_url = os.getenv("DETECTOR_API_BASE_URL", "http://127.0.0.1:5205")
        timeout = int(os.getenv("DETECTOR_API_TIMEOUT_SECONDS", "360"))
        return cls(base_url=base_url.rstrip("/"), timeout_seconds=timeout)

    def health(self) -> dict:
        response = requests.get(f"{self.base_url}/health", timeout=10)
        response.raise_for_status()
        return response.json()

    def detect(self, file_path: str, master_type: int = 1) -> dict:
        payload = {"filePath": file_path, "masterType": master_type}
        response = requests.post(
            f"{self.base_url}/detect",
            json=payload,
            timeout=self.timeout_seconds,
        )
        try:
            response.raise_for_status()
        except HTTPError as exc:
            raise RuntimeError(
                f"Detector API failed: {exc}. Response: {response.text}"
            ) from exc
        return response.json()

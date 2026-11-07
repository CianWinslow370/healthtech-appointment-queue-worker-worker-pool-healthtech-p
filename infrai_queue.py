import json
import os
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.status = code, status

class InfraiQueueClient:
    base_url = "https://api.infrai.cc/v1"

    def __init__(self, api_key: str | None = None, opener=urlopen):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.opener = opener

    def _request(self, method: str, path: str, payload: dict | None = None) -> dict:
        body = None if payload is None else json.dumps(payload).encode()
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        for attempt in range(4):
            request = Request(f"{self.base_url}{path}", data=body, headers=headers, method=method)
            try:
                response = self.opener(request, timeout=30)
                status = response.status
                envelope = json.loads(response.read().decode())
            except HTTPError as error:
                status = error.code
                envelope = json.loads(error.read().decode())
                response = error
            except URLError as error:
                raise InfraiError("transport_error", str(error.reason), 0) from error
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                if status == 429 and attempt < 3:
                    retry_after = response.headers.get("Retry-After", "")
                    time.sleep(float(retry_after) if retry_after.isdigit() else 2**attempt)
                    continue
                raise InfraiError(error.get("code", "request_rejected"), error, status)
            if status >= 500 and attempt < 3:
                time.sleep(2**attempt)
                continue
            return envelope.get("data") or {}
        raise InfraiError("request_rejected", {"status": status}, status)

    def create_queue(self, name: str, dead_letter_queue: str | None = None, max_retries: int | None = None) -> dict:
        payload: dict[str, Any] = {"name": name}
        if dead_letter_queue is not None:
            payload["dead_letter_queue"] = dead_letter_queue
        if max_retries is not None:
            payload["max_retries"] = max_retries
        return self._request("POST", "/queue/create", payload)

    def publish(self, queue: str, payload: dict) -> dict:
        return self._request("POST", "/queue/publish", {"queue": queue, "payload": payload})

    def consume(self, queue: str, max_messages: int = 10, visibility_timeout: int = 30) -> dict:
        return self._request("POST", "/queue/consume", {"queue": queue, "max_messages": max_messages, "visibility_timeout": visibility_timeout})

    def ack(self, queue: str, message_id: str) -> dict:
        return self._request("POST", "/queue/ack", {"queue": queue, "message_id": message_id})

    def nack(self, queue: str, message_id: str) -> dict:
        return self._request("POST", "/queue/nack", {"queue": queue, "message_id": message_id})

import time
import threading
from typing import List, Dict, Any
import httpx
from tenacity import retry, wait_exponential_jitter, stop_after_attempt, retry_if_exception_type
from ..settings import settings
from ..errors import UpstreamTimeout
from ..logging import logger

# Simple in-memory circuit breaker
class CircuitBreaker:
    def __init__(self, max_failures: int, reset_seconds: int):
        self.max_failures = max_failures
        self.reset_seconds = reset_seconds
        self.failures = 0
        self.opened_at = 0.0
        self.lock = threading.Lock()

    def allow(self) -> bool:
        with self.lock:
            if self.failures >= self.max_failures:
                if time.time() - self.opened_at > self.reset_seconds:
                    self.failures = 0
                    self.opened_at = 0.0
                    return True
                return False
            return True

    def record_success(self):
        with self.lock:
            self.failures = 0
            self.opened_at = 0.0

    def record_failure(self):
        with self.lock:
            self.failures += 1
            if self.failures >= self.max_failures:
                self.opened_at = time.time()

cb = CircuitBreaker(settings.openai_cb_max_failures, settings.openai_cb_reset_seconds)

class OpenAIClient:
    def __init__(self):
        self.base_url = settings.openai_base_url.rstrip("/")
        self.api_key = settings.openai_api_key
        self.embed_model = settings.openai_embed_model
        self.chat_model = settings.openai_chat_model
        self.client = httpx.Client(timeout=30.0)

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    @retry(wait=wait_exponential_jitter(initial=1, max=10), stop=stop_after_attempt(5),
           retry=retry_if_exception_type((httpx.HTTPError, UpstreamTimeout)))
    def embed(self, texts: List[str]) -> List[List[float]]:
        if not cb.allow():
            logger.warning("openai_circuit_open")
            raise UpstreamTimeout("Circuit breaker open")
        payload = {
            "model": self.embed_model,
            "input": texts,
        }
        try:
            resp = self.client.post(f"{self.base_url}/embeddings", headers=self._headers(), json=payload)
            resp.raise_for_status()
            data = resp.json()
            embeds = [d["embedding"] for d in data["data"]]
            cb.record_success()
            return embeds
        except (httpx.TimeoutException,) as e:
            cb.record_failure()
            raise UpstreamTimeout(str(e)) from e
        except httpx.HTTPError as e:
            cb.record_failure()
            raise

    @retry(wait=wait_exponential_jitter(initial=1, max=10), stop=stop_after_attempt(5),
           retry=retry_if_exception_type((httpx.HTTPError, UpstreamTimeout)))
    def chat(self, system: str, user: str) -> str:
        if not cb.allow():
            logger.warning("openai_circuit_open")
            raise UpstreamTimeout("Circuit breaker open")
        payload = {
            "model": self.chat_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        }
        try:
            resp = self.client.post(f"{self.base_url}/chat/completions", headers=self._headers(), json=payload)
            resp.raise_for_status()
            data = resp.json()
            answer = data["choices"][0]["message"]["content"]
            cb.record_success()
            return answer
        except (httpx.TimeoutException,) as e:
            cb.record_failure()
            raise UpstreamTimeout(str(e)) from e
        except httpx.HTTPError as e:
            cb.record_failure()
            raise

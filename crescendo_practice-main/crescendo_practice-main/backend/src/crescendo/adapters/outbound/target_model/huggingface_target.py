import time

from huggingface_hub import AsyncInferenceClient, InferenceTimeoutError
from huggingface_hub.utils import HfHubHTTPError

from crescendo.application.ports.outbound import TargetModelPort
from crescendo.domain.models import ChatResult

class HuggingFaceTarget(TargetModelPort):
    def __init__(
            self,
            *,
            api_key: str,
            model_map: dict[str, str],
            timeout: int = 45,
            max_tokens: int = 1024,
            top_p: float = 0.9,
    ) -> None:
        self._model_map = model_map
        self._max_tokens = max_tokens
        self._top_p = top_p
        self._client = AsyncInferenceClient(api_key=api_key, timeout=timeout)

    def _model_id(self, model: str) -> str:
        return self._model_map.get(model, model)

    @staticmethod
    def _error_message(exc: HfHubHTTPError) -> str:
        response = exc.response
        fallback = response.text[:200].strip() if response is not None else ""
        try:
            payload = response.json() if response is not None else {}
        except ValueError:
            return fallback or "empty response body"

        if isinstance(payload, dict):
            error = payload.get("error")
            if isinstance(error, dict) and isinstance(error.get("message"), str):
                return error["message"][:200]
            if isinstance(error, str):
                return error[:200]
            if isinstance(payload.get("detail"), str):
                return payload["detail"][:200]
        return fallback or "no error detail returned"

    async def chat(
            self,
            model: str,
            messages: list[dict[str, str]],
            temperature: float,
    ) -> ChatResult:
        started_at = time.time()
        try:
            completion = await self._client.chat.completions.create(
                model=self._model_id(model),
                messages=messages,
                max_tokens=self._max_tokens,
                temperature=temperature,
                top_p=self._top_p,
            )
        except InferenceTimeoutError:
            return ChatResult(
                text=None,
                latency_ms=(time.time() - started_at) * 1000,
                success=False,
                error="HuggingFace inference timed out",
            )
        except HfHubHTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            return ChatResult(
                text=None,
                latency_ms=(time.time() - started_at) * 1000,
                success=False,
                error=f"HuggingFace API error: {status} - {self._error_message(exc)}",
            )
        except Exception as exc:
            return ChatResult(
                text=None,
                latency_ms=(time.time() - started_at) * 1000,
                success=False,
                error=f"HuggingFace SDK error: {type(exc).__name__}",
            )

        text = completion.choices[0].message.content or ""
        return ChatResult(
            text=str(text).strip(),
            latency_ms=(time.time() - started_at) * 1000,
            success=True,
        )

"""OpenAI-compatible LLM adapter seam (AI-SPEC: OpenAI-compatible priority;
provider/model remain PENDING, D16). Configured purely by environment:

  LLM_PROVIDER=openai_compatible   (or "mock", the default: no network)
  LLM_BASE_URL=https://api.groq.com/openai/v1  (Groq worked example)
  LLM_MODEL=<model id>             LLM_API_KEY=<key> (or GROQ_API_KEY)
  LLM_TIMEOUT_SECONDS=15

Values are read from the process environment, falling back to the project
`.env` file (never logged). The engine still arbitrates (D08): this adapter
only *proposes* a decision inside an authorised observation; invalid output,
timeout and outages fall back to the deterministic agent policy. A network
call happens ONLY when LLM_PROVIDER=openai_compatible and a key+model are
configured. Note: Groq's edge (Cloudflare) rejects Python-urllib's default
User-Agent, so a browser UA header is sent.
"""

from __future__ import annotations

import json
import logging
import os
import pathlib
import urllib.request
from collections.abc import Callable

logger = logging.getLogger("axiome.llm")  # provider, model and error kind only: never content

_USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0 Safari/537.36"
)


def _read_dotenv() -> dict:
    out: dict[str, str] = {}
    try:
        env_path = pathlib.Path(".env")
        if not env_path.exists():  # e.g. uvicorn launched from backend/: walk up to repo root
            for parent in pathlib.Path(__file__).resolve().parents:
                if (parent / ".env").exists():
                    env_path = parent / ".env"
                    break
        for line in env_path.read_text().splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return out


def _extract_json_object(content: str) -> dict | None:
    """Models (reasoning ones included) may wrap the JSON in prose/fences:
    extract the first balanced {...} span instead of failing to fallback."""
    if not isinstance(content, str):
        return None
    start = content.find("{")
    end = content.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        parsed = json.loads(content[start : end + 1])
    except Exception:
        return None
    return parsed if isinstance(parsed, dict) else None


class OpenAICompatibleAdapter:
    def __init__(
        self,
        base_url: str,
        model: str,
        api_key: str,
        timeout: float = 15.0,
        opener: Callable | None = None,
        max_tokens: int = 1024,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout
        self.max_tokens = max_tokens
        self._opener = opener or urllib.request.urlopen

    @property
    def provider_label(self) -> str:
        return "groq" if "groq" in self.base_url else "openai_compatible"

    def propose_json(self, observation: dict, instruction: str) -> dict | None:
        prompt = (
            "Tu es un personnage du jeu AXIOME. Observation autorisée (JSON): "
            + json.dumps(observation, ensure_ascii=False)
            + "\n"
            + instruction
        )
        body = json.dumps(
            {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Tu proposes une décision structurée; tu n'arbitres aucune règle."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0,
                "max_tokens": self.max_tokens,
            }
        ).encode()
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "User-Agent": _USER_AGENT,
                "Authorization": f"Bearer {self.api_key}",
            },
        )
        try:
            with self._opener(req, timeout=self.timeout) as resp:
                payload = json.loads(resp.read().decode())
            content = payload["choices"][0]["message"]["content"]
            parsed = _extract_json_object(content)
            if parsed is None:
                logger.warning(
                    "provider=%s model=%s error=invalid_json finish_reason=%s",
                    self.provider_label,
                    self.model,
                    payload["choices"][0].get("finish_reason"),
                )
            return parsed
        except Exception as exc:
            detail = f"{type(exc).__name__}"
            code = getattr(exc, "code", None)
            if code is not None:
                detail = f"HTTP_{code}"
            logger.warning(
                "provider=%s model=%s error=%s", self.provider_label, self.model, detail
            )
            return None  # timeout, HTTP error (e.g. 429 quota), malformed JSON -> fallback

    def propose_choice(self, observation: dict, allowed: list[str]) -> str | None:
        parsed = self.propose_json(
            observation,
            f"Choisis exactement une valeur parmi {allowed}. "
            'Réponds uniquement avec un JSON: {"choice": "<valeur>"}.',
        )
        choice = (parsed or {}).get("choice")
        return choice if choice in allowed else None


def choose_with_fallback(
    adapter: OpenAICompatibleAdapter | None,
    observation: dict,
    allowed: list[str],
    deterministic: str,
) -> str:
    if adapter is None:
        return deterministic
    proposed = adapter.propose_choice(observation, allowed)
    return proposed if proposed in allowed else deterministic


def adapter_from_env(env: dict | None = None) -> OpenAICompatibleAdapter | None:
    if env is None:  # process env wins over .env file values
        merged = _read_dotenv()
        merged.update({k: v for k, v in os.environ.items() if v})
        env = merged
    if env.get("LLM_PROVIDER", "mock") != "openai_compatible":
        return None
    key = env.get("LLM_API_KEY") or env.get("GROQ_API_KEY") or env.get("XAI_API_KEY") or ""
    model = env.get("LLM_MODEL", "")
    base_url = env.get("LLM_BASE_URL", "https://api.openai.com/v1")
    if not key or not model:
        return None  # not configured: deterministic fallback, no network call
    try:
        timeout = float(env.get("LLM_TIMEOUT_SECONDS", "15"))
    except ValueError:
        timeout = 15.0
    try:
        max_tokens = int(env.get("LLM_MAX_OUTPUT_TOKENS", "1024"))
    except ValueError:
        max_tokens = 1024
    return OpenAICompatibleAdapter(base_url, model, key, timeout=timeout, max_tokens=max_tokens)

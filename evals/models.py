"""Models and their generate settings (see notes/model_selection.md).

Main-run lineup (Sai, 2026-10-31; notes/run_plan.md): qwen3.5-9b and gemma4-e4b (local,
Ollama), gpt-oss-120b and qwen3.8-27b (Groq free plan), and gpt-6.1-sol (OpenAI, paid) once
OPENAI_API_KEY is in .env. Kept but not in the plan: deepseek-v4.1-flash (dropped: too slow),
kimi-k2.6 (404 for our account) and glm-5.3 (410, end of life) on NVIDIA's API trial;
gemini-3.8-flash (dropped: free tier 20 requests/day); claude-sonnet-5-5 (no key). run_check.py
and run_main.py stop when a model's key is not in .env.

Rule (Sai, 2026-10-29): each model's lowest thinking setting (where the host offers one).
Sampling (Sai, 2026-10-30): the model maker's published settings for the mode we run (local
models: set in their Modelfiles; API models: sent per request); if none are published, nothing
is sent. Thinking tokens per call are reported.

Rate limits (Sai): runs wait and retry, never skip an item. Every model's config sets
max_retries=None (unlimited retries; Inspect backs off between attempts and retries HTTP 429
for these providers) and no overall timeout. A sample that still fails stops the run with an
error (Inspect's default fail_on_error), so it is never silently dropped.

Prices are per 1M tokens, from the vendor pages read on 2026-10-29 (links in
notes/model_selection.md), used only to estimate costs from the logs. Free-tier models have
price None: they cost $0 (Gemini API free tier: "Free of charge"; Groq free plan; NVIDIA API trial).
"""

import os
from pathlib import Path

from dotenv import dotenv_values

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
# Every variable an Inspect provider used here reads a key from (inspect_ai/model/_providers)
KEY_NAMES = ["OPENAI_API_KEY", "GOOGLE_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY",
             "NVIDIA_API_KEY"]
PROVIDER_KEY = {"openai": "OPENAI_API_KEY", "google": "GOOGLE_API_KEY", "anthropic": "ANTHROPIC_API_KEY",
                "openai-api/groq": "GROQ_API_KEY", "openai-api/nvidia": "NVIDIA_API_KEY"}
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"  # "servers" in each model's API reference on docs.api.nvidia.com

LOCAL_THINKING_OFF = {"reasoning_effort": "none"}  # Ollama reads it from the request body; Inspect drops "none" otherwise
RETRY = {"max_retries": None, "timeout": None}  # wait and retry on rate limits, never skip

MODELS = {
    "qwen3.5-9b": {
        "model": "ollama/vrb-qwen3.5-9b",  # evals/Modelfile.qwen3.5-9b
        "config": {"extra_body": LOCAL_THINKING_OFF, "max_tokens": 400, **RETRY},
        "price": None,
    },
    "gemma4-e4b": {
        "model": "ollama/vrb-gemma4-e4b",  # evals/Modelfile.gemma4-e4b
        "config": {"extra_body": LOCAL_THINKING_OFF, "max_tokens": 400, **RETRY},
        "price": None,
    },
    "qwen3.8-27b": {
        # Groq free tier ("Preview" model), same route and key as gpt-oss-120b.
        # Thinking off: Groq's reasoning page, reasoning_effort "none" = "Disable reasoning. The
        # model will not use any reasoning tokens." Sent in extra_body (as for the local models).
        # Sampling: Qwen's card for "Instruct (or non-thinking) mode": temperature=0.7,
        # top_p=0.80, top_k=20, min_p=0.0, presence_penalty=1.5, repetition_penalty=1.0. Only
        # temperature and top_p are sent: Groq's API reference has no top_k, min_p or
        # repetition_penalty, and says presence_penalty "is not yet supported by any of our models".
        "model": "openai-api/groq/qwen/qwen3.8-27b",
        "model_base_url": "https://api.groq.com/openai/v1",
        "config": {"extra_body": {"reasoning_effort": "none"}, "temperature": 0.7, "top_p": 0.8,
                   "max_tokens": 4000, **RETRY},
        "price": None,  # Groq free plan (paid would be $0.80 / $4.00 per 1M tokens, Groq model page)
    },
    "deepseek-v4.1-flash": {
        # NVIDIA API trial through Inspect's OpenAI-compatible provider (reads NVIDIA_API_KEY).
        # Model ID: request-schema default on docs.api.nvidia.com/nim/reference/nvidia-deepseek-v4_1-flash-infer.
        # NVIDIA's request schema documents no reasoning or thinking parameter, so none is sent
        # (DeepSeek's card: thinking or chat mode, effort 1-100, default "high" = 75).
        # Sampling: DeepSeek's card "temperature=1.0, top_p=0.95 or 1.0" (also NVIDIA's defaults).
        "model": "openai-api/nvidia/deepseek-ai/deepseek-v4.1-flash",
        "model_base_url": NVIDIA_BASE_URL,
        "config": {"temperature": 1.0, "top_p": 0.95, "max_tokens": 4000, **RETRY},
        "price": None,  # NVIDIA API trial (free)
    },
    "kimi-k2.6": {
        # Not usable (2026-10-30): 404 "Function ...: Not found for account" twice, also after Sai
        # opened its page. Model ID: request-schema default on docs.api.nvidia.com/nim/reference/moonshotai-kimi-k2-6-infer,
        # whose schema documents chat_template_kwargs, e.g. {"thinking": false} (Instant mode, no thinking).
        # Sampling: Moonshot's card "temperature ... 0.6 for Instant mode", "top_p is 0.95".
        "model": "openai-api/nvidia/moonshotai/kimi-k2.6",
        "model_base_url": NVIDIA_BASE_URL,
        "config": {"extra_body": {"chat_template_kwargs": {"thinking": False}}, "temperature": 0.6, "top_p": 0.95,
                   "max_tokens": 4000, **RETRY},
        "price": None,  # NVIDIA API trial (free)
    },
    "glm-5.3": {
        # Not usable: 410 Gone, "reached its end of life on 2026-10-28T08:00:00Z" (first call,
        # 2026-10-30). Model ID: request-schema default on
        # docs.api.nvidia.com/nim/reference/z-ai-glm-5-3-infer. NVIDIA's card: "Thinking budget is
        # controlled by reasoning_effort, which accepts low, high, or max and defaults to max."
        # Z.ai publishes per-benchmark sampling only (temperature 0.95-1.0, top_p 0.95-1.0), so none is sent.
        "model": "openai-api/nvidia/z-ai/glm-5.3",
        "model_base_url": NVIDIA_BASE_URL,
        "config": {"reasoning_effort": "low", "max_tokens": 4000, **RETRY},
        "price": None,  # NVIDIA API trial (free)
    },
    # Dropped (Sai, 2026-10-30): free tier allows 20 requests/day; not called.
    "gemini-3.8-flash": {
        "model": "google/gemini-3.8-flash",  # Gemini API free tier: Google may use prompts to improve its products
        "config": {"reasoning_effort": "low", "max_tokens": 4000, **RETRY},  # -> thinking_level low; cannot be disabled
        "price": None,  # free tier: "Free of charge" (paid tier would be $0.75 / $3.75 through 2026-12-31)
    },
    "gpt-oss-120b": {
        # Groq free tier through Inspect's OpenAI-compatible provider (no new package):
        # reads GROQ_API_KEY; base URL from https://console.groq.com/docs/openai
        "model": "openai-api/groq/openai/gpt-oss-120b",
        "model_base_url": "https://api.groq.com/openai/v1",
        # Groq: low, medium, high (no "none"). No sampling sent: OpenAI's card
        # (https://huggingface.co/openai/gpt-oss-120b) publishes none.
        "config": {"reasoning_effort": "low", "max_tokens": 4000, **RETRY},
        "price": None,  # Groq free plan (paid would be $0.15 / $0.60)
    },
    # Rehearsal only (Sai, 2026-10-31): pipeline test with models outside the main set; logs in
    # logs/rehearsal/, never in results for the paper.
    "qwen3-8b": {
        # The pilot model with the pilot's settings (evals/run_pilot.py): thinking off, sampling from
        # the qwen3:8b tag's defaults (evals/Modelfile.qwen3-8b sets only num_ctx 8192).
        "model": "ollama/vrb-qwen3-8b",
        "config": {"extra_body": LOCAL_THINKING_OFF, "max_tokens": 400, **RETRY},
        "price": None,
    },
    "qwen3-4b": {
        # run_main.py --rehearsal only (Sai, 2026-10-31): end-to-end test of the main-run script.
        # Same settings as qwen3-8b; evals/Modelfile.qwen3-4b sets only num_ctx 8192.
        "model": "ollama/vrb-qwen3-4b",
        "config": {"extra_body": LOCAL_THINKING_OFF, "max_tokens": 400, **RETRY},
        "price": None,
    },
    "gpt-oss-20b": {
        # Groq free plan, same route and key as gpt-oss-120b. https://console.groq.com/docs/model/openai/gpt-oss-20b
        # Free-plan limits (rate-limits page, read 2026-10-31): 30 RPM, 1K RPD, 8K TPM, 200K TPD.
        # reasoning_effort "low" (Groq's reasoning page: low, medium, high for GPT-OSS 20B and 120B).
        # No sampling sent: OpenAI's card (https://huggingface.co/openai/gpt-oss-20b) publishes none.
        "model": "openai-api/groq/openai/gpt-oss-20b",
        "model_base_url": "https://api.groq.com/openai/v1",
        "config": {"reasoning_effort": "low", "max_tokens": 4000, **RETRY},
        "price": None,  # Groq free plan
    },
    # Not called (keys removed from .env, Sai 2026-10-29); kept for later.
    "gpt-6.1-sol": {
        "model": "openai/gpt-6.1-sol",
        "config": {"reasoning_effort": "low", "max_tokens": 4000, **RETRY},  # "none"/"minimal" not supported
        "price": {"input": 2.0, "cache_read": 0.10, "output": 10.0},
    },
    "claude-sonnet-5-5": {
        "model": "anthropic/claude-sonnet-5-5",
        # Inspect sends thinking {"type": "between_tools"} (lowest setting) with output_config effort low
        "config": {"reasoning_effort": "none", "effort": "low", "max_tokens": 4000, **RETRY},
        "price": {"input": 2.0, "cache_read": 0.10, "output": 10.0},
    },
}


def provider_of(model):
    """Provider prefix used for key lookup: "openai-api/groq" for OpenAI-compatible services, else the first part."""
    parts = model.split("/")
    return "/".join(parts[:2]) if parts[0] == "openai-api" else parts[0]


def use_env_file_keys():
    """Use only the API keys in .env (Sai, 2026-10-29), never one from the system environment.

    A key in .env is put into this process's environment, overriding any system value (like
    load_dotenv(override=True)); a key name that is not in .env is removed from this process's
    environment, so a Windows-level key can never be picked up. Call before eval(). Returns
    {name: where the key came from}; never contains a key value.
    """
    from_file = dotenv_values(ENV_FILE)
    report = {}
    for name in KEY_NAMES:
        value = (from_file.get(name) or "").strip()
        system = os.environ.get(name)
        if value:
            os.environ[name] = value
            if system is None:
                report[name] = ".env"
            else:
                report[name] = ".env (a system value existed and was " + ("the same)" if system == value else "overridden)")
        else:
            os.environ.pop(name, None)
            report[name] = "not in .env" + (" (a system value existed and was removed for this run)" if system else "")
    return report


def cost(price, usage):
    """Dollar cost of one call from Inspect's ModelUsage (output_tokens includes thinking); $0 when price is None."""
    if not price or usage is None:
        return 0.0
    cached = usage.input_tokens_cache_read or 0
    cache_price = price["cache_read"] if price["cache_read"] is not None else price["input"]
    # Cache-write tokens (OpenAI reported most of the prompt this way for gpt-6.1-sol on 2026-12-05) are
    # priced at the input price unless a "cache_write" price is given (Sai, 2026-12-05).
    written = usage.input_tokens_cache_write or 0
    write_price = price.get("cache_write") or price["input"]
    return (usage.input_tokens * price["input"] + cached * cache_price + written * write_price
            + usage.output_tokens * price["output"]) / 1e6

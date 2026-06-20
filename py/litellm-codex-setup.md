# ChatGPT Subscription Access via LiteLLM

> Last updated: 2026-06-16

## TL;DR

How to call OpenAI's ChatGPT subscription quota through LiteLLM's `chatgpt/` provider — OAuth device flow, the Responses API, supported models, and the gotchas of hitting the raw app backend instead of `api.openai.com`.

**Use this when:**
- You want LLM access billed against a ChatGPT Plus / Pro / Business subscription rather than the metered Platform API.
- The workload is personal automation, experiments, prototypes, or anything where subscription-quota economics make sense.
- You have already adopted [`./litellm.md`](./litellm.md) as the call surface and only need to add a subscription-backed provider.

**Don't use this for:**
- Production services that need an SLA → use the official OpenAI API (`OPENAI_API_KEY`) instead. The subscription backend can break at any time.
- Workloads that depend on `max_tokens`/`max_output_tokens`, metadata fields, or other Platform-API-only parameters — the raw backend strips them.
- Streaming-heavy workloads where exact token usage is required for billing — see [Operational notes](#operational-notes).

This doc is scoped to "make subscription-backed calls land." The general LiteLLM client pattern (`LiteLLMClient`, retries, structured output, FastAPI integration, error classification) lives in [`./litellm.md`](./litellm.md).

## Table of Contents

| Phase | Section |
|-------|---------|
| 1. Concepts | [How This Actually Works](#how-this-actually-works), [Rule Of Thumb](#rule-of-thumb) |
| 2. Setup | [Prerequisites](#prerequisites), [Install](#install), [First-Time OAuth Device Flow](#first-time-oauth-device-flow), [Token Storage](#token-storage) |
| 3. Build | [Minimal Example](#minimal-example), [Multi-Turn Messages](#multi-turn-messages), [Reading The Response](#reading-the-response), [Reasoning Effort](#reasoning-effort) |
| 4. Operate | [Supported Models](#supported-models), [Environment Variables](#environment-variables), [Operational Notes](#operational-notes), [Troubleshooting](#troubleshooting) |
| 5. Refs | [Sources](#sources) |

## How This Actually Works

There are two separate backends behind "OpenAI", with separate billing and separate auth:

| Door | Endpoint | Auth | Billing | Stability |
|---|---|---|---|---|
| Official API | `api.openai.com/v1` | Platform API key | Prepaid credit, metered per token | Stable, supported, spec-compliant |
| Subscription backend | `chatgpt.com/backend-api/codex` | OAuth token (same kind `codex login` produces) | Draws down ChatGPT/Codex subscription quota | Undocumented, can break at any time |

LiteLLM's `chatgpt/` provider targets the **second** door. It is not endorsed by OpenAI.

### Impersonating the Codex CLI — what that means concretely

The subscription backend tries to verify that a request really came from the Codex CLI. LiteLLM passes that check by reproducing the CLI's request fingerprint, not just the payload:

- **Destination**: `chatgpt.com/backend-api/codex` (not `api.openai.com`).
- **Auth**: the OAuth token from the device flow.
- **Headers**: a Codex-CLI-style `User-Agent` and an "originator" value — this is why LiteLLM exposes `CHATGPT_ORIGINATOR` and `CHATGPT_USER_AGENT` as env vars.
- **Body shape**: a Codex-CLI-shaped Responses payload, including a specific system prompt that OpenAI's auth check looks for.

The backend sees "right URL + right token + right headers + right body shape → this is the Codex CLI" and accepts. It is reproducing a legitimate client's fingerprint, not forging credentials. If OpenAI changes the check, third-party tools using this approach stop working until they are updated.

### Standard interface, non-standard destination

The *function you call* and the *place the request lands* are decoupled:

- **Front (your code)**: `litellm.responses(model=..., input=...)` — identical to calling the official API.
- **Back (actual transport)**: LiteLLM re-packages the request as a Codex-CLI call and sends it to the app backend, **not** the official gateway.

```
responses()   →  [as-is]                →  backend (Responses-native)
completion()  →  [convert to Responses]  →  backend  →  [convert back to ChatCompletions]
```

Front door looks normal; the cargo goes out the back door. That's why a standard interface still produces non-standard errors.

### Why `responses()`, not `completion()`

Subscription access is native to the Responses API. The backend speaks Responses as its mother tongue — it takes Responses-shaped requests and returns Responses-shaped output. Chat Completions is not native to it.

- `litellm.responses(...)` → sent through as-is, no translation.
- `litellm.completion(...)` → for supported models, Chat Completions is bridged to Responses on the way in and back on the way out. Both work, but bridging adds a translation layer where mismatches (empty outputs, dropped fields) can hide.

**Default to `litellm.responses(...)` on this provider.** Only reach for `litellm.completion(...)` if you genuinely need the Chat Completions envelope (e.g., a shared `LiteLLMClient` that already speaks `complete_text`/`complete_structured`).

### Practical consequences of hitting the raw backend

Because it is the app backend, not the normalizing official gateway, it is stricter and more fragile:

- **Strict input shape.** Rejects the string shorthand for `input` with `"Input must be a list"`. The official gateway would normalize a string; the raw backend expects the array form the CLI always sends.
- **Stripped params.** The backend rejects token-limit fields (`max_tokens`, `max_output_tokens`, `max_completion_tokens`) and metadata; LiteLLM strips them silently. Don't rely on them.
- **Can get blocked.** Some networks see a Cloudflare challenge on `/backend-api/codex`. A valid token alone isn't always sufficient.
- **Can break on OpenAI's side anytime.** The dependency on an undocumented body shape is the structural risk.

## Rule Of Thumb

- Need stability or SLA → official API key (`api.openai.com`) with metered billing. Use [`./litellm.md`](./litellm.md) as the call layer with `openai/...` model strings.
- Want to spend ChatGPT subscription quota for personal automation or experiments → the `chatgpt/` route, accepting the strictness and fragility above.

When something fails, the useful frame is: *"this would've worked on the official API; the raw backend is just pickier."*

## Prerequisites

- An active **ChatGPT Plus, Pro, or Business** subscription on the account you will sign in with.
- Python 3.10+ (LiteLLM's supported floor) and any dep manager (`uv`, `pip`, `poetry`).
- A graphical browser reachable from the machine that performs the one-time OAuth step (does not have to be the same machine that runs the code afterward — see [First-Time OAuth Device Flow](#first-time-oauth-device-flow)).

## Install

```bash
uv add litellm
# or
pip install litellm
```

That is enough for direct `litellm.responses(...)` calls. Async helpers, retries, and structured output ride on the same client surface documented in [`./litellm.md`](./litellm.md).

## First-Time OAuth Device Flow

The first time you call a `chatgpt/...` model, LiteLLM will:

1. Print a **verification URL** (e.g. `https://auth.openai.com/codex/device`) and a **short device code**.
2. Block until you complete the flow.

Open the URL in a browser **on any device**, sign in with the ChatGPT account that holds your subscription, paste the code, and approve. Control returns to LiteLLM as soon as the approval lands, and the response continues.

The OAuth token is then cached on disk for reuse — subsequent calls do not prompt again until the token expires or is revoked.

### Streaming-safe printing

Python's stdout is block-buffered when piped. Long-running first-time runs can appear to hang while the device code sits in an unflushed buffer. For CLI scripts that call `litellm.responses(...)` for the first time, run them with `python -u` or `PYTHONUNBUFFERED=1` so the device code reaches the terminal immediately.

## Token Storage

- Default location: `$CHATGPT_TOKEN_DIR/$CHATGPT_AUTH_FILE`.
- Default filename: `auth.json`.
- If `CHATGPT_TOKEN_DIR` is unset, LiteLLM picks a sensible per-user default (verify on first run; it has historically been `~/.litellm/chatgpt/`).
- Set `CHATGPT_TOKEN_DIR` to a stable, writable directory in any environment where multiple LiteLLM users share a machine, or where token persistence should live alongside other project secrets.

## Minimal Example

```python
import litellm

response = litellm.responses(
    model="chatgpt/gpt-5.5",
    input=[{"role": "user", "content": "hello"}],
)
print(response.output_text)
```

The first invocation triggers the OAuth flow described above. Subsequent calls reuse the cached token.

## Multi-Turn Messages

`input` accepts the same shape as Chat Completions `messages`:

```python
import litellm

response = litellm.responses(
    model="chatgpt/gpt-5.5",
    input=[
        {"role": "system", "content": "Return only valid JSON for the schema."},
        {"role": "user", "content": "First request."},
        {"role": "assistant", "content": "..."},
        {"role": "user", "content": "Follow-up request."},
    ],
)
print(response.output_text)
```

Pass a list, never a bare string. The raw backend rejects the string shorthand (see [Troubleshooting](#troubleshooting)).

## Reading The Response

`litellm.responses(...)` returns a `ResponsesAPIResponse` (Pydantic). The convenient way to get the final assistant text is `response.output_text`. The full structure:

```python
response.output                       # list[dict]
response.output[0]["content"]         # list[{type, text, ...}]
response.output[0]["content"][0]["text"]   # the raw string
```

If you need to traverse it manually (e.g. to capture tool calls or multi-segment responses), iterate `response.output` and collect content blocks whose `type` is `"output_text"` or `"text"`.

## Reasoning Effort

The Responses API takes reasoning configuration via a nested object:

```python
response = litellm.responses(
    model="chatgpt/gpt-5.5",
    input=[...],
    reasoning={"effort": "medium"},   # "low" | "medium" | "high"
)
```

Whether the parameter is honored depends on the underlying model and on what the subscription backend currently passes through. Sanity-check by measuring latency across `low`/`medium`/`high` for the same prompt: if it varies, the effort is reaching the model. If LiteLLM rejects the kwarg with `TypeError`, fall back to omitting it.

## Supported Models

LiteLLM's official `chatgpt/` provider docs list a snapshot of models, but the **docs lag the actual model list.** Treat the table as a hint, then probe with a `hello` call.

| Model string | Status (2026-06-16) | Notes |
|---|---|---|
| `chatgpt/gpt-5.5` | Verified working empirically | Not in the official table, but accepted by the backend. Strong on structured output and non-English prompts. |
| `chatgpt/gpt-5.4` / `gpt-5.4-pro` | In official table | General chat tier. Verify multimodal support before relying on it. |
| `chatgpt/gpt-5.3-codex` / `-codex-spark` | In official table | Older Codex variants. |
| `chatgpt/gpt-5.3-instant` / `-chat-latest` | In official table | Lightweight / rolling alias. |

When something stops working, re-check the [LiteLLM provider docs](https://docs.litellm.ai/docs/providers/chatgpt) and the [provider source](https://github.com/BerriAI/litellm) — the official table appears to lag the actual model list. **Trust an empirical `hello` call over the docs.**

## Environment Variables

| Variable | Purpose | Default |
|---|---|---|
| `CHATGPT_TOKEN_DIR` | Directory holding the OAuth token. | Per-user default (see [Token Storage](#token-storage)). |
| `CHATGPT_AUTH_FILE` | Filename for the cached token. | `auth.json` |
| `CHATGPT_API_BASE` | Override the Responses API endpoint. | OpenAI default |
| `CHATGPT_USER_AGENT` | Override the User-Agent header. | LiteLLM default |
| `CHATGPT_USER_AGENT_SUFFIX` | Append to the default User-Agent. | unset |
| `CHATGPT_ORIGINATOR` | Override the originator header value. | LiteLLM default |

## Operational Notes

- **Subscription scope.** Plus / Pro / Business tiers carry message caps. For evaluation loops or benchmark fan-out, prefer Pro or Business or batch deliberately.
- **No metered billing.** Token usage from this provider does not generate metered API charges. Cost is the subscription itself. Log usage manually if you need a cost-per-task number — `response.usage` is opportunistic here.
- **Streaming.** The Responses API exposes a streaming surface; LiteLLM forwards it. For single-shot generation, non-streaming is simpler and removes one class of bridge bugs.
- **Multimodal.** Verify the chosen model accepts image input before relying on it. Models advertised as text-only on the official side may silently drop image content here.
- **Per-call defaults.** Centralize model + reasoning effort behind a single wrapper (mirrors the `LiteLLMClient` pattern in [`./litellm.md`](./litellm.md)) so swapping back to the official API or another provider is one file.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Repeated OAuth prompts | Token file unwritable or `CHATGPT_TOKEN_DIR` points to a non-persistent location. | Set `CHATGPT_TOKEN_DIR` to a stable, writable directory and re-auth. |
| `model not found` | Typo or model not exposed by the chatgpt provider at the moment. | Re-check the [Supported Models](#supported-models) table. Try a `hello` call first — the official LiteLLM docs lag the actual model list. |
| `unauthorized` after long idle | Token expired or the ChatGPT session was revoked. | Delete `auth.json` and re-auth. |
| `Input must be a list` | You passed `input="some string"` instead of `input=[{"role": "user", "content": "..."}]`. The raw backend rejects the string shorthand. | Always wrap as a message list. |
| `max_tokens`/`max_output_tokens` silently no-op | The raw backend rejects those fields; LiteLLM strips them. | Don't depend on them. Control output length via the prompt. |
| Cloudflare challenge / HTML body on a JSON request | The network or IP triggered Cloudflare on `/backend-api/codex`. | Switch network, retry, or wait. A valid token is not always sufficient. |
| Reasoning effort silently no-op | `reasoning={"effort": ...}` not honored by this model on this surface. | Remove it; treat the model's default behavior as authoritative. Latency change between `low`/`medium`/`high` is a quick sanity check. |
| Non-ASCII output garbled | Encoding issue at the print/log level. | Confirm terminal encoding is UTF-8. |
| Empty `output_text` but no error | You called `litellm.completion(...)` and the Chat-Completions ⇄ Responses bridge dropped fields on the return trip. | Call `litellm.responses(...)` directly and read `response.output_text`. |
| Device code never shows up; script appears to hang | Python's stdout is block-buffered when piped. | Re-run with `python -u`, or `PYTHONUNBUFFERED=1`. |

## Sources

- [LiteLLM — ChatGPT Subscription provider docs](https://docs.litellm.ai/docs/providers/chatgpt)
- [LiteLLM — Providers index](https://docs.litellm.ai/docs/providers)
- [BerriAI/litellm Issue #18753 — Feature request: ChatGPT Pro/Max subscriptions](https://github.com/BerriAI/litellm/issues/18753)
- [BerriAI/litellm Issue #27175 — Known bug, ChatGPT subscription auth edge case](https://github.com/BerriAI/litellm/issues/27175)
- [`jslorrma/litellm-codex-oauth-provider`](https://github.com/jslorrma/litellm-codex-oauth-provider) — alternative third-party provider that piggybacks on Codex CLI auth (`~/.codex/auth.json`). Use only if the official `chatgpt/` provider breaks.

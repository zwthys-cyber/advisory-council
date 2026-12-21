#!/usr/bin/env python3
"""Ask one advisory-council member (DeepSeek or Gemini) a public question.

Credentials come from the Secure Vault via dynamic_credentials surrogates
(custom.deepseek / custom.gemini); no key ever lives in this file.
Usage: ask_advisor.py <deepseek|gemini> "<question>" [--model MODEL]
"""
import argparse
import os
import json
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

SYSTEM = (
    "你是参谋团的一名参谋。只回答问题本身，给出你的判断、理由和风险点，"
    "不要客套，不要假设你知道提问者的私人情况。用中文回答。"
)

ADVISORS = {
    "deepseek": {
        "connector": "custom.deepseek",
        "host": "api.deepseek.com",
        "url": "https://api.deepseek.com/chat/completions",
        "default_model": "deepseek-flash",
    },
    "gemini": {
        "connector": "custom.gemini",
        "host": "generativelanguage.googleapis.com",
        "url": "https://generativelanguage.googleapis.com/v1beta/interactions",
        "default_model": "gemini-helium",
    },
}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def ask(name: str, question: str, model: str, system: str = SYSTEM,
        timeout: int = 180) -> str:
    cfg = ADVISORS[name]
    if name == "deepseek":
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": question},
            ],
        }
    else:  # gemini Interactions API
        payload = {"model": model, "input": system + "\n\n问题：" + question}

    request = urllib.request.Request(
        cfg["url"],
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Api-Revision": "2026-05-20"},
        method="POST",
    )
    add_surrogate_to_request(request, cfg["connector"], allowed_hosts=[cfg["host"]])
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(request, timeout=timeout) as response:
            data = read_json_response(response)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:500]
        raise AdvisorError(e.code, f"{name} API HTTP {e.code}: {body}")

    if name == "deepseek":
        return data["choices"][0]["message"]["content"]
    # Gemini Interactions API: text lives in steps[].content[].text
    if isinstance(data, dict) and data.get("output_text"):
        return data["output_text"]
    texts = []
    for step in data.get("steps", []):
        if step.get("type") != "model_output":
            continue
        for part in step.get("content", []):
            if part.get("type") == "text" and part.get("text"):
                texts.append(part["text"])
    if texts:
        return "\n".join(texts)
    return json.dumps(data, ensure_ascii=False)[:4000]


class AdvisorError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


# Free-tier Gemini models 503 under load; fall back in order.
GEMINI_FALLBACKS = ["gemini-helium", "gemini-4-hydrogen", "gemini-3.5-flash-lite"]


def deepseek_balance() -> dict:
    request = urllib.request.Request("https://api.deepseek.com/user/balance")
    add_surrogate_to_request(request, "custom.deepseek",
                             allowed_hosts=["api.deepseek.com"])
    opener = urllib.request.build_opener(NoRedirect())
    with opener.open(request, timeout=30) as response:
        return read_json_response(response)


def ask_codex(question: str, system: str = SYSTEM) -> str:
    """Codex runs on the user's server, logged in with ChatGPT.

    Read-only sandbox, ephemeral, in /tmp so it never touches projects.
    SSH needs the explicit identity file: the default lookup misses it.
    """
    prompt = system + "\n不要运行任何命令，不要修改任何文件。\n\n问题：" + question
    remote = (
        "mkdir -p /tmp/advisory-council && timeout 600 "
        "/root/.local/bin/codex exec --sandbox read-only "
        "--skip-git-repo-check --ephemeral -C /tmp/advisory-council -"
    )
    result = subprocess.run(
        [
            "ssh", "-i", "/home/hatch/.ssh/id_ed25519",
            "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes",
            "-o", "ConnectTimeout=15", os.environ.get("CODEX_SSH_TARGET", "root@YOUR-SERVER"), remote,
        ],
        input=prompt, capture_output=True, text=True, timeout=660,
    )
    if result.returncode != 0:
        raise SystemExit(f"codex failed: {result.stderr[-500:]}")
    return result.stdout.strip()


def run_question(advisor: str, question: str, model, system: str,
                 timeout: int, fallback: bool = True) -> str:
    if advisor == "codex":
        return ask_codex(question, system)
    if advisor == "gemini" and not model and fallback:
        last = None
        for m in GEMINI_FALLBACKS:
            try:
                return ask("gemini", question, m, system, timeout)
            except AdvisorError as e:
                last = e
                if e.code not in (429, 503):
                    raise
        raise last
    return ask(advisor, question,
               model or ADVISORS[advisor]["default_model"], system, timeout)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("advisor", choices=sorted(ADVISORS) + ["codex"])
    parser.add_argument("question", nargs="?", default=None)
    parser.add_argument("--model", default=None)
    parser.add_argument("--system", default=SYSTEM)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--no-fallback", action="store_true")
    parser.add_argument("--test", action="store_true",
                        help="ping the advisor, print JSON result")
    parser.add_argument("--balance", action="store_true",
                        help="deepseek only: print balance JSON")
    args = parser.parse_args()
    if args.balance:
        print(json.dumps(deepseek_balance(), ensure_ascii=False))
        return
    if args.test:
        start = time.time()
        try:
            reply = run_question(args.advisor, "用一句话确认你在线。",
                                 args.model, args.system, args.timeout,
                                 not args.no_fallback)
            print(json.dumps({
                "ok": True,
                "latency_ms": int((time.time() - start) * 1000),
                "message": reply.strip()[:200],
            }, ensure_ascii=False))
        except Exception as e:  # report, don't crash: UI shows the reason
            print(json.dumps({
                "ok": False,
                "latency_ms": int((time.time() - start) * 1000),
                "message": str(e)[:300],
            }, ensure_ascii=False))
        return
    if not args.question:
        parser.error("question is required unless --test or --balance")
    try:
        print(run_question(args.advisor, args.question, args.model,
                           args.system, args.timeout, not args.no_fallback))
    except AdvisorError as e:
        raise SystemExit(str(e))


if __name__ == "__main__":
    main()

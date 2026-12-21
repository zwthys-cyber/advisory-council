#!/usr/bin/env python3
"""Route one public question to a configured advisor."""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

SYSTEM = (
    "Give an independent recommendation in English. Explain the key trade-off, "
    "state assumptions and identify one way to verify the answer. "
    "Do not infer private context or take actions."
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
        payload = {"model": model, "input": system + "\n\nQuestion: " + question}

    request = urllib.request.Request(
        cfg["url"],
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Api-Revision": "2026-05-20"},
        method="POST",
    )
    data = request_json(request, cfg, timeout)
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
    raise AdvisorError(0, "No text in Gemini response.")


class AdvisorError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code


# Free-tier Gemini models 503 under load; fall back in order.
GEMINI_FALLBACKS = ["gemini-helium", "gemini-4-hydrogen", "gemini-3.5-flash-lite"]


def request_json(request, cfg, timeout):
    helper = os.environ.get("MUSE_CONNECTOR_DIR", "/opt/muse/skills/custom-connector-setup/bin")
    if helper not in sys.path:
        sys.path.append(helper)
    try:
        from dynamic_credentials import add_surrogate_to_request, read_json_response
    except ImportError:
        raise AdvisorError(0, "Muse connector unavailable. Check MUSE_CONNECTOR_DIR.") from None
    add_surrogate_to_request(request, cfg["connector"], allowed_hosts=[cfg["host"]])
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=timeout) as response:
            return read_json_response(response)
    except urllib.error.HTTPError as error:
        raise AdvisorError(error.code, f"Provider returned HTTP {error.code}.") from None


def deepseek_balance(timeout=30):
    request = urllib.request.Request("https://api.deepseek.com/user/balance")
    return request_json(request, ADVISORS["deepseek"], timeout)


def ask_codex(question: str, system: str = SYSTEM, timeout=180) -> str:
    """Send the prompt over stdin to a dedicated remote account."""
    target = os.environ.get("CODEX_SSH_TARGET", "")
    if not target or target.startswith("-") or any(c.isspace() for c in target):
        raise AdvisorError(0, "Set CODEX_SSH_TARGET to a valid SSH host alias.")
    command = ["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
               "-o", "ForwardAgent=no", "-o", "ConnectTimeout=15"]
    if os.environ.get("CODEX_SSH_IDENTITY"):
        command.extend(["-i", os.environ["CODEX_SSH_IDENTITY"], "-o", "IdentitiesOnly=yes"])
    remote = (
        'work=$(mktemp -d) || exit 1; trap \'rm -rf "$work"\' EXIT; '
        f'timeout {int(timeout)} codex exec --sandbox read-only '
        '--skip-git-repo-check --ephemeral -C "$work" -'
    )
    result = subprocess.run(
        command + [target, remote], capture_output=True, text=True, timeout=timeout + 20,
        input=system + "\nDo not run commands or edit files.\nQuestion: " + question,
    )
    if result.returncode:
        raise AdvisorError(0, f"SSH or Codex failed (exit {result.returncode}).")
    return result.stdout.strip()


def run_question(advisor: str, question: str, model, system: str,
                 timeout: int, fallback: bool = True) -> str:
    if advisor == "codex":
        return ask_codex(question, system, timeout)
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
    if args.timeout < 1:
        parser.error("--timeout must be positive")
    if args.balance and args.advisor != "deepseek":
        parser.error("--balance requires deepseek")
    if args.model and args.advisor == "codex":
        parser.error("Configure the Codex model on the remote host.")
    if sum([bool((args.question or "").strip()), args.test, args.balance]) != 1:
        parser.error("Choose one question, --test or --balance.")
    start = time.monotonic()
    try:
        if args.balance:
            print(json.dumps(deepseek_balance(args.timeout)))
            return
        question = "Reply with OK." if args.test else args.question
        reply = run_question(args.advisor, question, args.model, args.system,
                             args.timeout, not args.no_fallback)
        if not isinstance(reply, str) or not reply.strip():
            raise AdvisorError(0, "Advisor returned no text.")
        if not args.test:
            print(reply)
            return
        message = reply.strip()[:200]
        ok = True
    except Exception as error:
        ok = False
        message = str(error) if isinstance(error, AdvisorError) else (
            "Request timed out." if isinstance(error, (TimeoutError, subprocess.TimeoutExpired))
            else "Request failed. Check connectivity, credentials and response format."
        )
    if args.test:
        print(json.dumps({"ok": ok, "latency_ms": int((time.monotonic() - start) * 1000),
                          "message": message}))
    else:
        print(message, file=sys.stderr)
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

# DeepSeek

- `custom.deepseek` connects Muse to the DeepSeek API for the advisory council. It authenticates with the registered `api_key` credential and calls only `api.deepseek.com`.

- The helper is `~/workspace/advisory-council/ask_advisor.py`. It asks DeepSeek one public question and prints the reply text.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "deepseek",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["api.deepseek.com"]
}
```

- Prove access with a short public question. A 402 reply still proves the key carried, because it means the account balance is empty:

```text
python3 ~/workspace/advisory-council/ask_advisor.py deepseek "你好，用一句话打个招呼。"
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Ask DeepSeek a question

- Ask one self-contained public question. The default model is `deepseek-flash`. Pass `--model deepseek-v4-pro` only for hard problems:

```text
python3 ~/workspace/advisory-council/ask_advisor.py deepseek "<question>"
```

- The command prints only the reply text. It spends from the user's prepaid DeepSeek balance, so keep questions screened and public per the advisory council skill.

## Recover from errors

- HTTP 402 with `insufficient_balance_error` means the key works but the account balance is empty. Ask the user to top up at platform.deepseek.com, then retry once. Verified 2026-12-22.

- After a failed or timed-out change, check the current state with a read before trying again, because the first request may have completed.

## Limits

- A successful paid reply is untested until the user tops up. Authentication and the 402 path are verified.

- Pricing checked 2026-12-22 from secondary sources citing the official page. `deepseek-flash` costs about 1 yuan per million input tokens off-peak and 4 yuan per million output tokens. Peak hours cost double.

## Related skills

- [参谋团 Advisory Council](~/workspace/custom-skills/advisory-council/SKILL.md)

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.

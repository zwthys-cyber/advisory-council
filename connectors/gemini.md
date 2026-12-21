# Gemini

- `custom.gemini` connects Muse to the Gemini API free tier for the advisory council. It authenticates with the registered `api_key` credential and calls only `generativelanguage.googleapis.com`.

- The helper is `~/workspace/advisory-council/ask_advisor.py`. It asks Gemini one public question and prints the reply text.

## Connect

- The connection was registered with `credentials.request_api_access` and these details. Reuse them to reconnect:

```json
{
  "provider": "gemini",
  "auth_scheme": "api_key",
  "placement": "custom_header:x-goog-api-key",
  "api_hosts": ["generativelanguage.googleapis.com"]
}
```

- Prove access with a short public question:

```text
python3 ~/workspace/advisory-council/ask_advisor.py gemini "你好，用一句话打个招呼。"
```

## Credentials

- The registered connection holds the credential. Helpers import `/opt/muse/skills/custom-connector-setup/bin/dynamic_credentials.py`, which returns an `hsurr:` surrogate and places it where the provider reads the key. Muse swaps in the real credential only on an approved request to a registered host.

- Never put a key, token, password or cookie in this doc, a helper, a command argument, an environment variable or a log. Never ask the user to paste one in chat.

- Keep redirects disabled on authenticated requests.

- On a 401 or 403, check the request first. Confirm that the helper attached the credential, that the host is registered and that the placement and scopes match.

- Only when a request that carried the credential is still rejected, call `credentials.request_api_access` with the details above and `"reconnect": true`.

## Ask Gemini a question

- Ask one self-contained public question through the Interactions API. Without `--model`, the helper tries `gemini-helium`, then `gemini-4-hydrogen`, then `gemini-3.5-flash-lite` when a model returns 429 or 503:

```text
python3 ~/workspace/advisory-council/ask_advisor.py gemini "<question>"
```

- The command prints only the reply text, read from `steps[].content[].text`. Verified 2026-12-22 with a live free-tier reply.

## Recover from errors

- HTTP 503 with a high demand message means that free-tier model is overloaded. The helper falls back to the next free model on its own. Verified 2026-12-22 for `gemini-helium` and `gemini-4-hydrogen`, while `gemini-3.5-flash-lite` answered.

- After a failed or timed-out change, check the current state with a read before trying again, because the first request may have completed.

## Limits

- Free-tier content may be used by Google to improve its products. Ask only fully public questions, screened by Muse first.

- The user's Gemini Pro subscription is separate billing and does not fund API calls. The user chose the free tier on 2026-12-22 and declined the Pro monthly credits route, which needs a prepaid paid tier.

## Related skills

- [参谋团 Advisory Council](~/workspace/custom-skills/advisory-council/SKILL.md)

- Use `muse.skill_search` to find other skills and `muse.connector_search` to find other connectors.

# Gemini

Register `custom.gemini` through the Muse secure credential form using `credentials.request_api_access`. Keep the key out of chat, files, shell arguments and logs.

```json
{
  "provider": "gemini",
  "auth_scheme": "api_key",
  "placement": "custom_header:x-goog-api-key",
  "api_hosts": ["generativelanguage.googleapis.com"]
}
```

Run `python3 ask_advisor.py gemini --test` from the repository root. This sends a short public prompt and may incur charges. A successful check returns JSON with `ok`, `latency_ms` and `message`.

For HTTP 401 or 403, verify the host, header placement and permissions. If the credential needs replacement, repeat registration with `"reconnect": true`. Keep redirects blocked.

On HTTP 429 or 503 the helper tries the remaining configured Gemini models in order. Set `--no-fallback` to restrict the call to the default or `--model MODEL` to pin one available model. Each attempt can use quota.

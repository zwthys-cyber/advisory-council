# DeepSeek

Register `custom.deepseek` through the Muse secure credential form using `credentials.request_api_access`. Keep the key out of chat, files, shell arguments and logs.

```json
{
  "provider": "deepseek",
  "auth_scheme": "api_key",
  "placement": "bearer_header",
  "api_hosts": ["api.deepseek.com"]
}
```

Run `python3 ask_advisor.py deepseek --test` from the repository root. This sends a short public prompt and may incur charges. A successful check returns JSON with `ok`, `latency_ms` and `message`.

For HTTP 401 or 403, verify the host, header placement and permissions. If the credential needs replacement, repeat registration with `"reconnect": true`. Keep redirects blocked.

Use `python3 ask_advisor.py deepseek --balance` privately. HTTP 402 can indicate insufficient credit. Never publish the returned account data or authorize a top-up automatically.

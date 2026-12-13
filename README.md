# pion-auth

Pure-Pion OAuth 2.0, RFC 7636 PKCE, and RFC 8628 Device Authorization Grant library (`v0.1.0`, MIT).

`pion-auth` provides a zero-private-dependency protocol layer with an injectable HTTP transport (`HttpFn`), plus an out-of-the-box HTTP/1.1 + native TLS client (`http_request`) and local loopback OAuth callback listener (`listen_loopback` / `wait_callback`).

## Modules

- `types.pion` — `DeviceGrant`, `DevicePoll`, `TokenSet`, `RenewError`, `form_encode`, `resolve_url`, `safe_oauth_error_code`, `token_is_due`
- `pkce.pion` — `PkceChallenge`, `generate_pkce`, `pkce_s256`, `parse_oauth_callback`, `jwt_payload_json`
- `opencode.pion` — OpenCode Console / Go device authorization grant, token refresh, and account lookup
- `kimi.pion` — Kimi Code device authorization grant, token refresh, and ASCII device headers
- `copilot.pion` — GitHub Copilot device authorization grant and Copilot API session token exchange
- `codex.pion` — OpenAI Codex / ChatGPT PKCE authorization URL, code exchange, token refresh, and CLI `auth.json` parser
- `http.pion` — `http_request` over `std/dial`, `std/tls`, `std/net`, and `http1`
- `loopback.pion` — `LoopbackServer`, `listen_loopback`, `wait_callback` for `127.0.0.1` OAuth redirect callbacks

## Usage

Add `pion_auth` to your `pion.toml`:

```toml
[dependencies]
pion_auth = { git = "https://github.com/AFK-surf/pion-auth.git", tag = "v0.1.0", subdir = "packages/pion_auth" }
```

## Development & Verification

```sh
sh scripts/check.sh
```

This runs formatting (`pionc fmt --check`), repository hygiene (`scripts/check-hygiene.py`), locked type-checking, and both debug and release test suites using the compiler pinned in `TOOLCHAIN`.

## License

MIT — see [LICENSE](LICENSE).

# pion-auth

Pure-Pion OAuth 2.0, RFC 7636 PKCE, and RFC 8628 Device Authorization Grant library (`v0.2.1`, MIT).

`pion-auth` is split into two packages:

- **`packages/pion_auth_core`** — zero-dependency pure protocol core (no `{ std = true }`, no external packages, no TLS or socket links) with injectable HTTP transport (`HttpFn`). Suitable for embedded runtimes and hosts that supply their own HTTP/TLS transport.
- **`packages/pion_auth`** — full client wrapper re-exporting all `pion_auth_core` APIs plus OS CSPRNG PKCE (`generate_pkce`), `json::Json` JWT decoding (`jwt_payload_json`), an out-of-the-box HTTP/1.1 + pure Pion TLS 1.3 client (`http_request`, no OpenSSL, works in fully static musl binaries), and a local loopback OAuth callback listener (`listen_loopback` / `wait_callback`).

## Packages & Modules

### `packages/pion_auth_core` (zero dependencies)

- `mini_json.pion` — minimal RFC 8259 JSON parser
- `sha256_b64.pion` — minimal FIPS 180-4 SHA-256 and RFC 4648 Base64URL codec
- `types.pion` — `DeviceGrant`, `DevicePoll`, `TokenSet`, `RenewError`, `form_encode`, `resolve_url`, `safe_oauth_error_code`, `token_is_due`
- `pkce.pion` — `PkceChallenge`, `pkce_s256`, `pkce_from_random_bytes`, `parse_oauth_callback`, `jwt_payload_bytes`, `jwt_payload_get_str`, `jwt_payload_get_i64`, `jwt_exp_ms`, `extract_chatgpt_account_id`
- `opencode.pion` — OpenCode Console / Go device authorization grant, token refresh, and account lookup
- `kimi.pion` — Kimi Code device authorization grant, token refresh, and ASCII device headers
- `copilot.pion` — GitHub Copilot device authorization grant and Copilot API session token exchange
- `codex.pion` — OpenAI Codex / ChatGPT PKCE authorization URL, code exchange, token refresh, and CLI `auth.json` parser

### `packages/pion_auth` (full client + v0.1.0 compatible facade)

- `reexport.pion` — `pub use` re-exports of `pion_auth_core`, plus `generate_pkce` and `jwt_payload_json`
- `http.pion` — `http_request` over `std/dial`, `std/net`, `http1`, and the TLS transport below
- `tls13.pion` — pure Pion TLS 1.3 client transport (`tls13` + Mozilla `webpki_roots`): one overall deadline for every wait, OS CSPRNG key shares, `close_notify` on close. Server certificates are verified against the embedded Mozilla roots; set `SSL_CERT_FILE` to a PEM bundle to trust additional CAs (for example a corporate proxy CA) on top of them
- `loopback.pion` — `LoopbackServer`, `listen_loopback`, `wait_callback` for `127.0.0.1` OAuth redirect callbacks

## Usage

For hosts providing their own HTTP transport (zero external dependencies):

```toml
[dependencies]
pion_auth_core = { git = "https://github.com/AFK-surf/pion-auth.git", tag = "v0.2.1", subdir = "packages/pion_auth_core" }
```

For full HTTP/TLS + loopback callback + CSPRNG PKCE:

```toml
[dependencies]
pion_auth = { git = "https://github.com/AFK-surf/pion-auth.git", tag = "v0.2.1", subdir = "packages/pion_auth" }
```

## Development & Verification

```sh
sh scripts/check.sh
```

This runs formatting (`pionc fmt --check`), repository hygiene (`scripts/check-hygiene.py`), locked type-checking, and both debug and release test suites using the compiler pinned in `TOOLCHAIN`.

## License

MIT — see [LICENSE](LICENSE).

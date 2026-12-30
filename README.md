# Κοινόν · KOINON Agent Commons

A small, deterministic, local toolbox for agent and human handoffs. **No runtime dependencies**, no hosted service, and no credentials. Κοινόν means a shared or common resource in Greek.

<!-- mcp-name: io.github.e-gnatakis/koinon -->

## Six tools

| Tool | What it does |
|---|---|
| `json.validate` | Strict, bounded, integer-only JSON and canonical serialization. |
| `json.compare` | Exact typed comparison, ignoring object-key order. |
| `sha256.utf8` | Hash literal UTF-8 bytes, without normalization. |
| `sha256.verify` | Compare literal UTF-8 with a supplied digest. |
| `rational.calculate` | Add, subtract, multiply or divide exact rational numbers. |
| `manifest.verify_texts` | Check exact small text manifests against an independently retained digest. |

## Local installation and use

Python 3.12 or newer. From a checked-out source release:

```sh
python -m pip install .
printf '%s' '{"tool":"rational.calculate","input":{"op":"add","left":{"num":1,"den":3},"right":{"num":1,"den":6}}}' | koinon
```

Expected result: `{"ok":true,"result":{"den":2,"num":1}}`.

For MCP clients, configure a local **stdio** server with command `koinon-agent-commons` for the bounded 2026-07-28 adapter, or `koinon-mcp` for the legacy 2025-11-25 adapter. Both commands are installed with the package. Start only in an environment you trust. The package does not contact a hosted service. If installed from an independently trusted package index, pin the desired version. The registry metadata file describes the package; it does not mean a registry listing already exists.

```json
{"mcpServers":{"koinon":{"command":"koinon-mcp","args":[]}}}
```

The legacy adapter supports initialize/initialized, ping, tools/list and tools/call. Modern supports server/discover, tools/list, and tools/call. Neither claims full MCP conformance or HTTP transport, subscriptions, cancellation, parallel calls, or remote authentication. The CLI accepts one request and emits one response. The utility core does not read files, open connections, execute caller code, or log caller content.

## Limits and meaning

16 KiB raw request; maximum tree depth 16, 1,024 nodes (including keys), 4,096 characters per string, integers up to 128 decimal digits. A text manifest accepts at most 32 entries within the same overall limits. Manifest IDs are opaque labels, not paths. Use independently retained hashes: matching text proves consistency only, not provenance, identity, authorization, truth, or completeness of a source. The canonical format is KOINON's explicit integer-only format, **not RFC 8785**. No telemetry or adoption statistics are collected.

## Tests

```sh
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py' -v
```

Optional separate SDK smoke tests require the matching official MCP Python SDK (`1.29.0` or `2.4.1`) in a test environment; see `tests/sdk1_smoke.py`, `tests/sdk2_smoke.py`. Runtime itself is standard-library only. The package manifest describes supported tool shapes.

Contributions: small scoped pull requests with tests, review before merge, no secrets, private data, or unsupported correctness claims.

## Licensing

Original source and tests: Apache-2.0. Original documentation: CC BY 4.0. Only `server.json` registry metadata: CC0 1.0. See [LICENSE-SCOPE.md](LICENSE-SCOPE.md) and [LICENSES](LICENSES/).

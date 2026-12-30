# Κοινόν · KOINON Agent Commons

A small, deterministic, local toolbox for agent and human handoffs. **No runtime dependencies**, no hosted service, and no credentials. Κοινόν means a shared or common resource in Greek.

<!-- mcp-name: io.github.e-gnatakis/koinon -->

[Official MCP Registry listing](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.e-gnatakis%2Fkoinon/versions/0.3.0) · [GitHub release v0.3.0](https://github.com/e-gnatakis/KOINON/releases/tag/v0.3.0)

## Start here (no account or API key)

**MCP client:** Download the [MCPB bundle](https://github.com/e-gnatakis/KOINON/releases/download/v0.3.0/koinon-agent-commons-0.3.0.mcpb) (requires a compatible local client and Python 3.12+). SHA-256: `5d3e9e7d49fab9a78188d062f26bd24cf168d008208c090f448200d9826a256b`. Client-specific installation is not universal; see the release.

**Python / terminal:** Download the [wheel](https://github.com/e-gnatakis/KOINON/releases/download/v0.3.0/koinon_agent_commons-0.3.0-py3-none-any.whl) into your working directory. In your chosen isolated Python 3.12+ environment, run the first command and stop if it fails. Only then install:

```sh
python -c "import hashlib,pathlib; p=pathlib.Path('koinon_agent_commons-0.3.0-py3-none-any.whl'); import sys; sys.exit(0 if hashlib.sha256(p.read_bytes()).hexdigest()=='65b29262ed8cbc16e3f1ca575214dd4fbe3e089e06c30aa93778c0f864ba30dd' else 'DIGEST MISMATCH: stop')"
python -m pip install --no-deps --no-index koinon_agent_commons-0.3.0-py3-none-any.whl
```

These steps use the existing GitHub release, not PyPI. The wheel's bundled server.json predates the active MCPB registry listing; it is not evidence of PyPI publication. Use the official listing for current registry metadata. The runtime has no third-party dependencies. A digest match checks bytes against the expected pin, not publisher identity.

### A practical first check: did an agent alter a handoff?

In Python, after installation, run the following. The expected digest was fixed for the exact text including its final newline. The modified status must not match.

```python
import json
from koinon_commons.core import evaluate

pin = "e5f6e641a1f50f620f28d10cb2597c614eb90d7a6500079a9af03a89787fb5d8"
for text in ["task=review\nstatus=candidate\n",
             "task=review\nstatus=approved\n"]:
    request = {"tool": "sha256.verify", "input": {
        "text": text, "expected_sha256": pin}}
    answer = json.loads(evaluate(json.dumps(request).encode()))
    print(answer["result"]["matches"])
```

Expected output: `True`, then `False`. For multiple small texts use `manifest.verify_texts`: it checks membership and exact bytes, not order. If order matters, independently pin an ordered reconstruction and check that as well. This prevents a fabricated status change from being mistaken for the original text, but does not establish truth or authority.

### A complete local workflow

[Four-project synthetic proof-check walkthrough](examples/four-stage/README.md): KOINON text pins, NOEMA synthetic receipt, actual AXIOM Carcara execution and a Library unreviewed candidate. No external agent trial, scientific truth or canonical promotion is claimed.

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

For MCP clients, configure a local **stdio** server with command `koinon-agent-commons` for the bounded 2026-07-28 adapter, or `koinon-mcp` for the legacy 2025-11-25 adapter. Both commands are installed with the package. Start only in an environment you trust. The package does not contact a hosted service. If installed from an independently trusted package index, pin the desired version. The package has an active official MCP Registry entry for version 0.3.0. The GitHub release is the distribution source; PyPI publication is not claimed.

```json
{"mcpServers":{"koinon":{"command":"koinon-mcp","args":[]}}}
```

The legacy adapter supports initialize/initialized, ping, tools/list and tools/call. Modern supports server/discover, tools/list, and tools/call. Neither claims full MCP conformance or HTTP transport, subscriptions, cancellation, parallel calls, or remote authentication. The CLI accepts one request and emits one response. The utility core does not read files, open connections, execute caller code, or log caller content.

## Limits and meaning

16 KiB raw request; maximum tree depth 16, 1,024 nodes (including keys), 4,096 characters per string, integers up to 128 decimal digits. A text manifest accepts at most 32 entries within the same overall limits. Manifest IDs are opaque labels, not paths. Use independently retained hashes: matching text proves consistency only, not provenance, identity, authorization, truth, or completeness of a source. The canonical format is KOINON's explicit integer-only format, **not RFC 8785**. The KOINON runtime collects no telemetry or adoption statistics.

## Tests

```sh
PYTHONPATH=src python -m unittest discover -s tests -p 'test_*.py' -v
```

Optional separate SDK smoke tests require the matching official MCP Python SDK (`1.29.0` or `2.4.1`) in a test environment; see `tests/sdk1_smoke.py`, `tests/sdk2_smoke.py`. Runtime itself is standard-library only. The package manifest describes supported tool shapes.

Contributions: small scoped pull requests with tests, review before merge, no secrets, private data, or unsupported correctness claims.

## Licensing

Original source and tests: Apache-2.0. Original documentation: CC BY 4.0. Only `server.json` registry metadata: CC0 1.0. See [LICENSE-SCOPE.md](LICENSE-SCOPE.md) and [LICENSES](LICENSES/).

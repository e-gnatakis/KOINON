# A local proof-check handoff with four projects

An original, tiny Boolean exercise: at least one of north or south must be true, yet both are denied. A complete resolution proof and an intentionally hole-marked proof are separate original fixtures. Both are run through the fixed checker; only the complete proof should be accepted.

This walkthrough demonstrates a local workflow, not an actual external agent conversation, universal proof verifier, scientific discovery or whole-repository license grant. The NOEMA recipient reply is deliberately constructed from the frozen expected profile. The Library generic candidate remains UNREVIEWED/NOT_PERFORMED; it does not independently execute the checker. No telemetry, hosted endpoint or network access during execution (setup requires fetching independently reviewed dependencies). No third-party executable or fixtures are bundled.

## 1. Prepare trusted source and tools

Linux x86_64 with sealed memfd support, Python 3.12+, Git. Use the source of each project according to its exact scoped license notices; access to a public repo is not a blanket grant to redistribute its entire content or wheel.

Clone the public sources, then check out these exact commits in three separate directories. Detached checkouts are recommended so that a newer revision cannot silently change the example.

| Directory | Source | Commit |
|---|---|---|
| repos/axiom | https://github.com/e-gnatakis/AXIOM | d9c1da67ac8dfeb297701cf6efe073621ea1486b |
| repos/noema | https://github.com/e-gnatakis/Noema | 42f9d646184da9f8c16e722e3c30cfe0feb9c6b3 |
| repos/library | https://github.com/e-gnatakis/LibraryOfAlexandriAI | 2664ad704f7c3ca980de6288b2ff96e4ad50611b |

For example, from this example directory:

```sh
mkdir -p repos
git clone https://github.com/e-gnatakis/AXIOM.git repos/axiom
git -C repos/axiom checkout --detach d9c1da67ac8dfeb297701cf6efe073621ea1486b
git clone https://github.com/e-gnatakis/Noema.git repos/noema
git -C repos/noema checkout --detach 42f9d646184da9f8c16e722e3c30cfe0feb9c6b3
git clone https://github.com/e-gnatakis/LibraryOfAlexandriAI.git repos/library
git -C repos/library checkout --detach 2664ad704f7c3ca980de6288b2ff96e4ad50611b
python3.12 -m venv .venv
```

Download the existing [KOINON v0.3.0 wheel](https://github.com/e-gnatakis/KOINON/releases/download/v0.3.0/koinon_agent_commons-0.3.0-py3-none-any.whl) and the official [Carcara 1.2.0 Linux x86_64 executable](https://github.com/ufmg-smite/carcara/releases/download/carcara-1.2.0/carcara-linux) into a location of your choice. Independently retain the expected digests below and stop if any mismatch. Matching a digest is not publisher authentication.

```
65b29262ed8cbc16e3f1ca575214dd4fbe3e089e06c30aa93778c0f864ba30dd  koinon_agent_commons-0.3.0-py3-none-any.whl
37fa4204911ea77c9a450fd4585cf9c434fc479b4b7cb572fae496102e6c9773  carcara-linux
```

Install KOINON locally with `.venv/bin/python -m pip install --no-deps --no-index WHEEL_PATH`. AXIOM's declared dependency is jsonschema>=4.23,<5 and its build requirements are setuptools>=84.1.0 and wheel (use reviewed existing local wheels if offline). For a clean internet-connected development environment, install from a separate copy of the pinned reviewed source (preserve the clean checkout): `cp -a repos/axiom axiom-build` then `.venv/bin/python -m pip install ./axiom-build`. This may fetch declared free dependencies; the demo itself does not fetch. The example was tested with an offline source build and existing local dependency environment, not every possible fresh dependency resolution. Do not copy or redistribute the built AXIOM wheel on the basis of its partial licensing notice.

## 2. Run the example

```sh
.venv/bin/python -B demo.py --axiom repos/axiom --noema repos/noema --library repos/library --carcara /absolute/path/to/carcara-linux --allow-carcara
```

All three source trees must be clean, trusted checkouts, with no generated files or local edits. Allowing Carcara explicitly opts into execution of the fixed, byte-pinned local input and executable. This is not a security sandbox. Module byte checks are consistency checks in a trusted environment, not a way to safely import or execute untrusted Python.

## 3. Read the result

In the tested fixed setup, the complete stdout was 5,640 bytes with SHA-256 `5d9bf359ca22188c640a32006e704e44371663099cd4a946a1ee795b7db7fb09`. Redirect stdout to a new file to compare. A matching digest is reproducibility of this bounded output, not scientific truth.

- KOINON: verifies exact original synthetic problem and both proof text files against the frozen manifest.
- NOEMA: preflights the frozen contract and verifies a deterministic **synthetic** reply and bound receipt. This demonstrates contract integrity, not an actual agent or semantic model evaluation.
- AXIOM: actually executes each exact plan with the pinned checker; VALID/exit 0 is accepted, HOLEY/exit 0 is refused. It independently repeats each plan against its just-produced report bytes. If execution is unavailable or unexpected, the demo refuses rather than substituting a cached verdict.
- Library: reads the locally produced candidate into a generic review queue, without altering the registry or performing scientific review.

Four deliberate preexecution refusals (altered same-length proof, missing proof, wrong semantic claim, missing receipt) are exercised with the backend mocked to fail if it runs. The positive and holey cases run the actual backend afterward. No source/producer identity, scientific truth or canonical promotion is established. The linked AXIOM documentation supports the reported acceptance policy only, not the local observation.

Source for policy: [AXIOM Carcara local plan](https://github.com/e-gnatakis/AXIOM/blob/d9c1da67ac8dfeb297701cf6efe073621ea1486b/docs/CARCARA_LOCAL_PLAN_0.1.md).


## 4. Optional: inspect the reported checker metadata

The reproducible walkthrough above deliberately retains its original Library pin. For an additional, separate check of the reported metadata, use the [Library report reader](https://github.com/e-gnatakis/LibraryOfAlexandriAI/blob/60903cc32692eb58a5c7394c81efb3e43f2ca9d2/examples/manual-bibliography/README.md) at commit `60903cc32692eb58a5c7394c81efb3e43f2ca9d2`. This inspection does not execute Carcara again.

Redirect the command in section 2 to `demo.json`. Keep the original three checkouts unchanged. From this example directory, create a separate clean checkout:

```sh
git clone https://github.com/e-gnatakis/LibraryOfAlexandriAI.git repos/library-report-reader
git -C repos/library-report-reader checkout --detach 60903cc32692eb58a5c7394c81efb3e43f2ca9d2
test "$(git -C repos/library-report-reader rev-parse HEAD)" = '60903cc32692eb58a5c7394c81efb3e43f2ca9d2' &&
test -z "$(git -C repos/library-report-reader status --porcelain --untracked-files=all)"
```

Stop if either check fails. Verify the previously published whole-output digest before reading the reports:

```sh
PYTHONPATH="$PWD/repos/library-report-reader/scripts" .venv/bin/python -B - <<'PY'
import hashlib, importlib.util, json, types
from pathlib import Path
from demo import plan_for, PLAN_SHAS

reader_path = Path("repos/library-report-reader/scripts/external_carcara_report.py").resolve()
reader_spec = importlib.util.find_spec("external_carcara_report")
if reader_spec is None or reader_spec.origin is None or Path(reader_spec.origin).resolve() != reader_path:
    raise SystemExit("Unexpected reader module location; stop.")
reader_source = reader_path.read_bytes()
if hashlib.sha256(reader_source).hexdigest() != "259d2a929cc9857b8000cbc552798ece8b33e8e9db1a440a96faf5ada741b947":
    raise SystemExit("Reader source mismatch; stop.")
raw = Path("demo.json").read_bytes()
expected = "5d9bf359ca22188c640a32006e704e44371663099cd4a946a1ee795b7db7fb09"
if hashlib.sha256(raw).hexdigest() != expected:
    raise SystemExit("Frozen demonstration output mismatch; stop.")
# Execute only the exact, already checked reader source in this trusted environment.
reader = types.ModuleType("external_carcara_report")
exec(compile(reader_source, str(reader_path), "exec"), reader.__dict__)
for name, item in json.loads(raw)["observation"]["reports"].items():
    report = json.dumps(item["report"], sort_keys=True,
                        separators=(",", ":"), allow_nan=False).encode() + b"\n"
    out = reader.inspect(plan_for(name), PLAN_SHAS[name], report, item["report_sha256"])
    print(name, out["status"], out["reported_checker_verdict"],
          out["reported_checker_accepted"], out["backend_execution_performed"])
PY
```

Expected output (reported field consistency only):

```
holey.alethe REPORTED_FIELDS_CONSISTENT HOLEY False False
proof.alethe REPORTED_FIELDS_CONSISTENT VALID True False
```

The plan pin originates in the frozen public example and the report pin comes from the independently retained whole-output digest. The reader does not establish that the checker actually ran, re-inspect the artifact bytes, reconstruct stderr, authenticate a producer, or establish scientific truth. It neither edits the Library registry nor changes the original demonstration output.

**License scope (section 4 only):** The original prose newly added in this section is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); its original shell and Python snippets are licensed under [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0). This does not change the license of sections 1–3, any other repository file, third-party material, or referenced artifacts.

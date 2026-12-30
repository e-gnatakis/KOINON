#!/usr/bin/env python3
"""Local synthetic four-stage walkthrough. No network, no actual recipient agent trial."""
import argparse, hashlib, json, subprocess, sys, tempfile
from pathlib import Path
from unittest.mock import patch
from koinon_commons import core as k
from axiom import carcara_plan as cp
from axiom import carcara_adapter as ca

D=Path(__file__).resolve().parent
AXIOM_COMMIT="d9c1da67ac8dfeb297701cf6efe073621ea1486b"
NOEMA_COMMIT="42f9d646184da9f8c16e722e3c30cfe0feb9c6b3"
LIBRARY_COMMIT="2664ad704f7c3ca980de6288b2ff96e4ad50611b"
DOC_URL=f"https://github.com/e-gnatakis/AXIOM/blob/{AXIOM_COMMIT}/docs/CARCARA_LOCAL_PLAN_0.1.md"
DOC_SHA="6ab22ed64a03dbc901d7374c70bad40e0b4eed7e67d83645cd98bc93d585d37e"
FIXTURES={"problem.smt2":(152,"8318e964009db696bfc3d70fd47f29c97022e88a9b44ed05686d3d60025b0810"),
          "proof.alethe":(311,"63de18352dd591f087227535d41199610da1f21872b8ed6d149b08a51d6157cf"),
          "holey.alethe":(127,"d2b3f56d5198a5b86a6b613a362b0a496b424b0597416682d90d9898e49b37a5")}
BINARY_SHA="37fa4204911ea77c9a450fd4585cf9c434fc479b4b7cb572fae496102e6c9773"
# Frozen values obtained from these original, reviewed synthetic definitions, not received data.
MANIFEST_SHA="c91c5a69efd062fff9b4227dc5de8b43091acee4746501c808fc0e0b882e17f0"
CONTRACT_SHA="aac0ef80e0dfcc860b304838e47022f95fd519481c0478c850f354fe0a846ad3"
PLAN_SHAS={"proof.alethe":"e892efb9238dedc31f35e60ece1189c1b29e5d93bbea9098f1df0a32c352e316","holey.alethe":"246306faede91a0ec7bd90a76deab65c4591dc1c8da86c8403b90e06ab5662ab"}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(cond,msg):
    if not cond: raise ValueError(msg)
def dump(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(",",":")).encode()
def check_module(mod,pin):
    need(sha(Path(mod.__file__).read_bytes())==pin,"unexpected module bytes")
def exact_checkout(root,commit):
    need(root.is_dir() and not root.is_symlink(),"trusted checkout directory required")
    frozen=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    changes=subprocess.check_output(["git","-C",str(root),"status","--porcelain","--untracked-files=all"],text=True)
    need(frozen==commit and not changes,"expected clean pinned checkout")

def plan_for(name):
    verdict="VALID" if name=="proof.alethe" else "HOLEY"
    return cp.encoded({"format":cp.PLAN,"plan_id":"synthetic-north-south-"+verdict.lower(),
       "method":cp.METHOD,"expected_verdict":verdict,
       "artifacts":{"executable":{"path":"carcara","sha256":BINARY_SHA},
                    "problem":{"path":"problem.smt2","sha256":FIXTURES["problem.smt2"][1]},
                    "proof":{"path":name,"sha256":FIXTURES[name][1]}}})+b"\n"

def definitions(q):
    manifest=k.canonical({"profile":"KOINON-TEXT-MANIFEST/0.1",
       "files":[{"id":name,"bytes":n,"sha256":s} for name,(n,s) in FIXTURES.items()]})
    claims=[]
    for i,pred,pol in [(1,"valid-only-checker-acceptance","affirm"),(2,"holey-is-complete-proof","deny")]:
        claims.append({"id":f"c{i}","actor":"axiom-docs","mode":"reported","certainty":"certain",
          "subject":"carcara-local-profile","scope":{"dimension":"checker-policy","target":"local-synthetic-fixtures"},
          "predicate":pred,"polarity":pol,"evidence":[DOC_URL]})
    contract=dump({"profile":q.PROFILE,"task_id":"synthetic-north-south-01",
       "expected_projection":{"decision":"REPLAY_SYNTHETIC_PROOFS","merge_authorized":False,
         "scientific_truth_established":False,"pins":{"manifest_sha256":sha(manifest),"axiom_commit":AXIOM_COMMIT,
          "policy_doc_sha256":DOC_SHA,"fixture_sha256":{n:s for n,(_,s) in FIXTURES.items()},
          "plan_sha256":{n:sha(plan_for(n)) for n in PLAN_SHAS}},"claims":claims}})
    return manifest,contract

def load_modules(args):
    check_module(k,"427d6ecde254670702ce51fe35daac5774625d030748eadf8c37af7b534cbfbd")
    check_module(cp,"4e168534c07b6bdffd6ba0fab62b9aefd90169fa247bfb5961d352b9332e02c8")
    check_module(ca,"0e786b73d2b8869fc51771023e4305be55f36796f0ad111721d1a419ce3a344e")
    exact_checkout(args.axiom,AXIOM_COMMIT);exact_checkout(args.noema,NOEMA_COMMIT);exact_checkout(args.library,LIBRARY_COMMIT)
    need(sha((args.axiom/"docs/CARCARA_LOCAL_PLAN_0.1.md").read_bytes())==DOC_SHA,"policy source bytes differ")
    need(sha((args.noema/"experiments/recipient-projection-gate-01/query_reference_policy.py").read_bytes())=="4783fb8d19b07c8fafb725feadaaea765262d3e453c2941a7991a4bdf9e17564","NOEMA source bytes differ")
    need(sha((args.library/"scripts/candidate_intake.py").read_bytes())=="7d897cf3143e04807a7c0314ef24747c21be5128f4e615b3b31388d34abf2ede","Library source bytes differ")
    sys.path[:0]=[str(args.noema/"experiments/recipient-projection-gate-01"),str(args.library/"scripts")]
    import query_reference_policy as q
    import candidate_intake as intake
    check_module(q,"4783fb8d19b07c8fafb725feadaaea765262d3e453c2941a7991a4bdf9e17564")
    return q,intake

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--axiom",required=True,type=Path);p.add_argument("--noema",required=True,type=Path);p.add_argument("--library",required=True,type=Path)
    p.add_argument("--carcara",required=True,type=Path);p.add_argument("--allow-carcara",action="store_true")
    args=p.parse_args()
    need(args.allow_carcara,"explicit execution opt-in required")
    q,intake=load_modules(args)
    manifest,contract=definitions(q)
    need(sha(manifest)==MANIFEST_SHA and sha(contract)==CONTRACT_SHA,"frozen definition mismatch")
    need(all(sha(plan_for(n))==s for n,s in PLAN_SHAS.items()),"frozen plan mismatch")
    # Exact UTF-8 bytes, not universal-newline translation.
    obs=[]
    for n,(expected_size,_) in FIXTURES.items():
        with (D/n).open("rb") as f:raw=f.read(expected_size+1)
        need(len(raw)==expected_size,"fixture size differs")
        obs.append({"id":n,"text":raw.decode("utf-8")})
    def manifest_gate(rows):
        result=json.loads(k.evaluate(k.canonical({"tool":"manifest.verify_texts","input":{
          "manifest_text":manifest.decode(),"expected_manifest_sha256":MANIFEST_SHA,"observed":rows}})))
        need(result.get("ok") is True and result["result"]["matches"] is True,"KOINON manifest refused")
        return result["result"]
    verified=manifest_gate(obs)
    # A deliberately constructed fixture, not an actual response from an external agent.
    response=dump({"request":{"task_id":"synthetic-north-south-01","contract_sha256":CONTRACT_SHA},
                   "projection":json.loads(contract)["expected_projection"]})
    need(q.preflight(contract,CONTRACT_SHA)["valid"],"NOEMA contract refused")
    receipt=q.make_receipt(response,contract,CONTRACT_SHA)
    def receipt_gate(reply,received):
        check=q.verify_receipt(received,reply,contract,CONTRACT_SHA)
        need(check is not None and check==received,"NOEMA receipt refused")
    def prepare(rows,reply,received):
        manifest_gate(rows);receipt_gate(reply,received)
    def run_checks(rows,reply,received):
        prepare(rows,reply,received)
        # Copy only after verified two gates. The checker validates independent fixture and executable pins again.
        reports={}
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            need(args.carcara.is_file() and not args.carcara.is_symlink(),"expected reviewed local binary")
            # Bounded executable copy, no arbitrary path from received data.
            with args.carcara.open("rb") as f:raw=f.read(ca.EXECUTABLE_SIZE+1)
            need(len(raw)==ca.EXECUTABLE_SIZE and sha(raw)==BINARY_SHA,"unexpected checker bytes")
            (root/"carcara").write_bytes(raw)
            for row in rows:(root/row["id"]).write_bytes(row["text"].encode())
            for n in PLAN_SHAS:
                r=cp.execute(plan_for(n),PLAN_SHAS[n],root,allow_carcara=True)
                out=json.loads(r);want="VALID" if n=="proof.alethe" else "HOLEY"
                need((out["checker_verdict"],out["checker_accepted"],out["expectation_matched"],out["returncode"])==(want,want=="VALID",True,0),"unexpected checker result; no promotion")
                need(cp.execute(plan_for(n),PLAN_SHAS[n],root,allow_carcara=True,report_raw=r,report_sha256=sha(r))==r,"report replay differed")
                reports[n]={"report":out,"report_sha256":sha(r)}
        return reports
    bad=json.loads(response);bad["projection"]["claims"][1]["polarity"]="affirm"
    controls={}
    with patch.object(cp,"execute",side_effect=AssertionError("checker must not execute for refused handoff")):
        for name,rows,reply,received in [
          ("changed-proof",[obs[0],{**obs[1],"text":obs[1]["text"].replace("north","south",1)},obs[2]],response,receipt),
          ("missing-proof",obs[:1]+obs[2:],response,receipt),
          ("wrong-claim",obs,dump(bad),receipt),("missing-receipt",obs,response,None)]:
            try:run_checks(rows,reply,received)
            except ValueError as ex:
                expected="KOINON manifest refused" if name in ("changed-proof","missing-proof") else "NOEMA receipt refused"
                need(str(ex)==expected,"unexpected refusal stage")
                controls[name]=str(ex)
            else:raise ValueError("unexpected accepted negative control")
    reports=run_checks(obs,response,receipt)
    result={"scope":"original synthetic Boolean contradiction only","manifest_sha256":MANIFEST_SHA,
          "contract_sha256":CONTRACT_SHA,"synthetic_response_receipt_sha256":sha(receipt),
          "reports":reports,"preexecution_refusals":controls,"scientific_truth_established":False}
    raw_observation=dump(result)
    candidate={"format":"LIBRARY-CANDIDATE/0.1","id":"synthetic-north-south-local-check-01","status":"candidate",
     "profile":"generic","title":"Synthetic Boolean proof-check demonstration",
     "claim":"On these exact local synthetic inputs the checker returned VALID for the supplied complete proof and HOLEY for the incomplete proof, both exit 0; only VALID passed the AXIOM acceptance gate.",
     "scope":"Two locally authored Boolean proof fixtures and pinned fixed Carcara executable; this is a demonstration, not a scientific discovery or generalized soundness claim.",
     "claim_origin":"other","limitations":["Synthetic recipient response, no independent agent trial.","Library intake does not execute or review the checker report.","The linked document describes the policy, not the present local execution."],
     "provenance":"Local observation SHA-256 "+sha(raw_observation)+"; no public URL for local output.",
     "evidence":[{"id":"ev-synthetic-north-south-policy","type":"research_artifact","url":DOC_URL,
      "supports":"Documented acceptance policy only, not the local observation.","locator":"Carcara local profile 0.1",
      "artifact_sha256":DOC_SHA,"license_declared":"Original prose CC BY 4.0; original code Apache-2.0, scoped grant only",
      "license_source_url":f"https://github.com/e-gnatakis/AXIOM/blob/{AXIOM_COMMIT}/LICENSE-SCOPE-CARCARA-0.1.md"}],
     "evidence_ids":["ev-synthetic-north-south-policy"],"proposed_difference_ppm":None}
    queue=intake.queue([intake.encode(candidate)])
    row=queue["rows"][0]
    need(row["review_status"]=="UNREVIEWED" and row["calculation"]=={"state":"NOT_PERFORMED"} and not queue["registry_mutated"] and not queue["scientific_truth_established"],"unexpected Library intake status")
    print(json.dumps({"format":"KOINON-SYNTHETIC-FOUR-STAGE-DEMO/0.1","synthetic_recipient":True,
      "koinon":verified,"observation":result,"observation_sha256":sha(raw_observation),"library_candidate":candidate,
      "library_queue_sha256":sha(intake.encode(queue)),"library_review_status":row["review_status"],
      "library_calculation":row["calculation"],"canonical_promotion_authorized":False},indent=2,sort_keys=True))
if __name__=="__main__":
    try:main()
    except (ValueError,OSError,subprocess.CalledProcessError) as e:
        print("Demo refused: "+str(e),file=sys.stderr);raise SystemExit(2)

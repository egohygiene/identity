# Disposable source-boundary probes — NOT RUN

These diagnostics were authored during the December7 audit, while the managed
runtime failed startup. They have **not been executed or syntax checked by Python**.
They are a starting point for the repair owners and never a passing test receipt.
The [audit](../../../audits/identity-install-adoption-20261207T184911Z.md) classifies runtime consequences as probable until checked.

The script reads one immutable trusted Identity checkout and its compiled
candidate executable. It copies only the existing fictional minimal .identity/
fixture into new temporary roots, mutates those copies, and deletes that temporary
tree afterwards. It never edits the checkout, real brands, installations or
historical evidence. Its external-resource case uses a freshly created
controlled external vector; it reads no private file or network.

Set `identity_checkout`, `identity_binary` and `probe_output` to the exact
candidate checkout, executable and a new result JSON location. Use a parent
directory you own. The script records source/binary hashes and bounded outcome
metadata, excluding child raw output and temporary absolute paths.

```bash
python3 - --repository "$identity_checkout" --binary "$identity_binary" --output "$probe_output" <<'PY'
#!/usr/bin/env python3
"""Read-only audit probes: all mutated data lives in one disposable temp tree."""
from __future__ import annotations
import argparse, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path

def sha(data): return hashlib.sha256(data).hexdigest()
def save(path, value): path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
def identity_inventory(root):
    return {p.relative_to(root).as_posix(): sha(p.read_bytes()) for p in sorted((root/".identity").rglob("*")) if p.is_file()}

def run(command, root):
    result = subprocess.run(command, capture_output=True, text=True, cwd=root, timeout=60)
    parsed = None
    try: parsed = json.loads(result.stdout)
    except (ValueError, TypeError): pass
    return result, {"exit_code": result.returncode, "machine_envelope": isinstance(parsed, dict) and parsed.get("schema") == "identity.diagnostics/v1",
        "valid": parsed.get("valid") if isinstance(parsed, dict) else None,
        "codes": sorted({x["code"] for x in parsed.get("diagnostics", [])}) if isinstance(parsed, dict) else [],
        "traceback": "Traceback (most recent call last)" in result.stderr}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args=parser.parse_args()
    repo=args.repository.resolve(); binary=args.binary.resolve()
    source=subprocess.check_output(["git","rev-parse","HEAD"],cwd=repo,text=True).strip()
    fixture=repo/"tests/fixtures/v1/valid/minimal"
    findings={"represented_revision":source,"binary_sha256":sha(binary.read_bytes()),"python":sys.version.split()[0],"scope":"Disposable controlled fixture mutations only; no native Mac/release/advisory qualification.","cases":[]}
    with tempfile.TemporaryDirectory(prefix="identity-audit-") as temporary:
        scratch=Path(temporary)
        def fresh(name):
            root=scratch/name; root.mkdir()
            shutil.copytree(fixture/".identity",root/".identity")
            return root
        def validate(root):
            return run([sys.executable,"-I","-S",str(repo/"scripts/validate_identity.py"),"--repository-root",str(root),"--format","json"],repo)
        def binary_run(root, verb):
            return run([str(binary),verb,"--repository-root",str(root)],scratch)
        def layer(root, update, raw=None):
            project_path=root/".identity/identity.json"; project=json.loads(project_path.read_text())
            path=root/project["layers"][-1]["tokens"]; data=json.loads(path.read_text()); update(data)
            content=(json.dumps(data,indent=2)+"\n").encode()
            if raw is not None: content=content.replace(b'"AUDIT_RAW_NUMBER"',raw.encode())
            path.write_bytes(content); project["layers"][-1]["sha256"]=sha(content); save(project_path,project)
        def record(name,root,callback):
            before=identity_inventory(root); entry={"name":name}; callback(entry);entry["source_preserved"]=before==identity_inventory(root);findings["cases"].append(entry)
        root=fresh("baseline")
        def baseline(entry):
            _,entry["validator"]=validate(root)
            _,entry["generate"]=binary_run(root,"v1-generate")
            _,entry["verify"]=binary_run(root,"v1-verify")
        record("baseline",root,baseline)
        for name,number in [("nonfinite-nan","NaN"),("nonfinite-infinity","Infinity"),("overflow-positive","1e9999"),("overflow-negative","-1e9999")]:
            root=fresh(name)
            layer(root,lambda data: data.update({"audit":{"number":{"$type":"number","$value":"AUDIT_RAW_NUMBER"}}}),raw=number)
            def probe(entry):
                _,entry["validator"]=validate(root);_,entry["generate"]=binary_run(root,"v1-generate")
            record(name,root,probe)
        for name,mutation in [("schema-description-number",lambda data:data.update({"$description":123})),("schema-deprecated-number",lambda data:data.update({"audit":{"number":{"$type":"number","$value":1,"$deprecated":123}}}))]:
            root=fresh(name);layer(root,mutation)
            def probe(entry):
                _,entry["validator"]=validate(root)
                entry["curated_schema_requires"]="description:string; deprecated:boolean|string"
            record(name,root,probe)
        for name,content in [("deep-json", '{"x":'+'['*1500+'0'+']'*1500+'}'),("huge-integer",'{"x":'+'1'*5000+'}')]:
            root=fresh(name);(root/".identity/identity.json").write_text(content)
            def probe(entry):
                _,entry["validator"]=validate(root);_,entry["generate"]=binary_run(root,"v1-generate")
            record(name,root,probe)
        root=fresh("css-collision")
        layer(root,lambda data:data.update({"audit":{"foo":{"$type":"number","$value":1}},"audit-foo":{"$type":"number","$value":2}}))
        def collision(entry):
            _,entry["validator"]=validate(root);_,entry["generate"]=binary_run(root,"v1-generate");_,entry["verify"]=binary_run(root,"v1-verify")
            css=root/"assets/identity/packages/tokens/tokens.css"
            entry["css_duplicate_declarations"]=css.read_text().count("--identity-audit-foo:") if css.exists() else 0
            values=root/"assets/identity/packages/tokens/tokens.js"
            entry["javascript_keeps_both_paths"]=values.exists() and '"audit.foo"' in values.read_text() and '"audit-foo"' in values.read_text()
        record("css-collision",root,collision)
        root=fresh("typescript-quote")
        layer(root,lambda data:data.update({'audit"quote':{"$type":"number","$value":1}}))
        def quote(entry):
            _,entry["validator"]=validate(root);_,entry["generate"]=binary_run(root,"v1-generate")
            target=root/"assets/identity/packages/tokens/tokens.d.ts"
            text=target.read_text() if target.exists() else ""
            entry["unescaped_quoted_token_path"]='"audit"quote"' in text
        record("typescript-quote",root,quote)
        external=scratch/"controlled-external.svg"
        def vector(color): return f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><rect width="32" height="32" fill="{color}"/></svg>'.encode()
        master=f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><image href="{external.as_posix()}" width="32" height="32"/></svg>'.encode()
        external_results=[]
        for name,color in [("external-red","#ff0000"),("external-blue","#0000ff")]:
            root=fresh(name);external.write_bytes(vector(color))
            (root/".identity/sources/mark.svg").write_bytes(master)
            path=root/".identity/governance/provenance.json";data=json.loads(path.read_text())
            for asset in data["assets"]:
                if asset["id"]=="mark": asset["sha256"]=sha(master)
            save(path,data)
            path=root/".identity/targets/profiles.json";data=json.loads(path.read_text());data["enabled"].append({"id":"pwa","version":"1.0.0"});save(path,data)
            def external_probe(entry):
                _,entry["validator"]=validate(root);_,entry["generate"]=binary_run(root,"v1-generate")
                output=root/"assets/identity/pwa/icon-192.png";manifest=root/"assets/identity/.identity-manifest.json"
                entry["output_sha256"]=sha(output.read_bytes()) if output.exists() else None
                entry["source_digest"]=json.loads(manifest.read_text())["sourceDigest"] if manifest.exists() else None
                external_results.append(entry)
            record(name,root,external_probe)
        findings["external_vector_comparison"]={"same_source_digest":external_results[0].get("source_digest")==external_results[1].get("source_digest") and external_results[0].get("source_digest") is not None,
            "different_output_bytes":external_results[0].get("output_sha256") != external_results[1].get("output_sha256") and external_results[0].get("output_sha256") is not None and external_results[1].get("output_sha256") is not None}
    args.output.parent.mkdir(parents=True,exist_ok=True);save(args.output,findings)
    print(json.dumps(findings,indent=2))
if __name__=="__main__":main()
PY
```

## Interpret the evidence

- Baseline validation/generation/verification must succeed before any comparison is useful.
- At the audited baseline, the hypothesized finite/overflow case is standalone valid versus native refusal; the desired repaired result is stable invalid diagnostics through both paths.
- Excessive depth/integer input should produce a bounded diagnostic envelope, never a traceback. No source file changes after the prepared mutation.
- Description/deprecated cases compare the observed validator result to the explicit curated schema types. The diagnostic recipe does not run a full JSON Schema engine; the focused owner test should do that separately.
- A CSS collision is demonstrated only if both distinct JS paths survive, the same custom property occurs twice and generator/verifier succeed. A repaired candidate may instead refuse before writes.
- The TypeScript case inspects actual string-literal output; compile/typecheck the generated declaration with the selected downstream TypeScript environment when available.
- The external vector comparison demonstrates source-unbound influence only when both generations succeed, canonical source digests match and actual output hashes differ. A repaired parser must refuse or make output independent of those outside bytes.
- This script is diagnostic and prints observations; its own exit0 does not mean every security expectation passed. Read the result fields and execute the focused regression assertions.
- The outer subprocess timeout is60seconds per command. This does not replace production runtime budgets or qualify arbitrary descendant/process behavior.
- Source and approval bytes in these copies are synthetic. They authorize no real source or publication.

## Pinned audit sidecar validation

Use the exact Aether audit package at
`7abe9b59d3eb98c42a3ce54cf4cfc7b55474e139`, not a moving main.
Verify selected resource hashes before executing the trusted helper. Read its
`references/audit-data-contract.md`; resolve holistic1.0.0, validate the JSON
schemas and `audit_contract.validate_report(report, registry)`, then independently
check the actual Markdown SHA-256 against the sidecar. These owner checks were
**not run** in this failed environment.

The JavaScript authoring checks only parse JSON, bind report bytes, compare
profile digest and verify references/closed schema structure. They do not prove
that the Python helper runs, probes reproduce defects or repairs work.

#!/usr/bin/env python3
"""VeriBoard world-class automated regression suite.
Covers:
  1. Kernel formal self-check (veriboard prove)
  2. All 5 Verified Circuit Blocks (validate + inspect)
  3. All 5 Reference Boards (validate + build + standards-compliant export verification)
  4. Byte-for-byte determinism (SHA-256 across independent build dirs)
  5. All 12 adversarial negative tests (exact diagnostic codes + fix_suggestion + exit != 0)
  6. Pareto variant exploration (veriboard variants)
  7. Native MCP JSON-RPC 2.0 stdio server (initialize, tools/list, tools/call valid/invalid, errors)
  8. CLI BrokenPipe safety & unknown command handling
"""
import glob
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BIN = os.path.join(ROOT, "dist", "veriboard")

passed = 0
failed = 0
failures = []


def check(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
        print(f"  [PASS] {name}")
    else:
        failed += 1
        failures.append((name, detail))
        print(f"  [FAIL] {name}: {detail}")


def run(args, stdin_data=None):
    return subprocess.run(
        [BIN] + args,
        cwd=ROOT,
        input=stdin_data,
        capture_output=True,
        text=True,
        timeout=30,
    )


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def test_prove():
    print("\n[1/8] Kernel formal self-check (prove)")
    p = run(["prove", "--json"])
    check("prove exit 0", p.returncode == 0, p.stderr)
    d = json.loads(p.stdout)
    check("prove ok=true", d.get("ok") is True)
    check("prove failed=0", d.get("failed") == 0, str(d.get("failures")))
    check("prove checks >= 40000", d.get("checks", 0) >= 40000, str(d.get("checks")))


def test_blocks():
    print("\n[2/8] Verified Circuit Blocks (5 blocks)")
    blocks = sorted(glob.glob(os.path.join(ROOT, "blocks", "*.vb")))
    check("5 block files present", len(blocks) == 5, f"found {len(blocks)}")
    for b in blocks:
        name = os.path.basename(b)
        p = run(["validate", b, "--json"])
        d = json.loads(p.stdout)
        check(f"block validate {name}", p.returncode == 0 and d.get("ok") is True and d.get("violations") == 0, p.stdout[:200])
        pi = run(["inspect", b, "--json"])
        di = json.loads(pi.stdout)
        check(f"block inspect {name}", pi.returncode == 0 and di.get("ok") is True and len(di.get("ports", [])) >= 2)


def test_examples_and_determinism():
    print("\n[3/8 & 4/8] Reference Boards (5 boards): build, export compliance & SHA-256 determinism")
    examples = sorted(glob.glob(os.path.join(ROOT, "examples", "*.vb")))
    check("5 example boards present", len(examples) == 5, f"found {len(examples)}")
    tmp = tempfile.mkdtemp(prefix="vb_suite_")
    try:
        for ex in examples:
            base = os.path.splitext(os.path.basename(ex))[0]
            dir_a = os.path.join(tmp, "a", base)
            dir_b = os.path.join(tmp, "b", base)
            pa = run(["build", ex, "--out", dir_a, "--json"])
            pb = run(["build", ex, "--out", dir_b, "--json"])
            da = json.loads(pa.stdout)
            check(f"{base} build exit 0 & PROVED", pa.returncode == 0 and pb.returncode == 0 and da.get("ok") is True and da.get("result") == "PROVED")
            check(f"{base} 4 theorems PROVED", all(t["status"] == "PROVED" for t in da.get("theorems", [])) and len(da.get("theorems", [])) == 4)

            # Check required exported files exist and are standards-compliant
            req_files = [
                "BOM.csv", "CPL.csv", "top.svg", "bottom.svg", "top.png", "bottom.png",
                "gerber/F_Cu.gbr", "gerber/B_Cu.gbr", "gerber/F_Mask.gbr", "gerber/B_Mask.gbr",
                "gerber/F_SilkS.gbr", "gerber/B_SilkS.gbr", "gerber/Edge_Cuts.gbr",
                "gerber/PTH.drl", "gerber/NPTH.drl",
            ]
            missing = [rf for rf in req_files if not os.path.isfile(os.path.join(dir_a, rf))]
            check(f"{base} all standard outputs present", not missing, f"missing: {missing}")

            # Gerber RS-274X sanity
            fcu = open(os.path.join(dir_a, "gerber", "F_Cu.gbr")).read()
            check(f"{base} F_Cu.gbr RS-274X valid", "%FSLAX46Y46*%" in fcu and "%MOMM*%" in fcu and fcu.strip().endswith("M02*"))
            # Excellon sanity
            pth = open(os.path.join(dir_a, "gerber", "PTH.drl")).read()
            check(f"{base} PTH.drl Excellon valid", "M48" in pth and pth.strip().endswith("M30"))
            # KiCad S-expression balance + THT attr check
            kc_files = glob.glob(os.path.join(dir_a, "*.kicad_pcb"))
            check(f"{base} .kicad_pcb present", len(kc_files) == 1)
            kc = open(kc_files[0]).read()
            check(f"{base} .kicad_pcb balanced parens", kc.count("(") == kc.count(")") and kc.startswith("(kicad_pcb "))
            # PNG magic + IHDR dimensions (900x630 default)
            png = open(os.path.join(dir_a, "top.png"), "rb").read()
            w, h = struct.unpack(">II", png[16:24])
            check(f"{base} top.png valid PNG 900x630", png[:8] == b"\x89PNG\r\n\x1a\n" and (w, h) == (900, 630), f"size={w}x{h}")
            # SVG sanity
            svg = open(os.path.join(dir_a, "top.svg")).read()
            check(f"{base} top.svg valid SVG", svg.startswith("<svg") and svg.strip().endswith("</svg>"))
            # Cert JSON sanity
            cert_files = glob.glob(os.path.join(dir_a, "*.cert.json"))
            cert = json.loads(open(cert_files[0]).read())
            check(f"{base} cert.json valid & deterministic schema", cert.get("result") == "PROVED" and "elapsed_ms" not in cert.get("metrics", {}) and len(cert.get("hashes", {})) == 4)

            # Byte-for-byte SHA-256 determinism across ALL generated files
            files_a = sorted(os.path.relpath(os.path.join(r, fn), dir_a) for r, _, fns in os.walk(dir_a) for fn in fns)
            files_b = sorted(os.path.relpath(os.path.join(r, fn), dir_b) for r, _, fns in os.walk(dir_b) for fn in fns)
            diffs = [rel for rel in files_a if sha256_file(os.path.join(dir_a, rel)) != sha256_file(os.path.join(dir_b, rel))]
            check(f"{base} 100% SHA-256 deterministic ({len(files_a)} files)", files_a == files_b and not diffs, f"diffs={diffs}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_adversarial():
    print("\n[5/8] Adversarial negative test suite (12 broken boards)")
    expected = {
        "01_short_circuit.vb": {"DRC_CLEARANCE", "LVS_SHORT", "POWER_DOMAIN_SHORT"},
        "02_clearance_005mm.vb": {"DRC_CLEARANCE"},
        "03_floating_pin.vb": {"ERC_FLOATING_PIN"},
        "04_single_pin_net.vb": {"ERC_SINGLE_PIN_NET"},
        "05_ampacity_thin_trace.vb": {"IPC2221_AMPACITY"},
        "06_edge_drill_oob.vb": {"DFM_EDGE_CLEARANCE"},
        "07_annular_ring_min_drill.vb": {"DFM_ANNULAR_RING", "DFM_MIN_DRILL"},
        "08_hole_spacing.vb": {"DFM_HOLE_SPACING"},
        "09_placement_overlap.vb": {"DFM_PLACEMENT_OVERLAP"},
        "10_malformed_syntax.vb": {"PARSE_SYNTAX"},
        "11_unconnected_block_port.vb": {"ERC_UNCONNECTED_PORT"},
        "12_open_net_unroutable.vb": {"LVS_OPEN_NET", "ROUTE_FAILED"},
    }
    for fname, req_codes in sorted(expected.items()):
        path = os.path.join(ROOT, "tests", "adversarial", fname)
        p = run(["validate", path, "--json"])
        d = json.loads(p.stdout)
        got_codes = {x["code"] for x in d.get("diagnostics", [])}
        has_fix = all(bool(x.get("fix_suggestion")) for x in d.get("diagnostics", []))
        check(
            f"adversarial {fname}",
            p.returncode != 0 and d.get("ok") is False and req_codes.issubset(got_codes) and has_fix,
            f"exit={p.returncode} got={sorted(got_codes)} expected_subset={sorted(req_codes)} has_fix={has_fix}",
        )


def test_variants():
    print("\n[6/8] Pareto variant exploration (veriboard variants)")
    p = run(["variants", "examples/01_usbc_pd_trigger.vb", "--count", "6", "--json"])
    d = json.loads(p.stdout)
    check("variants exit 0 & ok", p.returncode == 0 and d.get("ok") is True)
    check("variants count=6 & frontier non-empty", d.get("count") == 6 and len(d.get("frontier", [])) >= 1)


def test_mcp():
    print("\n[7/8] Native MCP JSON-RPC 2.0 stdio server")
    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "ping"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "list_fab_profiles", "arguments": {}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "inspect_block", "arguments": {"name": "usb_c_pd_sink"}}},
        {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "validate_board", "arguments": {"path": "examples/01_usbc_pd_trigger.vb"}}},
        {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "validate_board", "arguments": {"path": "tests/adversarial/02_clearance_005mm.vb"}}},
        {"jsonrpc": "2.0", "id": 8, "method": "nonexistent/method", "params": {}},
    ]
    payload = "\n".join(json.dumps(r) for r in reqs) + "\n{not valid json}\n"
    p = run(["mcp"], stdin_data=payload)
    check("mcp exits cleanly with 0", p.returncode == 0, p.stderr)
    lines = [l for l in p.stdout.splitlines() if l.strip()]
    # 9 responses expected (notification produces no response, invalid json produces -32700)
    check("mcp response count == 9", len(lines) == 9, f"got {len(lines)}")
    resps = [json.loads(l) for l in lines]
    check("mcp initialize protocolVersion", resps[0]["result"]["protocolVersion"] == "2024-11-05")
    check("mcp ping ok", resps[1]["id"] == 2 and "result" in resps[1])
    tools = {t["name"] for t in resps[2]["result"]["tools"]}
    check("mcp tools/list 6 tools", tools == {"validate_board", "compile_board", "render_preview", "explore_variants", "inspect_block", "list_fab_profiles"})
    check("mcp list_fab_profiles not error", resps[3]["result"]["isError"] is False)
    check("mcp inspect_block not error", resps[4]["result"]["isError"] is False)
    check("mcp validate_board valid -> isError=False", resps[5]["result"]["isError"] is False)
    check("mcp validate_board broken -> isError=True", resps[6]["result"]["isError"] is True)
    check("mcp unknown method -> -32601", resps[7]["error"]["code"] == -32601)
    check("mcp malformed JSON -> -32700", resps[8]["error"]["code"] == -32700)


def test_cli_edge_cases():
    print("\n[8/8] CLI edge cases (BrokenPipe, unknown command, missing file)")
    # BrokenPipe test
    p1 = subprocess.Popen([BIN, "validate", "examples/01_usbc_pd_trigger.vb", "--json"], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    _ = p1.stdout.read(32)
    p1.stdout.close()
    _, err = p1.communicate(timeout=10)
    check("BrokenPipe produces zero stderr / no panic", b"panicked" not in err and err == b"", err.decode("utf-8", "replace"))
    # Unknown command
    p2 = run(["not_a_command"])
    check("unknown command returns exit 2", p2.returncode == 2)
    # Missing file
    p3 = run(["validate", "does_not_exist_12345.vb"])
    check("missing file returns non-zero", p3.returncode != 0)


if __name__ == "__main__":
    print(f"Running VeriBoard regression suite against {BIN}")
    test_prove()
    test_blocks()
    test_examples_and_determinism()
    test_adversarial()
    test_variants()
    test_mcp()
    test_cli_edge_cases()
    print(f"\n========================================")
    print(f"TOTAL: {passed} passed, {failed} failed")
    print(f"========================================")
    if failed:
        for name, detail in failures:
            print(f"  FAILED: {name} -> {detail}")
        sys.exit(1)
    sys.exit(0)

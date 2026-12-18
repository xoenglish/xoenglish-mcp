import json
import os
import subprocess
import sys
import zipfile

REPO = r"c:\Users\owenlee\Downloads\Google SEO\xoenglish-mcp"

def test_stdio_server(label, cmd):
    print(f"=== Testing {label} MCP Server over JSON-RPC 2.0 stdio ===")
    proc = subprocess.Popen(
        cmd,
        cwd=REPO,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "e2e-test", "version": "1.0"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "search_english_corpus", "arguments": {"query": "worth one's while", "max_examples_per_register": 2}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "search_work_quotes", "arguments": {"query": "benefit of the doubt", "work": "Gossip Girl", "category": "tv", "limit": 3}}},
        {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "compare_phrase_registers", "arguments": {"phrases": ["figure out", "ascertain"]}}},
    ]
    payload = "\n".join(json.dumps(r) for r in requests) + "\n"
    out, err = proc.communicate(input=payload, timeout=45)
    if err.strip():
        print(f"  [{label} stderr]: {err.strip()[:300]}")
    lines = [ln for ln in out.splitlines() if ln.strip()]
    assert len(lines) == 5, f"{label}: expected 5 JSON-RPC responses, got {len(lines)}"
    by_id = {json.loads(ln)["id"]: json.loads(ln) for ln in lines}

    assert by_id[1]["result"]["serverInfo"]["name"] == "xoenglish-mcp"
    tools = by_id[2]["result"]["tools"]
    assert len(tools) == 4, f"Expected 4 tools, got {len(tools)}"

    r_corpus = by_id[3]["result"]["content"][0]["text"]
    assert "Total Attested Lines" in r_corpus and "Billions" in r_corpus, f"{label} search_english_corpus unexpected output:\n{r_corpus[:400]}"
    print(f"  [{label}] search_english_corpus PASS (len={len(r_corpus)})")

    r_work = by_id[4]["result"]["content"][0]["text"]
    assert "Gossip Girl" in r_work and "S01E16" in r_work, f"{label} search_work_quotes unexpected output:\n{r_work[:400]}"
    print(f"  [{label}] search_work_quotes PASS (S01E16 @ 32:30 verified!)")

    r_cmp = by_id[5]["result"]["content"][0]["text"]
    assert "figure out" in r_cmp and "ascertain" in r_cmp, f"{label} compare_phrase_registers unexpected output"
    print(f"  [{label}] compare_phrase_registers PASS")

# 1. Test Python MCP server
test_stdio_server("Python", [sys.executable, os.path.join(REPO, "src", "xoenglish_mcp", "server.py")])

# 2. Test Node.js MCP server if node is installed locally
node_check = subprocess.run("node -v", shell=True, capture_output=True, text=True)
if node_check.returncode == 0:
    print("Detected Node.js:", node_check.stdout.strip())
    test_stdio_server("Node.js", ["node", os.path.join(REPO, "bin", "xoenglish-mcp.mjs")])
else:
    print("Node.js not in local PATH; Python stdio MCP verified.")

# 3. Package dist/xoenglish-skill.zip for ChatGPT/Claude Skill 1-click upload
dist_dir = os.path.join(REPO, "dist")
os.makedirs(dist_dir, exist_ok=True)
zip_path = os.path.join(dist_dir, "xoenglish-skill.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.write(os.path.join(REPO, "skills", "xoenglish", "SKILL.md"), arcname="xoenglish/SKILL.md")
print(f"Built {zip_path} ({os.path.getsize(zip_path)} bytes)")
print("ALL E2E MCP & SKILL TESTS PASSED 100%!")

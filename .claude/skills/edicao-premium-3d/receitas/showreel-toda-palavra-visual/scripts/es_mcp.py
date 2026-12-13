"""Cliente mínimo do MCP da Epidemic Sound (streamable HTTP, JSON-RPC)."""
import json, sys, requests
URL = "(link)"
import os
KEY = os.environ.get("EPIDEMIC_API_KEY", "")   # chave pessoal da Epidemic: só em variável de ambiente
H = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
_sid = None
_id = 0

def _post(payload):
    global _sid
    h = dict(H)
    if _sid:
        h["Mcp-Session-Id"] = _sid
    r = requests.post(URL, headers=h, data=json.dumps(payload), timeout=120)
    _sid = r.headers.get("Mcp-Session-Id", _sid)
    if r.status_code >= 400:
        raise RuntimeError(f"{r.status_code}: {r.text[:500]}")
    t = r.text
    if "text/event-stream" in r.headers.get("Content-Type", ""):
        datas = [l[5:].strip() for l in t.splitlines() if l.startswith("data:")]
        return json.loads(datas[-1]) if datas else None
    return r.json() if t.strip() else None

def rpc(method, params=None):
    global _id
    _id += 1
    return _post({"jsonrpc": "2.0", "id": _id, "method": method, "params": params or {}})

def init():
    r = rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "-edit", "version": "1"}})
    _post({"jsonrpc": "2.0", "method": "notifications/initialized"})
    return r

def call(name, args):
    r = rpc("tools/call", {"name": name, "arguments": args})
    if "error" in r:
        raise RuntimeError(r["error"])
    return r["result"]

if __name__ == "__main__":
    print(json.dumps(init(), ensure_ascii=False)[:400])
    tools = rpc("tools/list")["result"]["tools"]
    for t in tools:
        print("-", t["name"], "|", json.dumps(t.get("inputSchema", {}).get("properties", {}), ensure_ascii=False)[:300])

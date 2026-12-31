#!/usr/bin/env python3
"""SlotHeatMap Open-Data MCP Server (Pure Python · Zero External Dependencies · Stdio JSON-RPC 2.0).

Exposes 5 read-only tools grounded strictly in SlotHeatMap's primary-source regulated slot RTP dataset
(https://slotheatmap.com/data/ · 608 slots · 17 regulated casinos · 5 countries · CC BY 4.0):
  - get_slot_rtp(slug)
  - search_slots(query, studio, min_spread_pp, limit)
  - get_operator_audit(code)
  - compare_casinos(operator_a, operator_b, min_gap_pp, limit)
  - get_top_spreads(limit)

Works live against https://slotheatmap.com/data/ OR offline against a local data/ snapshot via:
  SLOTHEATMAP_DATA_DIR=/path/to/data python slotheatmap_mcp.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

HOST = os.environ.get("SLOTHEATMAP_HOST", "https://slotheatmap.com").rstrip("/")
LOCAL_DATA_DIR = os.environ.get("SLOTHEATMAP_DATA_DIR", "").strip()
UA = "SlotHeatMap-MCP/1.0 (+https://slotheatmap.com/openapi.json)"
_CACHE: dict[str, Any] = {}


def _load_json(rel_path: str) -> Any:
    key = rel_path.lstrip("/")
    if key in _CACHE:
        return _CACHE[key]
    if LOCAL_DATA_DIR:
        local_p = Path(LOCAL_DATA_DIR) / key.removeprefix("data/")
        if not local_p.is_file():
            local_p = Path(LOCAL_DATA_DIR) / key
        if not local_p.is_file():
            raise FileNotFoundError(f"Local dataset file not found: {local_p}")
        data = json.loads(local_p.read_text(encoding="utf-8"))
        _CACHE[key] = data
        return data
    url = f"{HOST}/{key}"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    _CACHE[key] = data
    return data


def _slugify(txt: str) -> str:
    return "-".join("".join(c.lower() if c.isalnum() else " " for c in txt).split())


def tool_get_slot_rtp(args: dict[str, Any]) -> dict[str, Any]:
    raw = str(args.get("slug") or args.get("title") or "").strip()
    if not raw:
        return {"error": "Provide a slot slug or title (e.g. 'blood-suckers', 'book-of-dead', 'big-bass-bonanza')."}
    slug = _slugify(raw)
    try:
        return _load_json(f"data/slots/{slug}.json")
    except Exception:
        idx = _load_json("data/slots-index.json")
        q = raw.casefold()
        matches = [s for s in idx["slots"] if q in s["title"].casefold() or q in s["slug"]]
        if len(matches) == 1:
            return _load_json(f"data/slots/{matches[0]['slug']}.json")
        if matches:
            return {
                "note": f"Exact slug '{slug}' not found; {len(matches)} close matches:",
                "matches": [
                    {"slug": m["slug"], "title": m["title"], "studio": m["studio"],
                     "low_pct": m["low_display"] + "%", "high_pct": m["high_display"] + "%",
                     "spread_pp": m["spread_pp"], "url": m["url"]}
                    for m in matches[:10]
                ],
            }
        return {"error": f"No verified slot matching '{raw}' in SlotHeatMap ({idx['slot_count']} slots)."}


def tool_search_slots(args: dict[str, Any]) -> dict[str, Any]:
    idx = _load_json("data/slots-index.json")
    q = str(args.get("query") or "").strip().casefold()
    studio = str(args.get("studio") or "").strip().casefold()
    min_sp = float(args.get("min_spread_pp") or 0.0)
    limit = max(1, min(50, int(args.get("limit") or 15)))
    rows = []
    for s in idx["slots"]:
        if q and q not in s["title"].casefold() and q not in s["slug"] and q not in s["studio"].casefold():
            continue
        if studio and studio not in s["studio"].casefold():
            continue
        if float(s["spread_pp"]) < min_sp:
            continue
        rows.append(s)
    rows.sort(key=lambda x: (-float(x["spread_pp"]), -float(x["high_pct"]), x["title"].casefold()))
    return {
        "source": f"{HOST}/data/slots-index.json",
        "license": idx.get("license"),
        "reviewed_utc": idx.get("reviewed_utc"),
        "total_matches": len(rows),
        "results": rows[:limit],
    }


def tool_get_operator_audit(args: dict[str, Any]) -> dict[str, Any]:
    raw = str(args.get("code") or args.get("operator") or "").strip()
    ops_idx = _load_json("data/operators-index.json")
    if not raw:
        return ops_idx
    q = _slugify(raw)
    for op in ops_idx["operators"]:
        if op["code"] == q or q in op["code"] or raw.casefold() in op["name"].casefold():
            try:
                return _load_json(f"data/operators/{op['code']}.json")
            except Exception:
                return op
    return {"error": f"Operator '{raw}' not found.", "available_codes": [o["code"] for o in ops_idx["operators"]]}


def tool_compare_casinos(args: dict[str, Any]) -> dict[str, Any]:
    idx = _load_json("data/slots-index.json")
    ops = idx["operators"]
    def _resolve(raw: str) -> str | None:
        q = _slugify(raw)
        for code, meta in ops.items():
            if code == q or q in code or raw.casefold() in meta["name"].casefold():
                return code
        return None
    a = _resolve(str(args.get("operator_a") or ""))
    b = _resolve(str(args.get("operator_b") or ""))
    if not a or not b or a == b:
        return {"error": "Provide two distinct operator codes/names.", "available_codes": sorted(ops.keys())}
    min_gap = float(args.get("min_gap_pp") or 0.0)
    limit = max(1, min(50, int(args.get("limit") or 20)))

    def _num(disp: str) -> float:
        s = disp.replace("–", "-").split("-")[0].strip()
        return float(s)

    shared, a_wins, b_wins, ties = [], 0, 0, 0
    for s in idx["slots"]:
        cm = s.get("casinos") or {}
        if a in cm and b in cm:
            va, vb = _num(cm[a]), _num(cm[b])
            diff = round(abs(va - vb), 2)
            if va > vb + 0.005:
                a_wins += 1
            elif vb > va + 0.005:
                b_wins += 1
            else:
                ties += 1
            if diff >= min_gap:
                shared.append({
                    "slug": s["slug"], "title": s["title"], "studio": s["studio"],
                    a: cm[a] + "%", b: cm[b] + "%", "gap_pp": diff, "url": s["url"],
                })
    shared.sort(key=lambda x: (-x["gap_pp"], x["title"].casefold()))
    return {
        "source": f"{HOST}/tools/casino-head-to-head/",
        "operator_a": ops[a]["name"],
        "operator_b": ops[b]["name"],
        "shared_slots": a_wins + b_wins + ties,
        "a_higher": a_wins,
        "b_higher": b_wins,
        "equal": ties,
        "top_splits": shared[:limit],
    }


def tool_get_top_spreads(args: dict[str, Any]) -> dict[str, Any]:
    data = _load_json("data/top-spreads.json")
    limit = max(1, min(25, int(args.get("limit") or 15)))
    return {
        "source": f"{HOST}/data/top-spreads.json",
        "reviewed_utc": data.get("reviewed_utc"),
        "top_spreads": (data.get("top_spreads") or [])[:limit],
    }


TOOLS = [
    {
        "name": "get_slot_rtp",
        "description": "Look up primary-source verified theoretical slot RTP across up to 17 domestically regulated casinos (USA NJ/PA, UK UKGC, Canada ON/AB, Sweden, Denmark) with direct source URLs and quotable summary.",
        "inputSchema": {
            "type": "object",
            "properties": {"slug": {"type": "string", "description": "Slot slug or title (e.g. 'blood-suckers', 'book-of-dead', 'big-bass-bonanza', '9k-yeti')."}},
            "required": ["slug"],
        },
    },
    {
        "name": "search_slots",
        "description": "Search SlotHeatMap's 608-slot regulated database by title keyword, studio name, or minimum cross-casino RTP spread in percentage points.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Optional slot title or keyword filter."},
                "studio": {"type": "string", "description": "Optional studio filter (e.g. 'Pragmatic Play', 'Play\\'n GO', 'NetEnt', 'Hacksaw Gaming')."},
                "min_spread_pp": {"type": "number", "description": "Minimum verified spread in percentage points (default 0)."},
                "limit": {"type": "integer", "description": "Max results (1-50, default 15)."},
            },
        },
    },
    {
        "name": "get_operator_audit",
        "description": "Get full regulated casino RTP audit summary and verified slot list for one operator (e.g. 'lottomart-uk', 'mecca-games-uk', 'bwin-sweden', 'borgata-nj', 'olg', 'spin-genie-ontario') or omit code to list all 17 operators.",
        "inputSchema": {
            "type": "object",
            "properties": {"code": {"type": "string", "description": "Operator code or name; omit to list all 17 regulated casinos."}},
        },
    },
    {
        "name": "compare_casinos",
        "description": "Head-to-head RTP comparison between any two regulated casinos across all shared audited slots (e.g. 'svenska-spel' vs 'bwin-sweden', or 'mecca-games-uk' vs 'lottomart-uk').",
        "inputSchema": {
            "type": "object",
            "properties": {
                "operator_a": {"type": "string", "description": "First operator code or name."},
                "operator_b": {"type": "string", "description": "Second operator code or name."},
                "min_gap_pp": {"type": "number", "description": "Minimum RTP gap in percentage points (default 0)."},
                "limit": {"type": "integer", "description": "Max top split rows to return (default 20)."},
            },
            "required": ["operator_a", "operator_b"],
        },
    },
    {
        "name": "get_top_spreads",
        "description": "Return the widest verified cross-casino theoretical RTP spreads across all 17 regulated casinos in 5 countries.",
        "inputSchema": {
            "type": "object",
            "properties": {"limit": {"type": "integer", "description": "Max spreads (1-25, default 15)."}},
        },
    },
]

DISPATCH = {
    "get_slot_rtp": tool_get_slot_rtp,
    "search_slots": tool_search_slots,
    "get_operator_audit": tool_get_operator_audit,
    "compare_casinos": tool_compare_casinos,
    "get_top_spreads": tool_get_top_spreads,
}


def handle_request(req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method", "")
    req_id = req.get("id")
    params = req.get("params") or {}
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "slotheatmap-mcp", "version": "1.0.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name", "")
        args = params.get("arguments") or {}
        fn = DISPATCH.get(name)
        if not fn:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}
        try:
            payload = fn(args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(payload, indent=2, ensure_ascii=False)}]},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"isError": True, "content": [{"type": "text", "text": f"Error: {type(exc).__name__}: {exc}"}]},
            }
    if req_id is None:
        return None
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        resp = handle_request(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

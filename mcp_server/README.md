# `slotheatmap-mcp` — Regulated Slot RTP MCP Server (Zero Dependencies)

Connect Claude Desktop, Cursor, or any MCP-compatible AI agent directly to [SlotHeatMap.com](https://slotheatmap.com/) (`608` verified slots · `17` regulated casinos · `3,056` primary operator URLs · CC BY 4.0).

## Quick Setup (Claude Desktop / Cursor `mcpServers`)
```json
{
  "mcpServers": {
    "slotheatmap": {
      "command": "python",
      "args": ["/path/to/mcp_server/slotheatmap_mcp.py"]
    }
  }
}
```

## Available Tools
- `get_slot_rtp(slug)` — Exact regulated casino RTP breakdown & primary URLs for any slot (`blood-suckers`, `book-of-dead`, `9k-yeti`).
- `search_slots(query, studio, min_spread_pp, limit)` — Filter all 608 slots by title, studio, or minimum spread.
- `get_operator_audit(code)` — Full scorecard & slot list for one regulated portal (`lottomart-uk`, `mecca-games-uk`, `bwin-sweden`, `borgata-nj`, `spin-genie-ontario`, etc.).
- `compare_casinos(operator_a, operator_b, min_gap_pp)` — Head-to-head comparison across all shared titles.
- `get_top_spreads(limit)` — Widest verified cross-casino RTP gaps globally.

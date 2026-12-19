#!/usr/bin/env python3
"""
XO English MCP Server (Zero-Dependency Python 3.8+ Stdlib Implementation)
Official Multi-Register Spoken & Written English Corpus Engine — https://www.xoenglish.com/
"""

import json
import os
import re
import sys
import urllib.parse
import urllib.request

SERVER_INFO = {"name": "xoenglish-mcp", "version": "1.0.0"}
BASE_URL = os.environ.get("XOENGLISH_BASE_URL", "https://www.xoenglish.com").rstrip("/")
API_KEY = (os.environ.get("XO_API_KEY") or os.environ.get("XOENGLISH_API_KEY") or "").strip()
UA = "Mozilla/5.0 (compatible; XOEnglish-MCP/1.0; +https://www.xoenglish.com/docs/api/)"

LIB_LABELS = {
    "tv": "TV Series",
    "movie": "Movies",
    "speech": "Speeches & TED Talks",
    "book": "Classic Books",
}


def slugify(phrase: str) -> str:
    s = (phrase or "").lower().replace("\u2026", "")
    s = re.sub(r"\bsb\b", "somebody", s)
    s = re.sub(r"\bsth\b", "something", s)
    s = re.sub(r"([a-z])'s\b", r"\1-s", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:60] or "x"


def fmt_time(sec) -> str:
    s = max(0, int(float(sec or 0)))
    return f"{s // 60:02d}:{s % 60:02d}"


def strip_tags(html: str) -> str:
    t = re.sub(r"</?mark>", "**", str(html or ""), flags=re.I)
    t = re.sub(r"<[^>]+>", "", t)
    return (
        t.replace("&#x27;", "'")
        .replace("&quot;", '"')
        .replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
    )


def work_url(lib: str, hit: dict) -> str:
    slug = hit.get("work_slug") or slugify(hit.get("work") or "")
    if not slug:
        return f"{BASE_URL}/"
    if lib == "tv":
        if hit.get("season") and hit.get("episode"):
            return f"{BASE_URL}/ep/{slug}/s{int(hit['season']):02d}e{int(hit['episode']):02d}/"
        return f"{BASE_URL}/tv/{slug}/"
    if lib == "movie":
        return f"{BASE_URL}/movie/{slug}/"
    if lib == "speech":
        return f"{BASE_URL}/ted-talk/{slug}/"
    if lib == "book":
        return f"{BASE_URL}/book/{slug}/"
    return f"{BASE_URL}/"


def diagnose_register(counts: dict) -> str:
    tv = int(counts.get("tv") or 0)
    mv = int(counts.get("movie") or 0)
    sp = int(counts.get("speech") or 0)
    bk = int(counts.get("book") or 0)
    total = tv + mv + sp + bk
    if total == 0:
        return "No exact attestations in the 4.84M-sentence corpus."
    screen_pct = round((tv + mv) * 100 / total)
    speech_pct = round(sp * 100 / total)
    book_pct = round(bk * 100 / total)
    if screen_pct >= 65:
        return f"Strongly conversational & idiomatic ({screen_pct}% in TV/Film dialogue) — natural in everyday spoken English."
    if speech_pct >= 45:
        return f"High public-speaking & presentation density ({speech_pct}% in TED/Speeches) — ideal for professional, academic, or persuasive talks."
    if book_pct >= 50:
        return f"Predominantly literary/written ({book_pct}% in Books) — sounds formal or narrative; use sparingly in casual chat."
    return f"Balanced multi-register expression ({screen_pct}% TV/Film, {speech_pct}% Speeches, {book_pct}% Books) — versatile across spoken and written English."


def http_json(url: str, payload=None, extra_headers=None) -> dict:
    headers = {
        "User-Agent": UA,
        "Accept": "application/json",
        "Referer": f"{BASE_URL}/",
    }
    if extra_headers:
        headers.update(extra_headers)
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def tool_search_corpus(args: dict) -> str:
    query = str(args.get("query") or "").strip()
    if not query:
        raise ValueError("Parameter 'query' is required.")
    max_per_lib = min(8, max(1, int(args.get("max_examples_per_register") or 3)))
    data = http_json(f"{BASE_URL}/api/star?mode=smart&ctx=1&q={urllib.parse.quote(query)}")
    counts = data.get("counts") or {}
    total = int(data.get("total") or counts.get("all") or 0)
    slug = slugify(query)
    entry_url = f"{BASE_URL}/phrase/{slug}/" if " " in query else f"{BASE_URL}/word/{slug}/"
    search_url = f"{BASE_URL}/search/?q={urllib.parse.quote(query)}"

    lines = [
        f"# XO English Corpus Results for \u201c{query}\u201d",
        f"- **Total Attested Lines**: {total:,}",
        f"- **Morphological / Pronoun-Slot Engine**: {'Active (inflections & pronoun slots expanded)' if data.get('smart') else 'Exact match'}",
        f"- **Register Diagnosis**: {diagnose_register(counts)}",
        "",
        "## 4-Register Frequency Distribution",
    ]
    for lib in ("tv", "movie", "speech", "book"):
        n = int(counts.get(lib) or 0)
        pct = f"{(n * 100 / total):.1f}" if total > 0 else "0.0"
        lines.append(f"- **{LIB_LABELS[lib]}**: {n:,} lines ({pct}%)")

    lines.append("\n## Authentic Timestamped Examples")
    shown = 0
    for block in data.get("results") or []:
        lib = block.get("indexUid", "")
        hits = (block.get("hits") or [])[:max_per_lib]
        if not hits:
            continue
        lines.append(f"\n### {LIB_LABELS.get(lib, lib)}")
        for h in hits:
            shown += 1
            meta = h.get("work") or "Unknown Work"
            if h.get("season") and h.get("episode"):
                meta += f" \u00b7 S{int(h['season']):02d}E{int(h['episode']):02d}"
            elif h.get("chapter"):
                meta += f" \u00b7 Ch.{h['chapter']}"
            if lib != "book" and h.get("start_seconds"):
                meta += f" @ {fmt_time(h['start_seconds'])}"
            ctx = h.get("_ctx") or {}
            b_txt = f"\u2026{ctx['before']['text']} " if (ctx.get("before") or {}).get("text") else ""
            c_txt = strip_tags(ctx.get("hit_html") or (h.get("_formatted") or {}).get("text") or h.get("text") or "")
            a_txt = f" {ctx['after']['text']}\u2026" if (ctx.get("after") or {}).get("text") else ""
            lines.append(f"{shown}. **[{meta}]({work_url(lib, h)})** (id: `{h.get('id')}`, lib: `{lib}`)")
            lines.append(f"   > {b_txt}{c_txt}{a_txt}")

    lines.extend([
        "",
        "## Direct Reference Links",
        f"- Live Corpus Search: {search_url}",
        f"- Reference Entry Page: {entry_url}",
        f"- Browse Phrasebook & Idioms: {BASE_URL}/phrasebook/",
    ])
    return "\n".join(lines)


def tool_search_work_quotes(args: dict) -> str:
    query = str(args.get("query") or "").strip()
    work = str(args.get("work") or "").strip()
    lib = str(args.get("category") or "tv").lower()
    limit = min(20, max(1, int(args.get("limit") or 8)))
    if lib not in ("tv", "movie", "speech", "book"):
        raise ValueError("category must be one of: tv, movie, speech, book")

    q_obj = {"indexUid": lib, "q": query, "limit": limit, "attributesToHighlight": ["text"]}
    filters = []
    if work:
        esc = work.replace('"', '\\"')
        if re.match(r"^[a-z0-9-]+$", work) and "-" in work:
            filters.append(f'work_slug = "{esc}"')
        else:
            filters.append(f'work = "{esc}"')
    if args.get("season"):
        filters.append(f"season = {int(args['season'])}")
    if args.get("episode"):
        filters.append(f"episode = {int(args['episode'])}")
    if filters:
        q_obj["filter"] = " AND ".join(filters)

    data = http_json(f"{BASE_URL}/api/search", payload={"queries": [q_obj]})
    res = (data.get("results") or [{}])[0]
    hits = res.get("hits") or []
    est = int(res.get("estimatedTotalHits") or len(hits))
    wslug = (hits[0].get("work_slug") if hits else "") or slugify(work)
    cat_path = "ted-talk" if lib == "speech" else lib

    out = [
        f"# Quotes Matching \u201c{query or '*'}\u201d{f' in {work}' if work else ''} ({LIB_LABELS[lib]})",
        f"- **Matching Lines**: {est:,}",
    ]
    if wslug and work:
        out.append(f"- **Work Hub**: {BASE_URL}/{cat_path}/{wslug}/")
    out.append("")
    if not hits:
        out.append("No matching lines found. Try a shorter keyword or check the work title spelling.")
    else:
        for i, h in enumerate(hits, 1):
            loc = h.get("work") or work
            if h.get("season") and h.get("episode"):
                loc += f" \u00b7 S{int(h['season']):02d}E{int(h['episode']):02d}"
            if lib != "book" and h.get("start_seconds"):
                loc += f" @ {fmt_time(h['start_seconds'])}"
            txt = strip_tags((h.get("_formatted") or {}).get("text") or h.get("text") or "")
            out.append(f"{i}. **[{loc}]({work_url(lib, h)})**: {txt}")
    return "\n".join(out)


def tool_compare_registers(args: dict) -> str:
    phrases = [str(p).strip() for p in (args.get("phrases") or []) if str(p).strip()][:5]
    if len(phrases) < 2:
        raise ValueError("Provide 2 to 5 English words or phrases in 'phrases' to compare.")
    out = [
        "# Multi-Register English Usage Comparison (XO English 4.84M Corpus)",
        "",
        "| Expression | Total Hits | TV | Film | TED/Speeches | Books | Register Profile |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for p in phrases:
        d = http_json(f"{BASE_URL}/api/star?mode=smart&ctx=0&q={urllib.parse.quote(p)}")
        c = d.get("counts") or {}
        tot = int(d.get("total") or c.get("all") or 0)
        link = f"[{p}]({BASE_URL}/search/?q={urllib.parse.quote(p)})"
        out.append(
            f"| {link} | {tot:,} | {int(c.get('tv') or 0):,} | {int(c.get('movie') or 0):,} | "
            f"{int(c.get('speech') or 0):,} | {int(c.get('book') or 0):,} | {diagnose_register(c)} |"
        )
    out.extend(["", f"Methodology & corpus register study: {BASE_URL}/research/english-registers-corpus-study/"])
    return "\n".join(out)


def tool_find_playable_scenes(args: dict) -> str:
    queries = [str(q).strip() for q in (args.get("queries") or []) if str(q).strip()]
    if not queries:
        raise ValueError("Provide 1-5 short English query phrases in 'queries'.")
    if not API_KEY:
        fb = tool_search_corpus({"query": queries[0], "max_examples_per_register": 3})
        return (
            f"> Note: Running in free zero-key mode (showing timestamped corpus excerpts & web player links). "
            f"Set `XO_API_KEY` (see {BASE_URL}/docs/api/) to unlock direct 15-180s HLS/MP4 scene streams via `/api/v1/scenes`.\n\n"
            + fb
        )
    payload = {
        "queries": queries[:6],
        "n": min(5, max(1, int(args.get("n") or 3))),
        "min_seconds": float(args.get("min_seconds") or 15),
        "max_seconds": min(180.0, float(args.get("max_seconds") or 180)),
        "indexes": ["tv", "movie"],
    }
    res = http_json(f"{BASE_URL}/api/v1/scenes", payload=payload, extra_headers={"Authorization": f"Bearer {API_KEY}"})
    return json.dumps(res, ensure_ascii=False, indent=2)


TOOLS = [
    {
        "name": "search_english_corpus",
        "description": "Search 4.84M+ authentic English sentences across TV shows, movies, TED talks, and classic books on XO English. Supports morphological & pronoun-slot matching (e.g. 'worth one\\'s while' matches 'worth her while'). Returns 4-register frequency distribution, surrounding dialogue context, exact timestamps, and direct reference links. Works out of the box with no API key.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "English word, idiom, phrasal verb, or spoken pattern."},
                "max_examples_per_register": {"type": "integer", "default": 3},
            },
            "required": ["query"],
        },
    },
    {
        "name": "search_work_quotes",
        "description": "Search exact dialogue lines and timestamps inside a specific TV series, movie, TED talk, or classic book (e.g. work='Gossip Girl', 'Peaky Blinders', 'Suits', 'Friends', 'Pride and Prejudice').",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "work": {"type": "string"},
                "category": {"type": "string", "enum": ["tv", "movie", "speech", "book"], "default": "tv"},
                "season": {"type": "integer"},
                "episode": {"type": "integer"},
                "limit": {"type": "integer", "default": 8},
            },
            "required": ["query"],
        },
    },
    {
        "name": "compare_phrase_registers",
        "description": "Compare 2 to 5 English synonyms, idioms, or phrases side-by-side across TV dialogue, film, formal speeches, and classic literature to diagnose register (casual vs. formal vs. literary).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "phrases": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["phrases"],
        },
    },
    {
        "name": "find_playable_scenes",
        "description": "Find complete playable TV/movie dialogue scenes (15-180s) for situational English learning. Uses XO_API_KEY (/api/v1/scenes) when configured, or falls back gracefully to timestamped corpus search.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "queries": {"type": "array", "items": {"type": "string"}},
                "n": {"type": "integer", "default": 3},
            },
            "required": ["queries"],
        },
    },
]


def send(msg: dict) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_message(msg: dict) -> None:
    method = msg.get("method")
    mid = msg.get("id")
    params = msg.get("params") or {}

    if method == "initialize":
        proto = params.get("protocolVersion") or "2024-11-05"
        send({"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": proto, "capabilities": {"tools": {}}, "serverInfo": SERVER_INFO}})
        return
    if method == "notifications/initialized" or mid is None:
        return
    if method == "ping":
        send({"jsonrpc": "2.0", "id": mid, "result": {}})
        return
    if method == "tools/list":
        send({"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}})
        return
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        try:
            if name == "search_english_corpus":
                txt = tool_search_corpus(args)
            elif name == "search_work_quotes":
                txt = tool_search_work_quotes(args)
            elif name == "compare_phrase_registers":
                txt = tool_compare_registers(args)
            elif name == "find_playable_scenes":
                txt = tool_find_playable_scenes(args)
            else:
                raise ValueError(f"Unknown tool: {name}")
            send({"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": txt}]}})
        except Exception as exc:
            send({"jsonrpc": "2.0", "id": mid, "result": {"isError": True, "content": [{"type": "text", "text": f"Error: {exc}"}]}})
        return
    send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Method not found: {method}"}})


def main() -> None:
    if "--demo" in sys.argv:
        idx = sys.argv.index("--demo")
        q = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else "worth one's while"
        print(tool_search_corpus({"query": q}))
        return
    for raw in sys.stdin:
        line = raw.strip()
        if not line:
            continue
        try:
            handle_message(json.loads(line))
        except Exception:
            pass


if __name__ == "__main__":
    main()

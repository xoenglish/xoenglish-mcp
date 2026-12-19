#!/usr/bin/env node
/**
 * XO English MCP Server (Zero-Dependency Node.js 18+ Implementation)
 * Official Corpus & Spoken English Context Engine — https://www.xoenglish.com/
 *
 * Searches 4.84M+ authentic timestamped English lines across 4 registers:
 * TV Series, Movies, TED/Public Speeches, and Classic Books.
 */

import readline from "node:readline";

const SERVER_INFO = {
  name: "xoenglish-mcp",
  version: "1.0.0",
};

const BASE_URL = (process.env.XOENGLISH_BASE_URL || "https://www.xoenglish.com").replace(/\/+$/, "");
const API_KEY = (process.env.XO_API_KEY || process.env.XOENGLISH_API_KEY || "").trim();
const UA = "Mozilla/5.0 (compatible; XOEnglish-MCP/1.0; +https://www.xoenglish.com/docs/api/)";

const LIB_LABELS = {
  tv: "TV Series",
  movie: "Movies",
  speech: "Speeches & TED Talks",
  book: "Classic Books",
};

function slugify(phrase) {
  let s = String(phrase || "").toLowerCase().replace(/\u2026/g, "");
  s = s.replace(/\bsb\b/g, "somebody").replace(/\bsth\b/g, "something");
  s = s.replace(/([a-z])'s\b/g, "$1-s");
  s = s.replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
  return s.slice(0, 60) || "x";
}

function fmtTime(sec) {
  const s = Math.max(0, Math.floor(Number(sec) || 0));
  const m = Math.floor(s / 60);
  const r = s % 60;
  return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
}

function stripTags(html) {
  return String(html || "")
    .replace(/<\/?mark>/gi, "**")
    .replace(/<[^>]+>/g, "")
    .replace(/&#x27;/g, "'")
    .replace(/&quot;/g, '"')
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">");
}

function workUrl(lib, hit) {
  const slug = hit.work_slug || slugify(hit.work || "");
  if (!slug) return `${BASE_URL}/`;
  if (lib === "tv") {
    if (hit.season && hit.episode) {
      const ep = `s${String(hit.season).padStart(2, "0")}e${String(hit.episode).padStart(2, "0")}`;
      return `${BASE_URL}/ep/${slug}/${ep}/`;
    }
    return `${BASE_URL}/tv/${slug}/`;
  }
  if (lib === "movie") return `${BASE_URL}/movie/${slug}/`;
  if (lib === "speech") return `${BASE_URL}/ted-talk/${slug}/`;
  if (lib === "book") return `${BASE_URL}/book/${slug}/`;
  return `${BASE_URL}/`;
}

function diagnoseRegister(counts) {
  const tv = Number(counts.tv || 0);
  const mv = Number(counts.movie || 0);
  const sp = Number(counts.speech || 0);
  const bk = Number(counts.book || 0);
  const total = tv + mv + sp + bk;
  if (total === 0) return "No exact attestations in the 4.84M-sentence corpus.";
  const screenPct = Math.round(((tv + mv) / total) * 100);
  const speechPct = Math.round((sp / total) * 100);
  const bookPct = Math.round((bk / total) * 100);
  if (screenPct >= 65) {
    return `Strongly conversational & idiomatic (${screenPct}% in TV/Film dialogue) — natural in everyday spoken English.`;
  }
  if (speechPct >= 45) {
    return `High public-speaking & presentation density (${speechPct}% in TED/Speeches) — ideal for professional, academic, or persuasive talks.`;
  }
  if (bookPct >= 50) {
    return `Predominantly literary/written (${bookPct}% in Books) — sounds formal or narrative; use sparingly in casual chat.`;
  }
  return `Balanced multi-register expression (${screenPct}% TV/Film, ${speechPct}% Speeches, ${bookPct}% Books) — versatile across spoken and written English.`;
}

async function httpJson(url, options = {}) {
  const headers = {
    "User-Agent": UA,
    "Accept": "application/json",
    "Referer": `${BASE_URL}/`,
    ...(options.headers || {}),
  };
  const resp = await fetch(url, { ...options, headers, signal: AbortSignal.timeout(15000) });
  if (!resp.ok) {
    throw new Error(`HTTP ${resp.status} from ${url}`);
  }
  return await resp.json();
}

async function toolSearchCorpus(args) {
  const query = String(args.query || "").trim();
  if (!query) throw new Error("Parameter 'query' is required.");
  const maxPerLib = Math.min(8, Math.max(1, Number(args.max_examples_per_register || 3)));
  const url = `${BASE_URL}/api/star?mode=smart&ctx=1&q=${encodeURIComponent(query)}`;
  const data = await httpJson(url);

  const counts = data.counts || {};
  const total = Number(data.total || counts.all || 0);
  const isMultiWord = query.trim().includes(" ");
  const slug = slugify(query);
  const entryGuess = isMultiWord
    ? `${BASE_URL}/phrase/${slug}/`
    : `${BASE_URL}/word/${slug}/`;
  const searchLink = `${BASE_URL}/search/?q=${encodeURIComponent(query)}`;

  const lines = [];
  lines.push(`# XO English Corpus Results for “${query}”`);
  lines.push(`- **Total Attested Lines**: ${total.toLocaleString("en-US")}`);
  lines.push(`- **Morphological / Pronoun-Slot Engine**: ${data.smart ? "Active (inflections & pronoun slots expanded)" : "Exact match"}`);
  lines.push(`- **Register Diagnosis**: ${diagnoseRegister(counts)}`);
  lines.push("");
  lines.push("## 4-Register Frequency Distribution");
  for (const lib of ["tv", "movie", "speech", "book"]) {
    const n = Number(counts[lib] || 0);
    const pct = total > 0 ? ((n / total) * 100).toFixed(1) : "0.0";
    lines.push(`- **${LIB_LABELS[lib]}**: ${n.toLocaleString("en-US")} lines (${pct}%)`);
  }
  lines.push("");
  lines.push("## Authentic Timestamped Examples");

  const results = Array.isArray(data.results) ? data.results : [];
  let shown = 0;
  for (const block of results) {
    const lib = block.indexUid;
    const hits = Array.isArray(block.hits) ? block.hits.slice(0, maxPerLib) : [];
    if (!hits.length) continue;
    lines.push(`\n### ${LIB_LABELS[lib] || lib}`);
    for (const h of hits) {
      shown++;
      let meta = h.work || "Unknown Work";
      if (h.season && h.episode) {
        meta += ` · S${String(h.season).padStart(2, "0")}E${String(h.episode).padStart(2, "0")}`;
      } else if (h.chapter) {
        meta += ` · Ch.${h.chapter}`;
      }
      if (lib !== "book" && h.start_seconds) {
        meta += ` @ ${fmtTime(h.start_seconds)}`;
      }
      const ctx = h._ctx || {};
      const before = ctx.before?.text ? `…${ctx.before.text} ` : "";
      const center = stripTags(ctx.hit_html || h._formatted?.text || h.text || "");
      const after = ctx.after?.text ? ` ${ctx.after.text}…` : "";
      lines.push(`${shown}. **[${meta}](${workUrl(lib, h)})** (id: \`${h.id}\`, lib: \`${lib}\`)`);
      lines.push(`   > ${before}${center}${after}`);
    }
  }

  lines.push("");
  lines.push("## Direct Reference Links");
  lines.push(`- Live Corpus Search: ${searchLink}`);
  lines.push(`- Reference Entry Page: ${entryGuess}`);
  lines.push(`- Browse Phrasebook & Idioms: ${BASE_URL}/phrasebook/`);

  return lines.join("\n");
}

async function toolSearchWorkQuotes(args) {
  const query = String(args.query || "").trim();
  const work = String(args.work || "").trim();
  const lib = String(args.category || "tv").toLowerCase();
  const limit = Math.min(20, Math.max(1, Number(args.limit || 8)));
  if (! ["tv", "movie", "speech", "book"].includes(lib)) {
    throw new Error("category must be one of: tv, movie, speech, book");
  }
  const qObj = {
    indexUid: lib,
    q: query,
    limit,
    attributesToHighlight: ["text"],
  };
  const filters = [];
  if (work) {
    const escaped = work.replace(/"/g, '\\"');
    if (/^[a-z0-9-]+$/.test(work) && work.includes("-")) {
      filters.push(`work_slug = "${escaped}"`);
    } else {
      filters.push(`work = "${escaped}"`);
    }
  }
  if (args.season) filters.push(`season = ${Number(args.season)}`);
  if (args.episode) filters.push(`episode = ${Number(args.episode)}`);
  if (filters.length) qObj.filter = filters.join(" AND ");

  const data = await httpJson(`${BASE_URL}/api/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ queries: [qObj] }),
  });

  const res = (data.results || [])[0] || {};
  const hits = res.hits || [];
  const est = Number(res.estimatedTotalHits || hits.length || 0);
  const workSlug = (hits[0] && hits[0].work_slug) || slugify(work);
  const catPath = lib === "speech" ? "ted-talk" : lib;

  const out = [];
  out.push(`# Quotes Matching “${query || "*"}”${work ? ` in ${work}` : ""} (${LIB_LABELS[lib]})`);
  out.push(`- **Matching Lines**: ${est.toLocaleString("en-US")}`);
  if (workSlug && work) {
    out.push(`- **Work Hub**: ${BASE_URL}/${catPath}/${workSlug}/`);
  }
  out.push("");
  if (!hits.length) {
    out.push("No matching lines found. Try a shorter keyword or check the work title spelling.");
  } else {
    hits.forEach((h, idx) => {
      let loc = h.work || work;
      if (h.season && h.episode) {
        loc += ` · S${String(h.season).padStart(2, "0")}E${String(h.episode).padStart(2, "0")}`;
      }
      if (lib !== "book" && h.start_seconds) {
        loc += ` @ ${fmtTime(h.start_seconds)}`;
      }
      out.push(`${idx + 1}. **[${loc}](${workUrl(lib, h)})**: ${stripTags(h._formatted?.text || h.text)}`);
    });
  }
  return out.join("\n");
}

async function toolCompareRegisters(args) {
  const phrases = Array.isArray(args.phrases) ? args.phrases.map(p => String(p).trim()).filter(Boolean).slice(0, 5) : [];
  if (phrases.length < 2) {
    throw new Error("Provide 2 to 5 English words or phrases in 'phrases' to compare.");
  }
  const rows = [];
  for (const p of phrases) {
    const d = await httpJson(`${BASE_URL}/api/star?mode=smart&ctx=0&q=${encodeURIComponent(p)}`);
    const c = d.counts || {};
    const tot = Number(d.total || c.all || 0);
    rows.push({ phrase: p, total: tot, counts: c, note: diagnoseRegister(c) });
  }
  const out = [];
  out.push("# Multi-Register English Usage Comparison (XO English 4.84M Corpus)");
  out.push("");
  out.push("| Expression | Total Hits | TV | Film | TED/Speeches | Books | Register Profile |");
  out.push("| --- | ---: | ---: | ---: | ---: | ---: | --- |");
  for (const r of rows) {
    const c = r.counts;
    const link = `[${r.phrase}](${BASE_URL}/search/?q=${encodeURIComponent(r.phrase)})`;
    out.push(`| ${link} | ${r.total.toLocaleString("en-US")} | ${(c.tv || 0).toLocaleString("en-US")} | ${(c.movie || 0).toLocaleString("en-US")} | ${(c.speech || 0).toLocaleString("en-US")} | ${(c.book || 0).toLocaleString("en-US")} | ${r.note} |`);
  }
  out.push("");
  out.push(`Methodology & corpus register study: ${BASE_URL}/research/english-registers-corpus-study/`);
  return out.join("\n");
}

async function toolFindPlayableScenes(args) {
  const queries = Array.isArray(args.queries) ? args.queries.map(q => String(q).trim()).filter(Boolean) : [];
  if (!queries.length) throw new Error("Provide 1-5 short English query phrases in 'queries'.");
  if (!API_KEY) {
    // Graceful zero-key fallback using smart corpus search on TV & Movies
    const primary = queries[0];
    const fallback = await toolSearchCorpus({ query: primary, max_examples_per_register: 3 });
    return (
      `> Note: Running in free zero-key mode (showing timestamped corpus excerpts & web player links). Set \`XO_API_KEY\` (see ${BASE_URL}/docs/api/) to unlock direct 15–180s HLS/MP4 scene streams via \`/api/v1/scenes\`.\n\n` +
      fallback
    );
  }
  const payload = {
    queries: queries.slice(0, 6),
    n: Math.min(5, Math.max(1, Number(args.n || 3))),
    min_seconds: Number(args.min_seconds || 15),
    max_seconds: Math.min(180, Number(args.max_seconds || 180)),
    indexes: ["tv", "movie"],
  };
  const data = await httpJson(`${BASE_URL}/api/v1/scenes`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${API_KEY}`,
    },
    body: JSON.stringify(payload),
  });
  return JSON.stringify(data, null, 2);
}

const TOOLS = [
  {
    name: "search_english_corpus",
    description:
      "Search 4.84M+ authentic English sentences across TV shows, movies, TED talks, and classic books on XO English. Supports morphological & pronoun-slot matching (e.g. 'worth one\\'s while' matches 'worth her while'). Returns 4-register frequency distribution, surrounding dialogue context, exact timestamps, and direct listening/reference links. Works out of the box with no API key.",
    inputSchema: {
      type: "object",
      properties: {
        query: {
          type: "string",
          description: "English word, idiom, phrasal verb, or spoken pattern to look up (e.g. \"go right over one's head\", \"benefit of the doubt\", \"baffle\").",
        },
        max_examples_per_register: {
          type: "integer",
          description: "Maximum examples to return per register (1-8, default 3).",
          default: 3,
        },
      },
      required: ["query"],
    },
  },
  {
    name: "search_work_quotes",
    description:
      "Search exact dialogue lines and timestamps inside a specific TV series, movie, TED talk, or classic book (e.g. work='Gossip Girl', 'Peaky Blinders', 'Suits', 'Friends', 'Pride and Prejudice').",
    inputSchema: {
      type: "object",
      properties: {
        query: {
          type: "string",
          description: "Phrase or keyword to find inside the work.",
        },
        work: {
          type: "string",
          description: "Exact title or slug of the show, movie, talk, or book (e.g. 'Gossip Girl' or 'gossip-girl').",
        },
        category: {
          type: "string",
          enum: ["tv", "movie", "speech", "book"],
          default: "tv",
        },
        season: {
          type: "integer",
          description: "Optional season number (for TV series).",
        },
        episode: {
          type: "integer",
          description: "Optional episode number (for TV series).",
        },
        limit: {
          type: "integer",
          default: 8,
        },
      },
      required: ["query"],
    },
  },
  {
    name: "compare_phrase_registers",
    description:
      "Compare 2 to 5 English synonyms, idioms, or phrases side-by-side across TV dialogue, film, formal speeches, and classic literature to diagnose register (casual vs. formal vs. literary).",
    inputSchema: {
      type: "object",
      properties: {
        phrases: {
          type: "array",
          items: { type: "string" },
          description: "List of 2 to 5 English words or phrases to compare (e.g. ['figure out', 'ascertain', 'get to the bottom of']).",
        },
      },
      required: ["phrases"],
    },
  },
  {
    name: "find_playable_scenes",
    description:
      "Find complete playable TV/movie dialogue scenes (15-180s) for situational English learning. Uses XO_API_KEY (/api/v1/scenes) when configured, or falls back gracefully to timestamped corpus search.",
    inputSchema: {
      type: "object",
      properties: {
        queries: {
          type: "array",
          items: { type: "string" },
          description: "2-5 short English phrases describing the conversational situation (e.g. ['table for two', 'the bill please']).",
        },
        n: {
          type: "integer",
          default: 3,
        },
      },
      required: ["queries"],
    },
  },
];

function send(msg) {
  process.stdout.write(JSON.stringify(msg) + "\n");
}

async function handleMessage(msg) {
  if (!msg || typeof msg !== "object") return;
  const { id, method, params } = msg;

  if (method === "initialize") {
    const clientProto = params?.protocolVersion || "2024-11-05";
    send({
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: clientProto,
        capabilities: { tools: {} },
        serverInfo: SERVER_INFO,
      },
    });
    return;
  }

  if (method === "notifications/initialized" || id === undefined) {
    return;
  }

  if (method === "ping") {
    send({ jsonrpc: "2.0", id, result: {} });
    return;
  }

  if (method === "tools/list") {
    send({ jsonrpc: "2.0", id, result: { tools: TOOLS } });
    return;
  }

  if (method === "tools/call") {
    const name = params?.name;
    const args = params?.arguments || {};
    try {
      let text = "";
      if (name === "search_english_corpus") text = await toolSearchCorpus(args);
      else if (name === "search_work_quotes") text = await toolSearchWorkQuotes(args);
      else if (name === "compare_phrase_registers") text = await toolCompareRegisters(args);
      else if (name === "find_playable_scenes") text = await toolFindPlayableScenes(args);
      else throw new Error(`Unknown tool: ${name}`);

      send({
        jsonrpc: "2.0",
        id,
        result: {
          content: [{ type: "text", text }],
        },
      });
    } catch (err) {
      send({
        jsonrpc: "2.0",
        id,
        result: {
          isError: true,
          content: [{ type: "text", text: `Error: ${err.message || String(err)}` }],
        },
      });
    }
    return;
  }

  send({
    jsonrpc: "2.0",
    id,
    error: { code: -32601, message: `Method not found: ${method}` },
  });
}

// Optional CLI quick-test mode: `node bin/xoenglish-mcp.mjs --demo "worth one's while"`
if (process.argv.includes("--demo")) {
  const idx = process.argv.indexOf("--demo");
  const q = process.argv[idx + 1] || "go right over one's head";
  toolSearchCorpus({ query: q })
    .then(out => {
      console.log(out);
      process.exit(0);
    })
    .catch(err => {
      console.error(err);
      process.exit(1);
    });
} else {
  const rl = readline.createInterface({ input: process.stdin, terminal: false });
  let queue = Promise.resolve();
  rl.on("line", line => {
    const trimmed = line.trim();
    if (!trimmed) return;
    try {
      const parsed = JSON.parse(trimmed);
      queue = queue.then(() => handleMessage(parsed)).catch(() => {});
    } catch {
      // Ignore malformed lines on stdio
    }
  });
}

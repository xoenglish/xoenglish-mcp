# XO English MCP Server & AI Agent Skill

[![Website](https://img.shields.io/badge/Corpus-xoenglish.com-0369a1)](https://www.xoenglish.com/)
[![npm version](https://img.shields.io/npm/v/xoenglish-mcp?color=cb3837&logo=npm)](https://www.npmjs.com/package/xoenglish-mcp)
[![PyPI version](https://img.shields.io/pypi/v/xoenglish-mcp?color=3775a9&logo=pypi&logoColor=white)](https://pypi.org/project/xoenglish-mcp/)
[![Sentences](https://img.shields.io/badge/Indexed_Lines-4.84M%2B-0ea5e9)](https://www.xoenglish.com/corpus/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://github.com/xoenglish/xoenglish-mcp/blob/main/LICENSE)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero_(Node_18%2B_%7C_Python_3.8%2B)-8b5cf6)](https://github.com/xoenglish/xoenglish-mcp)
[![Glama MCP Server](https://glama.ai/mcp/servers/xoenglish/xoenglish-mcp/badges/score.svg)](https://glama.ai/mcp/servers/xoenglish/xoenglish-mcp)

> Browse and test this server on Glama: [xoenglish/xoenglish-mcp](https://glama.ai/mcp/servers/xoenglish/xoenglish-mcp) — inspect its tools and quality score, or try it online with MCP Inspector.

**Give Claude, ChatGPT, Cursor, Windsurf, and AI language tutors instant access to 4.84M+ authentic, timestamped English sentences across TV shows, movies, TED talks, and classic books.**

Most AI language prompts and subtitle-clip tools suffer from two blind spots:
1. **Literal string matching fails on real English idioms**: Searching `worth one's while` or `pull oneself up by one's bootstraps` misses `worth her while` or `pulled himself up`.
2. **Single-medium subtitle tools hide register**: Hearing a phrase in a 1990s crime film doesn't tell an ESL learner or writer whether it belongs in casual conversation, a boardroom keynote, or 19th-century fiction.

**`xoenglish-mcp`** connects any MCP client or AI agent directly to **[XO English](https://www.xoenglish.com/)**:
- **4-Register Frequency Distribution**: Side-by-side counts and percentages across **TV Series**, **Movies**, **Speeches & TED Talks**, and **Classic Literature** ([methodology & corpus study](https://www.xoenglish.com/research/english-registers-corpus-study/)).
- **Inflection & Pronoun-Slot Engine (`xo-search-v3`)**: Automatically expands verb inflections and dictionary placeholders (`one's`, `oneself`, `somebody`, `something`) in ~3 ms.
- **Exact Episode & Second Timestamps**: Jumps straight to the scene (`Billions · S01E04 @ 27:59`, `Gossip Girl · S02E01 @ 38:03`) with surrounding dialogue context (`before` / `after` turns) and listening links.
- **Zero Dependencies & Zero Config**: Runs out of the box on standard **Node.js 18+** or **Python 3.8+** with **no API key required** for core corpus & register tools (optional `XO_API_KEY` unlocks 15–180s HLS/MP4 video scene streams via the [XO English Partner API](https://www.xoenglish.com/docs/api/)).

---

## Live Example

Ask your AI assistant:
> *"How do native speakers actually use 'give someone the benefit of the doubt'? Is it casual or formal, and can you show me real TV/movie scenes?"*

`xoenglish-mcp` queries the 4.84M-sentence corpus and returns:
- **Register Diagnosis**: Conversational & cross-register idiomatic English with exact distribution across TV, Film, Speeches, and Books.
- **Timestamped Dialogue**: Verbatim lines such as *Gossip Girl · S01E16 @ 32:30* (*"I'm gonna do something out of character and give you the benefit of the doubt."*) with surrounding lines and direct links to [give someone the benefit of the doubt](https://www.xoenglish.com/phrase/give-someone-the-benefit-of-the-doubt/).

---

## Quick Start (MCP Server)

### Option A: Zero-Install via `npx` (Node.js 18+)

Add to your `claude_desktop_config.json`, Cursor `.cursor/mcp.json`, or Windsurf MCP settings:

```json
{
  "mcpServers": {
    "xoenglish": {
      "command": "npx",
      "args": ["-y", "xoenglish-mcp"]
    }
  }
}
```

### Option B: Zero-Install via `uvx` / `pipx` (Python 3.8+, Zero Dependencies)

```json
{
  "mcpServers": {
    "xoenglish": {
      "command": "uvx",
      "args": ["xoenglish-mcp"]
    }
  }
}
```

Or run directly from source with Python stdlib only (no `pip` packages needed):

```bash
git clone https://github.com/xoenglish/xoenglish-mcp.git
python /path/to/xoenglish-mcp/src/xoenglish_mcp/server.py
```

*(Optional: Add `"env": { "XO_API_KEY": "your_key" }` to unlock 15–180s playable scene streams via `/api/v1/scenes`. Request a key or view docs at [xoenglish.com/docs/api](https://www.xoenglish.com/docs/api/).)*

---

## Universal Agent Skill (ChatGPT, Claude Code, Codex, Cursor, Antigravity)

If you use an agent environment that loads `SKILL.md` bundles instead of stdio MCP servers:

1. **Download Zip**: Grab [`xoenglish-skill.zip`](https://github.com/xoenglish/xoenglish-mcp/releases/download/v1.0.1/xoenglish-skill.zip) and import it into ChatGPT Skills or Claude Skills.
2. **Or Copy Folder**: Copy [`skills/xoenglish/SKILL.md`](https://github.com/xoenglish/xoenglish-mcp/blob/main/skills/xoenglish/SKILL.md) into your workspace `.claude/skills/xoenglish/SKILL.md`, `.agents/skills/xoenglish/SKILL.md`, or `~/.gemini/antigravity/skills/xoenglish/SKILL.md`.

---

## Available MCP Tools

| Tool | API Key Required? | What It Does |
| --- | :---: | --- |
| `search_english_corpus` | **No** | Searches 4.84M+ lines across TV, Movies, TED/Speeches, and Books with morphological/pronoun-slot matching, 4-register distribution, surrounding dialogue context, and direct listening URLs. |
| `search_work_quotes` | **No** | Searches dialogue lines and exact `MM:SS` timestamps inside a specific TV series, film, TED talk, or novel (e.g., [Gossip Girl](https://www.xoenglish.com/tv/gossip-girl/), [Peaky Blinders](https://www.xoenglish.com/tv/peaky-blinders/), [Pride and Prejudice](https://www.xoenglish.com/book/pride-and-prejudice/)). |
| `compare_phrase_registers` | **No** | Compares 2–5 synonyms or expressions side-by-side (e.g., `["figure out", "ascertain", "get to the bottom of"]`) across all 4 registers to prevent register mismatch. |
| `find_playable_scenes` | Optional (`XO_API_KEY`) | Retrieves complete 15–180s playable conversational scenes for situational English practice (gracefully falls back to free timestamped search if unset). |

---

## CLI Demo

Test either runtime directly from your terminal:

```bash
# Node.js
node ./bin/xoenglish-mcp.mjs --demo "worth one's while"

# Python
python ./src/xoenglish_mcp/server.py --demo "go right over one's head"
```

---

## Explore the Open Web Corpus

- **Live Search Engine**: [https://www.xoenglish.com/](https://www.xoenglish.com/)
- **Free Interactive Corpus Micro-Tools (No Sign-Up)**: [All Tools](https://www.xoenglish.com/tools/) · [Formal vs. Informal Register Checker](https://www.xoenglish.com/tools/register-checker/) · [Business vs. Casual Tone Comparator](https://www.xoenglish.com/tools/business-vs-casual-english/) · [30s Daily Register Challenge](https://www.xoenglish.com/tools/register-quiz/) · [Phrasal Verb & Pronoun-Slot Finder](https://www.xoenglish.com/tools/phrasal-verb-finder/) · [IELTS Speaking Clip Finder](https://www.xoenglish.com/tools/ielts-speaking-clips/) · [25 TV Shows Explorer](https://www.xoenglish.com/tools/tv-show-english-explorer/)
- **English Idioms & Phrasal Verbs (2,653+ Entries)**: [https://www.xoenglish.com/phrasebook/](https://www.xoenglish.com/phrasebook/) · [Practical Spoken Expressions](https://www.xoenglish.com/expressions/) · [Spoken Study Packs (`/pack/`)](https://www.xoenglish.com/pack/)
- **Exam Vocabulary (IELTS, TOEFL, GRE, BEC, CET)**: [https://www.xoenglish.com/browse/exam-vocab/](https://www.xoenglish.com/browse/exam-vocab/)
- **Free ESL & TESOL Teacher Worksheets & Embeds**: [https://www.xoenglish.com/teachers/](https://www.xoenglish.com/teachers/)
- **2026 Video & Corpus Tool Benchmarks**: [https://www.xoenglish.com/compare/](https://www.xoenglish.com/compare/) ([PlayPhrase.me Alternatives](https://www.xoenglish.com/compare/playphrase-me-alternatives/))
- **Corpus Linguistics Research Hub**: [https://www.xoenglish.com/research/](https://www.xoenglish.com/research/) · [4.84M Register Study](https://www.xoenglish.com/research/english-registers-corpus-study/) · Series Studies: [Friends](https://www.xoenglish.com/research/friends-english-corpus-analysis/) · [Modern Family](https://www.xoenglish.com/research/modern-family-english-corpus-analysis/) · [Suits](https://www.xoenglish.com/research/suits-english-corpus-analysis/) · [Young Sheldon](https://www.xoenglish.com/research/young-sheldon-english-corpus-analysis/) · [Gossip Girl](https://www.xoenglish.com/research/gossip-girl-english-corpus-analysis/)
- **Open Research Paper & CC BY 4.0 Replication Dataset**: [Register Stratification & Open-Slot Idiom Retrieval (2026)](https://xoenglish.github.io/exam-vocab-register-study/) · Figshare DOI [`10.6084/m9.figshare.35444551`](https://doi.org/10.6084/m9.figshare.35444551) · KCWorks DOI [`10.17613/5zthy-eaf47`](https://doi.org/10.17613/5zthy-eaf47) · Zenodo DOI [`10.5281/zenodo.25446315`](https://doi.org/10.5281/zenodo.25446315)
- **Developer, API & Agent Ecosystem**: [Developer Hub](https://www.xoenglish.com/docs/) · [Partner API](https://www.xoenglish.com/docs/api/) · [Browser Extensions](https://www.xoenglish.com/extensions/) ([Official Chrome Web Store](https://chromewebstore.google.com/detail/xo-english-hear-words-idi/alcfgnaigjjepibngnjcgfipocbhmpko)) · [OpenAPI GPT Schema](https://www.xoenglish.com/openapi-gpt.json) · [llms.txt](https://www.xoenglish.com/llms.txt) · [Partners & Ecosystem](https://www.xoenglish.com/partners/)
- **Localized Guides (9 Languages)**: [繁體中文](https://www.xoenglish.com/zh-hant/) · [日本語](https://www.xoenglish.com/ja/) · [한국어](https://www.xoenglish.com/ko/) · [Español](https://www.xoenglish.com/es/) · [Português](https://www.xoenglish.com/pt/) · [Deutsch](https://www.xoenglish.com/de/) · [Français](https://www.xoenglish.com/fr/) · [العربية](https://www.xoenglish.com/ar/)

## License

[MIT](https://github.com/xoenglish/xoenglish-mcp/blob/main/LICENSE) © [XO English](https://www.xoenglish.com/)

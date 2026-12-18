# MCP & Agent Skill Directories — 10-Minute Submission Checklist (DR 70–96 Backlinks)

Once `xoenglish-mcp` is pushed to GitHub (`https://github.com/<owner>/xoenglish-mcp`), submit the GitHub repository URL to these **7 high-authority MCP & Agent registries** — every single one indexes your `README.md` (with all contextual links to `https://www.xoenglish.com/`, `/phrasebook/`, `/expressions/`, `/research/english-registers-corpus-study/`, `/docs/api/`) on Google within 24–72 hours, with **zero Reddit-style new-account blocks**:

---

## 1. Smithery.ai (DR 74 — Automated Build via `smithery.yaml`)
- **Submit URL**: `https://smithery.ai/new`
- **What to enter**: Paste your GitHub repo URL (`https://github.com/<owner>/xoenglish-mcp`).
- **Why it passes automatically**: `smithery.yaml` is already pre-configured at the root of this repo with zero-key default startup (`node bin/xoenglish-mcp.mjs`).

## 2. Glama.ai MCP Directory (DR 76 — Automated Verification via `glama.json`)
- **Submit URL**: `https://glama.ai/mcp/servers` -> click **Add Server**
- **What to enter**: Paste `https://github.com/<owner>/xoenglish-mcp` (remember to match `"maintainers"` in `glama.json` to your GitHub username).
- **SEO Value**: Creates a dedicated, Google-indexed `glama.ai/mcp/servers/...` tool page rendering your full `README.md` links to `xoenglish.com`.

## 3. MCP.so (DR 72 — Largest Open MCP Directory)
- **Submit URL**: `https://mcp.so/submit`
- **Fields**:
  - **Name**: `XO English Corpus MCP`
  - **Repository URL**: `https://github.com/<owner>/xoenglish-mcp`
  - **Homepage / Website**: `https://www.xoenglish.com/`
  - **Category**: `Education` / `Search` / `Knowledge & Memory`
  - **Short Description**: `Search 4.77M+ authentic timestamped English lines across TV shows, movies, TED talks, and books with 4-register distribution and pronoun-slot matching.`

## 4. PulseMCP (DR 69 — Weekly Newsletter + Google-Indexed Directory)
- **Submit URL**: `https://www.pulsemcp.com/submit`
- **What to enter**: Paste the GitHub repo URL + `https://www.xoenglish.com/`.

## 5. Official `modelcontextprotocol/servers` & `punkpeye/awesome-mcp-servers` (DR 96 GitHub PRs)
- **Target Repo**: `https://github.com/punkpeye/awesome-mcp-servers` (60,000+ stars!)
- **PR Entry Line (under `Education` or `Search & Data Extraction`)**:
  ```markdown
  - [speaktosi/xoenglish-mcp](https://github.com/speaktosi/xoenglish-mcp) 🐍 📇 ☁️ - Search 4.77M+ timestamped English sentences across TV shows, movies, TED talks, and classic books on [XO English](https://www.xoenglish.com/) with 4-register frequency distribution and morphological idiom matching.
  ```

## 6. Open-Source `npm` Registry (`npmjs.com` — DR 94 Dofollow Homepage Link!)
- If you run `npm publish` inside `xoenglish-mcp/`, **`https://www.npmjs.com/package/xoenglish-mcp`** automatically displays your clickable **`Homepage: xoenglish.com`** and **`Repository`** links in the right sidebar + renders the entire `README.md` on an ultra-high-authority DR 94 domain that Google crawls hourly!

## 7. Python Package Index (`pypi.org` — DR 93 Project URLs Sidebar!)
- Running `python -m build` & `twine upload dist/*.whl dist/*.tar.gz` creates **`https://pypi.org/project/xoenglish-mcp/`**, putting **4 clean sidebar links** (`Homepage`, `Documentation`, `Research`, `Phrasebook` -> `xoenglish.com`) on `pypi.org` (DR 93)!

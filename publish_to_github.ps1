# One-Click GitHub Repository + SEO Homepage + Topics + v1.0.0 Release Publisher
# Run inside PowerShell: .\publish_to_github.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$OrgRepo = "xoenglish/xoenglish-mcp"
$Homepage = "https://www.xoenglish.com/"
$Description = "Zero-dependency MCP Server & AI Agent Skill for XO English — search 4.77M+ authentic timestamped English sentences across TV shows, movies, TED talks, and books with 4-register distribution."

if (-not (Test-Path ".git")) {
    git init -b main
}
git add -A
git status --short
$hasCommit = git rev-parse --verify HEAD 2>$null
if (-not $hasCommit) {
    git commit -m "feat: initial release of xoenglish-mcp server & universal agent skill (v1.0.0)"
}

Write-Host "Updating Organization profile metadata for xoenglish ..."
gh api --method PATCH /orgs/xoenglish -f blog="$Homepage" -f email="support@xoenglish.com" -f name="XO English" -f description="4.77M+ Timestamped Multi-Register English Corpus (TV, Film, Speeches & Books)" 2>$null | Out-Null

Write-Host "Creating public GitHub repository $OrgRepo with homepage $Homepage ..."
gh repo create $OrgRepo --public --source=. --remote=origin --description $Description --homepage $Homepage --push

$OwnerRepo = (gh repo view --json nameWithOwner -q ".nameWithOwner").Trim()
Write-Host "Configuring 14 high-intent GitHub SEO topics on $OwnerRepo ..."
$Topics = @(
    "mcp",
    "mcp-server",
    "model-context-protocol",
    "agent-skills",
    "claude-skills",
    "english-learning",
    "corpus-linguistics",
    "esl",
    "idioms",
    "movie-quotes",
    "spoken-english",
    "language-learning",
    "subtitles",
    "claude-desktop"
)
foreach ($t in $Topics) {
    gh repo edit $OwnerRepo --add-topic $t | Out-Null
}

if (Test-Path ".\dist\xoenglish-skill.zip") {
    Write-Host "Creating v1.0.0 GitHub Release with xoenglish-skill.zip ..."
    gh release create v1.0.0 ".\dist\xoenglish-skill.zip" --title "v1.0.0 — XO English MCP Server & Universal Agent Skill" --notes "Initial stable release: zero-dependency Node.js 18+ & Python 3.8+ MCP server + downloadable Skill bundle for ChatGPT, Claude, Cursor, Windsurf, and Antigravity. Powered by https://www.xoenglish.com/ (4.77M+ timestamped sentences across TV, Film, TED Talks, and Books)."
}

Write-Host "SUCCESS! Live repository: https://github.com/$OwnerRepo"

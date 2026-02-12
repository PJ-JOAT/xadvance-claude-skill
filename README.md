# XSearch - X/Twitter Intelligence for Claude Code

> Turn Claude Code into a real-time X/Twitter research assistant. Search tweets, analyze profiles, track trends, and extract insights — all from your terminal.

---

## The Problem

Developers and researchers working in the terminal need quick access to X/Twitter data — trending conversations, user sentiment, breaking news, or competitor activity. The official X API is expensive ($100+/month for basic access), rate-limited, and requires complex OAuth setup. Switching between your IDE and a browser breaks your flow.

**XSearch solves this.** It gives Claude Code direct, read-only access to X/Twitter through [Bird CLI](https://github.com/nicholasgasior/bird-cli), using your existing browser session — no paid API required.

## Why XSearch?

| Without XSearch | With XSearch |
|---|---|
| Switch to browser, search X manually, copy-paste results | `/xsearch search for tweets about AI agents` |
| Pay $100+/month for X API access | Free — uses your existing browser session |
| Write custom scripts to parse API responses | Get structured, analyzed results with insights |
| Lose context switching between tools | Stay in your terminal, stay in flow |
| Raw data with no analysis | AI-powered summaries, sentiment analysis, and follow-up suggestions |

## What It Does

XSearch is a **Claude Code skill** that acts as a bridge between Claude's AI capabilities and X/Twitter's data. When you invoke `/xsearch`, Claude:

1. **Authenticates** using your browser session cookies (secure, no tokens exposed in logs)
2. **Executes** the appropriate Bird CLI command based on your natural language request
3. **Analyzes** the raw JSON results and presents structured findings with actionable insights

### Supported Commands

| Command | What It Does | Example Use Case |
|---|---|---|
| `search` | Search tweets by keyword or phrase | Market research, trend tracking |
| `read` | Fetch a single tweet by ID or URL | Deep-dive into a specific post |
| `thread` | Show full conversation thread | Follow complex discussions |
| `replies` | List replies to a tweet | Gauge community reaction |
| `user-tweets` | Get tweets from a user's timeline | Competitor monitoring |
| `mentions` | Find tweets mentioning a user | Brand monitoring |
| `home` | Get your home timeline (For You feed) | Stay current on your feed |
| `bookmarks` | Get your bookmarked tweets | Review saved content |
| `likes` | Get your liked tweets | Revisit liked content |
| `following` | Get users you follow | Network analysis |
| `followers` | Get your followers | Audience insights |
| `about` | Get user profile/account info | Profile research |
| `news` | Fetch trending topics and news | Real-time trend detection |
| `whoami` | Show authenticated account | Verify your session |
| `lists` | Get your Twitter lists | Organize your feeds |
| `list-timeline` | Get tweets from a list | Curated topic monitoring |

## How It Works

XSearch uses a **3-step workflow architecture** that separates concerns cleanly:

```
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│   Step 1: Auth &    │     │   Step 2: Command   │     │   Step 3: Result    │
│   Command Routing   │────>│     Execution       │────>│     Analysis        │
│                     │     │                     │     │                     │
│ - Verify tokens     │     │ - Build CLI command │     │ - Parse JSON output │
│ - Route user intent │     │ - Execute via Bash  │     │ - Extract insights  │
│ - Select command    │     │ - Handle errors     │     │ - Suggest follow-ups│
└─────────────────────┘     └─────────────────────┘     └─────────────────────┘
```

**Under the hood:** Bird CLI uses your browser session cookies (`auth_token` + `ct0`) to access X/Twitter's internal GraphQL API — the same API the web app uses. This means you get the same data you'd see in your browser, with no paid API subscription needed.

### Workflow Framework

XSearch is built on a reusable **workflow orchestration framework** (`skills/lib/workflow/`) that provides:

- **Step sequencing** — Define multi-step workflows with clear progression
- **Prompt assembly** — Build structured prompts with headers, instructions, and invoke directives
- **Sub-agent dispatch** — Spawn parallel or sequential sub-agents for complex tasks
- **Template expansion** — Variable substitution for dynamic command generation

This framework can be extended to build other Claude Code skills beyond X/Twitter.

## Quick Start

### Prerequisites

**1. Install Bird CLI**

```bash
npm install -g @steipete/bird
```

**2. Get Your Authentication Tokens**

1. Open [x.com](https://x.com) in your browser and log in
2. Open DevTools (`F12`) → **Application** tab → **Cookies** → `x.com`
3. Copy the values of `auth_token` and `ct0`
4. Add to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.):

```bash
export BIRD_AUTH_TOKEN='your_auth_token_value'
export BIRD_CT0='your_ct0_value'
```

> Tokens persist for weeks/months. The `ct0` token may rotate, but Bird handles refresh automatically.

**3. Verify Setup**

```bash
bird whoami --auth-token "$BIRD_AUTH_TOKEN" --ct0 "$BIRD_CT0" --plain
```

### Install the Skill

```bash
# Create skill directories
mkdir -p ~/.claude/skills/xsearch
mkdir -p ~/.claude/skills/scripts

# Copy the skill manifest
cp SKILL.md ~/.claude/skills/xsearch/SKILL.md

# Copy the Python scripts
cp -r skills/ ~/.claude/skills/scripts/
```

### Use It

Open Claude Code and type:

```
/xsearch search for tweets about Claude AI
```

That's it. Claude handles the rest.

## Usage Examples

```bash
# Search for tweets on a topic
/xsearch search for tweets about AI agents

# Check what someone is posting
/xsearch show me @anthropic's recent tweets

# Read a specific tweet or thread
/xsearch read this tweet https://x.com/user/status/123456

# See what's trending right now
/xsearch what's trending right now

# Research a user's profile
/xsearch tell me about @elonmusk

# Check who someone follows
/xsearch who does @sama follow

# Get your bookmarks
/xsearch show my bookmarked tweets

# Monitor mentions of a brand
/xsearch find tweets mentioning @OpenAI
```

## Project Structure

```
xsearch-skill/
├── README.md                              # This file
├── SKILL.md                               # Claude Code skill manifest
├── .gitignore
└── skills/
    ├── __init__.py                        # Package init
    ├── lib/                               # Reusable workflow framework
    │   ├── __init__.py
    │   └── workflow/
    │       ├── __init__.py
    │       ├── core.py                    # Workflow & StepDef definitions
    │       └── prompts/
    │           ├── __init__.py
    │           ├── step.py                # Step output assembly
    │           ├── subagent.py            # Sub-agent dispatch patterns
    │           └── file.py                # File content embedding
    └── xsearch/
        ├── __init__.py
        └── xsearch.py                    # Main orchestrator (commands, prompts, routing)
```

## Security

- **Tokens never exposed** — Auth tokens are passed via shell variable expansion (`$BIRD_AUTH_TOKEN`) so they never appear in command output or logs
- **Read-only access** — Only read operations are supported. No tweeting, replying, following, or unfollowing
- **No hardcoded secrets** — Tokens are never stored in code or displayed in skill output
- **Browser session based** — Uses your existing authenticated session, no OAuth app registration needed

## Use Cases

- **Market Research** — Track real-time conversations about your product, competitors, or industry
- **Trend Analysis** — Monitor emerging topics and sentiment shifts as they happen
- **Developer Relations** — Keep tabs on community feedback and developer discussions
- **Content Research** — Find high-performing content and engagement patterns in your niche
- **Network Analysis** — Map influencer connections and community structures
- **News Monitoring** — Get breaking news and trending stories without leaving your workflow
- **Due Diligence** — Research individuals or companies through their public social activity

## License

MIT

# XSearch

A Claude Code skill for searching and retrieving X/Twitter data using [Bird CLI](https://github.com/nicholasgasior/bird-cli).

## What It Does

XSearch gives Claude Code read-only access to X/Twitter through Bird CLI (`@steipete/bird`). It can search tweets, read threads, view user profiles, check timelines, and retrieve trending topics -- all without needing the paid X API.

### Supported Commands

| Command          | Description                                |
| ---------------- | ------------------------------------------ |
| `search`         | Search for tweets by query                 |
| `read`           | Fetch a single tweet by ID or URL          |
| `thread`         | Show full conversation thread              |
| `replies`        | List replies to a tweet                    |
| `user-tweets`    | Get tweets from a user's timeline          |
| `mentions`       | Find tweets mentioning a user              |
| `home`           | Get your home timeline (For You feed)      |
| `bookmarks`      | Get your bookmarked tweets                 |
| `likes`          | Get your liked tweets                      |
| `following`      | Get users you follow                       |
| `followers`      | Get your followers                         |
| `about`          | Get user profile / account info            |
| `news`           | Fetch trending topics and news             |
| `whoami`         | Show authenticated account                 |
| `lists`          | Get your Twitter lists                     |
| `list-timeline`  | Get tweets from a list                     |

## How It Works

3-step command-router workflow:

1. **Auth Validation** -- Verifies `BIRD_AUTH_TOKEN` and `BIRD_CT0` environment variables via `bird whoami`, then routes to the appropriate command based on the user's request
2. **Command Execution** -- Builds and runs the Bird CLI command with `--json` flag for structured output
3. **Result Analysis** -- Parses JSON output and presents structured findings with key insights and suggested follow-ups

Bird CLI uses browser session cookies (`auth_token` + `ct0`) to access X/Twitter's internal GraphQL API. This is the same API the web app uses.

## Prerequisites

### 1. Install Bird CLI

```bash
npm install -g @steipete/bird
```

Verify installation:

```bash
bird --version
```

### 2. Get Authentication Tokens

1. Open [x.com](https://x.com) in your browser and log in
2. Open DevTools (`F12`) → **Application** tab → **Cookies** → `x.com`
3. Copy the values of the `auth_token` and `ct0` cookies
4. Set environment variables:

```bash
export BIRD_AUTH_TOKEN='your_auth_token_value'
export BIRD_CT0='your_ct0_value'
```

> Auth tokens persist for weeks/months. The `ct0` token may rotate but Bird handles refresh.

### 3. Verify Setup

```bash
bird whoami --auth-token "$BIRD_AUTH_TOKEN" --ct0 "$BIRD_CT0" --plain
```

## Installation as Claude Code Skill

Copy the `SKILL.md` file to your Claude Code skills directory:

```bash
# Create the skill directory
mkdir -p ~/.claude/skills/xsearch

# Copy the skill manifest
cp SKILL.md ~/.claude/skills/xsearch/SKILL.md

# Copy the Python scripts
cp -r skills/ ~/.claude/skills/scripts/
```

Then invoke with `/xsearch` in Claude Code followed by your request (e.g., "search for tweets about AI agents").

## Usage Examples

Once installed, use natural language with `/xsearch`:

- `/xsearch search for tweets about Claude AI`
- `/xsearch show me @anthropic's recent tweets`
- `/xsearch read this tweet https://x.com/user/status/123456`
- `/xsearch what's trending right now`
- `/xsearch who does @elonmusk follow`

## Project Structure

```
xsearch-skill/
├── README.md                              # This file
├── SKILL.md                               # Claude Code skill manifest
├── .gitignore
└── skills/
    ├── __init__.py
    ├── lib/                               # Shared workflow framework
    │   ├── __init__.py
    │   └── workflow/
    │       ├── __init__.py
    │       ├── core.py                    # Workflow, StepDef definitions
    │       └── prompts/
    │           ├── __init__.py
    │           ├── step.py                # format_step() - step output assembly
    │           ├── subagent.py            # Sub-agent dispatch building blocks
    │           └── file.py                # File content embedding
    └── xsearch/
        ├── __init__.py
        └── xsearch.py                    # Main orchestrator (commands, prompts, routing)
```

## Security

- Auth tokens are passed via shell variable expansion (`$BIRD_AUTH_TOKEN`) so they never appear in command output or logs
- Only read-only commands are supported -- no tweeting, replying, following, or unfollowing
- Tokens are never hardcoded or displayed in skill output

## License

MIT

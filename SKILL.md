---
name: xsearch
description: Search and retrieve X/Twitter data using Bird CLI. Read tweets, threads, user profiles, search results, timelines, and trending topics. Requires BIRD_AUTH_TOKEN and BIRD_CT0 environment variables.
---

# XSearch

When this skill activates, IMMEDIATELY invoke the script. The script IS the workflow.

Invoke:

<invoke working-dir=".claude/skills/scripts" cmd="python3 -m skills.xsearch.xsearch --step 1" />

## Arguments

| Argument    | Required | Default | Description                                                                                                                                                                              |
| ----------- | -------- | ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--step`    | Yes      | None    | The workflow step to execute (1-3)                                                                                                                                                       |
| `--command` | No       | None    | Bird CLI command: `search`, `read`, `thread`, `replies`, `user-tweets`, `mentions`, `home`, `bookmarks`, `likes`, `following`, `followers`, `about`, `news`, `whoami`, `lists`, `list-timeline` |

## Prerequisites

Requires Bird CLI (`npm install -g @steipete/bird`) and two environment variables:
- `BIRD_AUTH_TOKEN` - Twitter auth_token cookie from browser
- `BIRD_CT0` - Twitter ct0 cookie from browser

Do NOT explore or analyze first. Run the script and follow its output.

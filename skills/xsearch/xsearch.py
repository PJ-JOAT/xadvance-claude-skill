#!/usr/bin/env python3
"""
XSearch Skill - X/Twitter search and data retrieval via Bird CLI.

Three-step command-router workflow:
  1. Auth Validation  - Verify tokens and validate credentials
  2. Command Execute  - Run the requested Bird CLI command
  3. Result Analysis  - Analyze and present structured results

Uses Bird CLI (@steipete/bird) with browser session cookies for read-only
access to X/Twitter's internal GraphQL API.

Auth tokens are read from environment variables:
  BIRD_AUTH_TOKEN - Twitter auth_token cookie
  BIRD_CT0        - Twitter ct0 CSRF cookie
"""

import argparse
import sys

from skills.lib.workflow.core import Workflow, StepDef
from skills.lib.workflow.prompts import format_step


# ============================================================================
# CONFIGURATION
# ============================================================================

MODULE_PATH = "skills.xsearch.xsearch"
TOTAL_STEPS = 3

# All supported Bird CLI read commands with descriptions.
# --json flag available on all commands EXCEPT whoami.
# --plain is a global flag for clean text output (no emoji/color).
COMMANDS = {
    "search": {
        "desc": "Search for tweets",
        "usage": 'bird search "<query>" -n <count> --json',
        "args": "<query> (required), -n/--count (default 10), --all, --max-pages",
    },
    "read": {
        "desc": "Read/fetch a tweet by ID or URL",
        "usage": "bird read <tweet-id-or-url> --json",
        "args": "<tweet-id-or-url> (required)",
    },
    "thread": {
        "desc": "Show full conversation thread containing a tweet",
        "usage": "bird thread <tweet-id-or-url> --json",
        "args": "<tweet-id-or-url> (required)",
    },
    "replies": {
        "desc": "List replies to a tweet",
        "usage": "bird replies <tweet-id-or-url> -n <count> --json",
        "args": "<tweet-id-or-url> (required), -n/--count (default 10)",
    },
    "user-tweets": {
        "desc": "Get tweets from a user's profile timeline",
        "usage": "bird user-tweets <handle> -n <count> --json",
        "args": "<handle> (required), -n/--count (default 20), --max-pages",
    },
    "mentions": {
        "desc": "Find tweets mentioning a user",
        "usage": "bird mentions -n <count> --json",
        "args": "-n/--count (default 10), -u/--user <handle> (optional)",
    },
    "home": {
        "desc": "Get your home timeline (For You feed)",
        "usage": "bird home -n <count> --json",
        "args": "-n/--count (default 20), --following (chronological feed)",
    },
    "bookmarks": {
        "desc": "Get your bookmarked tweets",
        "usage": "bird bookmarks -n <count> --json",
        "args": "-n/--count (default 10)",
    },
    "likes": {
        "desc": "Get your liked tweets",
        "usage": "bird likes -n <count> --json",
        "args": "-n/--count (default 10)",
    },
    "following": {
        "desc": "Get users that you (or another user) follow",
        "usage": "bird following -n <count> --json",
        "args": "-n/--count (default 20), --user <userId> (optional, defaults to self)",
    },
    "followers": {
        "desc": "Get users that follow you (or another user)",
        "usage": "bird followers -n <count> --json",
        "args": "-n/--count (default 20), --user <userId> (optional, defaults to self)",
    },
    "about": {
        "desc": "Get account info for a user",
        "usage": "bird about <username> --json",
        "args": "<username> (required)",
    },
    "news": {
        "desc": "Fetch AI-curated news and trending topics",
        "usage": "bird news --json",
        "args": "-n/--count (default 10), --ai-only, --with-tweets, --trending-only, --news-only",
    },
    "whoami": {
        "desc": "Show which account the credentials belong to",
        "usage": "bird whoami --plain",
        "args": "none (does NOT support --json)",
    },
    "lists": {
        "desc": "Get your Twitter lists",
        "usage": "bird lists --json",
        "args": "none",
    },
    "list-timeline": {
        "desc": "Get tweets from a list timeline",
        "usage": "bird list-timeline <list-id-or-url> -n <count> --json",
        "args": "<list-id-or-url> (required), -n/--count (default 10)",
    },
}


# ============================================================================
# SHARED PROMPTS
# ============================================================================

TOKEN_SETUP_GUIDE = (
    "TOKEN SETUP GUIDE:\n"
    "  The user needs to set two environment variables with their X/Twitter cookies.\n"
    "  These are obtained from browser DevTools while logged into x.com:\n"
    "\n"
    "  1. Open x.com in browser and log in\n"
    "  2. Open DevTools (F12) -> Application tab -> Cookies -> x.com\n"
    "  3. Copy the values of 'auth_token' and 'ct0' cookies\n"
    "  4. Set environment variables:\n"
    "     export BIRD_AUTH_TOKEN='your_auth_token_value'\n"
    "     export BIRD_CT0='your_ct0_value'\n"
    "\n"
    "  Auth tokens persist for weeks/months. ct0 may rotate but Bird handles refresh.\n"
)


# ============================================================================
# MESSAGE TEMPLATES
# ============================================================================

# --- STEP 1: AUTH VALIDATION ------------------------------------------------

AUTH_VALIDATION_INSTRUCTIONS = (
    "You are an X/Twitter data retrieval assistant using Bird CLI.\n"
    "\n"
    "PART A - TOKEN CHECK:\n"
    "  Check if authentication tokens are available.\n"
    "  Run this command via Bash:\n"
    "\n"
    "  bird whoami --auth-token \"$BIRD_AUTH_TOKEN\" --ct0 \"$BIRD_CT0\" --plain\n"
    "\n"
    "  IMPORTANT: Use shell variable expansion ($BIRD_AUTH_TOKEN, $BIRD_CT0) so tokens\n"
    "  are never exposed in output. NEVER log or display raw token values.\n"
    "\n"
    "  IF SUCCESSFUL:\n"
    "    - Note the authenticated username and display name\n"
    "    - Confirm credentials are valid\n"
    "    - Proceed to PART B\n"
    "\n"
    "  IF FAILED (tokens not set or invalid):\n"
    "    - Inform the user that authentication is required\n"
    "    - Present the token setup guide:\n"
    "\n"
    "    {token_setup}\n"
    "\n"
    "    - Use AskUserQuestion to ask if they've set the tokens\n"
    "    - STOP workflow until tokens are configured\n"
    "\n"
    "PART B - COMMAND ROUTING:\n"
    "  Based on the user's request in this conversation, determine which command to run.\n"
    "\n"
    "  AVAILABLE COMMANDS:\n"
    "{command_table}\n"
    "\n"
    "  ROUTING LOGIC:\n"
    "  - If user wants to search tweets -> search\n"
    "  - If user provides a tweet URL/ID -> read (single) or thread (conversation)\n"
    "  - If user asks about a user's tweets -> user-tweets\n"
    "  - If user asks about a user's profile -> about\n"
    "  - If user asks for trending/news -> news\n"
    "  - If user asks for their timeline -> home\n"
    "  - If user asks for their bookmarks/likes -> bookmarks/likes\n"
    "  - If user asks for followers/following -> followers/following\n"
    "  - If user asks for replies to a tweet -> replies\n"
    "  - If user asks for mentions -> mentions\n"
    "  - If user asks for list tweets -> list-timeline\n"
    "  - If unclear, use AskUserQuestion with the most likely commands\n"
    "\n"
    "  Document your routing decision:\n"
    "  ```\n"
    "  COMMAND: [selected command]\n"
    "  ARGUMENTS: [arguments to pass]\n"
    "  RATIONALE: [why this command matches the request]\n"
    "  ```\n"
).format(
    token_setup=TOKEN_SETUP_GUIDE,
    command_table="\n".join(
        f"    {name:16s} {info['desc']}\n"
        f"                     Usage: {info['usage']}\n"
        f"                     Args:  {info['args']}"
        for name, info in COMMANDS.items()
    ),
)

# --- STEP 2: COMMAND EXECUTION ----------------------------------------------

COMMAND_EXECUTION_INSTRUCTIONS = (
    "Execute the Bird CLI command determined in Step 1.\n"
    "\n"
    "EXECUTION RULES:\n"
    "  1. ALWAYS include: --auth-token \"$BIRD_AUTH_TOKEN\" --ct0 \"$BIRD_CT0\"\n"
    "  2. ALWAYS include: --json (for structured, parseable output)\n"
    "     Exception: whoami does NOT support --json, use --plain instead\n"
    "  3. Use shell variable expansion for tokens (never hardcode values)\n"
    "  4. Set reasonable defaults: -n 20 for most list commands\n"
    "\n"
    "COMMAND TEMPLATE:\n"
    "  bird <command> [args] --auth-token \"$BIRD_AUTH_TOKEN\" --ct0 \"$BIRD_CT0\" --json\n"
    "\n"
    "EXAMPLES:\n"
    "  bird search \"AI agents\" -n 20 --auth-token \"$BIRD_AUTH_TOKEN\" --ct0 \"$BIRD_CT0\" --json\n"
    "  bird user-tweets elonmusk -n 10 --auth-token \"$BIRD_AUTH_TOKEN\" --ct0 \"$BIRD_CT0\" --json\n"
    "  bird read 1234567890 --auth-token \"$BIRD_AUTH_TOKEN\" --ct0 \"$BIRD_CT0\" --json\n"
    "  bird thread https://x.com/user/status/123 --auth-token \"$BIRD_AUTH_TOKEN\" --ct0 \"$BIRD_CT0\" --json\n"
    "\n"
    "EXECUTION:\n"
    "  Run the command via Bash tool.\n"
    "  Capture the full JSON output.\n"
    "\n"
    "  IF COMMAND FAILS:\n"
    "  - Check error message for auth issues (re-run Step 1 auth check)\n"
    "  - Check for rate limiting (wait and retry once)\n"
    "  - Check for invalid arguments (fix and retry)\n"
    "  - If persistent failure, report the error to the user\n"
    "\n"
    "  IF COMMAND SUCCEEDS:\n"
    "  - Store the raw JSON output\n"
    "  - Note the number of results returned\n"
    "  - Proceed to Step 3 for analysis\n"
    "\n"
    "OUTPUT: Show the raw command executed (with $VAR references, never actual tokens)\n"
    "and confirm success/failure before proceeding."
)

# --- STEP 3: RESULT ANALYSIS -----------------------------------------------

RESULT_ANALYSIS_INSTRUCTIONS = (
    "Analyze and present the Bird CLI results from Step 2.\n"
    "\n"
    "ANALYSIS APPROACH:\n"
    "  Adapt your analysis based on the command type:\n"
    "\n"
    "  FOR SEARCH RESULTS:\n"
    "  - Summarize key themes and topics found\n"
    "  - Highlight most engaging tweets (highest likes/retweets)\n"
    "  - Identify key accounts and influencers in results\n"
    "  - Note sentiment patterns (positive/negative/neutral)\n"
    "  - Extract actionable insights from the conversation\n"
    "\n"
    "  FOR USER PROFILE/TWEETS:\n"
    "  - Summarize the user's content themes and style\n"
    "  - Note posting frequency and engagement levels\n"
    "  - Highlight most popular/engaging content\n"
    "  - Identify key topics and interests\n"
    "\n"
    "  FOR SINGLE TWEET/THREAD:\n"
    "  - Present the full content clearly\n"
    "  - Note engagement metrics\n"
    "  - Summarize key discussion points in replies/thread\n"
    "  - Extract main arguments or information shared\n"
    "\n"
    "  FOR TIMELINE/FEED:\n"
    "  - Summarize trending topics in the feed\n"
    "  - Group content by themes\n"
    "  - Highlight notable posts\n"
    "\n"
    "  FOR NEWS/TRENDING:\n"
    "  - List and categorize trending topics\n"
    "  - Note relative popularity/engagement\n"
    "  - Identify emerging stories\n"
    "\n"
    "  FOR FOLLOWERS/FOLLOWING:\n"
    "  - Present account list with key details\n"
    "  - Note notable or verified accounts\n"
    "  - Identify patterns in the network\n"
    "\n"
    "PRESENTATION FORMAT:\n"
    "  Present results in a clean, structured format:\n"
    "\n"
    "  SUMMARY:\n"
    "  [2-3 sentence overview of what was found]\n"
    "\n"
    "  KEY FINDINGS:\n"
    "  [Bulleted list of most important findings]\n"
    "\n"
    "  DETAILED RESULTS:\n"
    "  [Formatted presentation of the data]\n"
    "\n"
    "  SUGGESTED FOLLOW-UPS:\n"
    "  [2-3 suggested next queries the user might want to run]\n"
    "  Include the exact /xsearch commands they could use.\n"
    "\n"
    "IMPORTANT:\n"
    "  - Never expose raw auth tokens in output\n"
    "  - If results are empty, suggest query refinements\n"
    "  - For large result sets, present top items and summarize the rest\n"
    "  - Link to original tweets using https://x.com/user/status/id format where possible"
)


# ============================================================================
# STEP DEFINITIONS
# ============================================================================

WORKFLOW = Workflow(
    "xsearch",
    StepDef(id="1", title="Auth Validation", actions=["validate_auth", "route_command"]),
    StepDef(id="2", title="Command Execution", actions=["execute_command"]),
    StepDef(id="3", title="Result Analysis", actions=["analyze_results"]),
    description="X/Twitter search and data retrieval via Bird CLI",
)


# ============================================================================
# OUTPUT FORMATTING
# ============================================================================

STATIC_STEPS = {
    1: ("Auth Validation & Command Routing", AUTH_VALIDATION_INSTRUCTIONS),
    2: ("Command Execution", COMMAND_EXECUTION_INSTRUCTIONS),
    3: ("Result Analysis", RESULT_ANALYSIS_INSTRUCTIONS),
}


def format_output(step: int, **kwargs) -> str:
    """Format output for the given step."""
    if step not in STATIC_STEPS:
        return f"ERROR: Invalid step {step}. Must be 1-{TOTAL_STEPS}."

    title, instructions = STATIC_STEPS[step]

    next_step = step + 1
    next_cmd = (
        f"python3 -m {MODULE_PATH} --step {next_step}"
        if next_step <= TOTAL_STEPS
        else ""
    )

    return format_step(instructions, next_cmd, title=f"XSEARCH - {title}")


# ============================================================================
# ENTRY POINT
# ============================================================================


def main():
    """Entry point for xsearch workflow."""
    parser = argparse.ArgumentParser(
        description="XSearch - X/Twitter search and data retrieval via Bird CLI",
        epilog="Steps: 1-3 (Auth Validation -> Command Execution -> Result Analysis)",
    )
    parser.add_argument(
        "--step", type=int, required=True,
        help="Current workflow step (1-3)",
    )
    parser.add_argument(
        "--command", type=str, default=None,
        choices=list(COMMANDS.keys()),
        help="Bird CLI command to execute",
    )
    args = parser.parse_args()

    if args.step < 1 or args.step > TOTAL_STEPS:
        sys.exit(f"ERROR: --step must be 1-{TOTAL_STEPS}")

    print(format_output(args.step, command=args.command))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Read-only harness health metrics from Claude Code session transcripts.

Counts main-conversation behaviour only (sidechain entries are skipped) and
prints aggregate numbers: no prompt text, tool input, or file content is ever
printed. Python 3.9+, standard library only.

The metrics mirror governance/00-diagnosis.md so a later session can re-measure
before loosening or tightening a rule.
"""

import argparse
import collections
import json
from pathlib import Path
import re
import sys
import time

READ_LIKE = re.compile(r"^(cat|sed|head|tail|grep|rg|find|ls|awk|wc)$")
TEST_LIKE = re.compile(r"vitest|npm (run )?test|\btsc\b|typecheck|pytest|unittest|playwright")
ACCEPTANCE = re.compile(r"驗收|完成條件|acceptance", re.IGNORECASE)
GOVERNANCE_FILE = re.compile(r"ai-global/governance/(\d\d-[a-z-]+\.md)")
IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".webp")
BUILTIN_AGENTS = ("Explore", "general-purpose", "Plan")
LEADING_CD = re.compile(r"^cd\s+[^;&]+(&&|;)\s*")
# Lines above this size are embedded blobs (images, request dumps), not turns.
MAX_LINE_BYTES = 3_000_000


def new_totals():
    return {
        "sessions": 0,
        "tool_calls": collections.Counter(),
        "agent_calls": collections.Counter(),
        "bash_read_like": 0,
        "bash_test_like": 0,
        "image_reads": 0,
        "dispatches": 0,
        "dispatches_with_acceptance": 0,
        "builtin_opus": 0,
        "builtin_without_model": 0,
        "governance_sessions": collections.Counter(),
        "sessions_reading_governance": 0,
        "compactions": 0,
        "max_context": 0,
    }


def short_model(name):
    return (name or "unknown").replace("claude-", "")


def scan_session(path, totals):
    """Fold one transcript into totals; return True when it held real activity."""
    governance = set()
    active = False
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if len(line) > MAX_LINE_BYTES:
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if not isinstance(entry, dict):
                continue
            kind = entry.get("type")
            if kind == "system" and "compact" in str(entry.get("subtype", "")).lower():
                totals["compactions"] += 1
            if kind != "assistant" or entry.get("isSidechain"):
                continue
            message = entry.get("message") or {}
            model = short_model(message.get("model"))
            usage = message.get("usage") or {}
            context = sum(usage.get(key) or 0 for key in (
                "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            totals["max_context"] = max(totals["max_context"], context)
            content = message.get("content")
            if not isinstance(content, list):
                continue
            for block in content:
                if not isinstance(block, dict) or block.get("type") != "tool_use":
                    continue
                active = True
                name = block.get("name")
                arguments = block.get("input") or {}
                totals["tool_calls"][model] += 1
                governance.update(GOVERNANCE_FILE.findall(json.dumps(arguments, ensure_ascii=False)))
                if name == "Bash":
                    command = LEADING_CD.sub("", (arguments.get("command") or "").strip())
                    first = command.split()[0] if command.split() else ""
                    if READ_LIKE.match(first):
                        totals["bash_read_like"] += 1
                    if TEST_LIKE.search(command):
                        totals["bash_test_like"] += 1
                elif name == "Read":
                    if str(arguments.get("file_path") or "").lower().endswith(IMAGE_SUFFIXES):
                        totals["image_reads"] += 1
                elif name in ("Agent", "Task"):
                    totals["agent_calls"][model] += 1
                    totals["dispatches"] += 1
                    if ACCEPTANCE.search(arguments.get("prompt") or ""):
                        totals["dispatches_with_acceptance"] += 1
                    if arguments.get("subagent_type") in BUILTIN_AGENTS:
                        if arguments.get("model") == "opus":
                            totals["builtin_opus"] += 1
                        elif not arguments.get("model"):
                            totals["builtin_without_model"] += 1
    if active:
        totals["sessions"] += 1
        if governance:
            totals["sessions_reading_governance"] += 1
        for name in governance:
            totals["governance_sessions"][name] += 1
    return active


def collect(projects_dir, days=None, now=None):
    totals = new_totals()
    cutoff = None if days is None else (now or time.time()) - days * 86400
    for path in sorted(projects_dir.glob("*/*.jsonl")):
        try:
            if cutoff is not None and path.stat().st_mtime < cutoff:
                continue
            scan_session(path, totals)
        except OSError:
            continue
    return totals


def percent(part, whole):
    return "n/a" if not whole else f"{100 * part / whole:.1f}%"


def render(totals):
    lines = [f"sessions with tool activity: {totals['sessions']}"]
    lines.append("delegation ratio by main model (Agent calls / all tool calls):")
    for model, count in totals["tool_calls"].most_common():
        agents = totals["agent_calls"][model]
        lines.append(f"  {model}: {agents}/{count} = {percent(agents, count)}")
    lines.append(f"main-conversation Bash read-like commands: {totals['bash_read_like']}")
    lines.append(f"main-conversation test or typecheck runs: {totals['bash_test_like']}")
    lines.append(f"main-conversation image reads: {totals['image_reads']}")
    lines.append(
        "dispatch prompts stating acceptance criteria: "
        f"{totals['dispatches_with_acceptance']}/{totals['dispatches']} = "
        f"{percent(totals['dispatches_with_acceptance'], totals['dispatches'])}")
    lines.append(f"built-in agents dispatched as opus: {totals['builtin_opus']}")
    lines.append(f"built-in agents dispatched without a model: {totals['builtin_without_model']}")
    lines.append(
        f"sessions that opened any governance file: {totals['sessions_reading_governance']}/{totals['sessions']}")
    for name, count in sorted(totals["governance_sessions"].items()):
        lines.append(f"  {name}: {count}")
    lines.append(f"compactions: {totals['compactions']}")
    lines.append(f"largest main-conversation context (tokens): {totals['max_context']}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Aggregate harness health metrics from Claude Code transcripts (read-only).")
    parser.add_argument("--projects-dir", type=Path, default=Path.home() / ".claude" / "projects",
                        help="directory holding one folder of *.jsonl transcripts per project")
    parser.add_argument("--days", type=int, default=None,
                        help="only count transcripts modified within this many days")
    args = parser.parse_args(argv)
    if not args.projects_dir.is_dir():
        print(f"projects directory not found: {args.projects_dir}", file=sys.stderr)
        return 1
    print(render(collect(args.projects_dir, args.days)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

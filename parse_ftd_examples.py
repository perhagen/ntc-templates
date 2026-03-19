#!/usr/bin/env python3
"""Parse FTD examples file through TextFSM templates using ntc_templates.

Reads a session log file delimited by -----BEGIN-----/-----END----- markers,
extracts each command block (lines between "> command" prompts), looks up the
matching TextFSM template via ntc_templates index, and parses each block.

Usage:
    python parse_ftd_examples.py ftd-examples.txt
    python parse_ftd_examples.py ftd-examples.txt --session 1
    python parse_ftd_examples.py ftd-examples.txt --json
    python parse_ftd_examples.py ftd-examples.txt --command "show version"
    python parse_ftd_examples.py ftd-examples.txt --list
"""

import argparse
import json
import re
import sys
from pathlib import Path

import textfsm

from ntc_templates.parse import _get_template_dir


PLATFORM = "cisco_ftd"

# Map raw CLI commands to the canonical command ntc_templates expects.
# Handles "cluster exec" prefix stripping and pipe-filter synthetic names.
COMMAND_MAP = {
    "cluster exec show asp drop": "show asp drop",
    "cluster exec show cpu core": "show cpu core",
    "cluster exec show asp inspect-dp snort": "show asp inspect-dp snort",
    "cluster exec show snort statistics": "show snort statistics",
    "cluster exec show route": "show route",
    "cluster exec show snort tls-offload tracker": "show snort tls-offload tracker",
    "cluster exec show crypto accelerator statistics": "show crypto accelerator statistics",
    "cluster exec show crypto accelerator usage": "show crypto accelerator usage",
    "show traffic | include drop": "show traffic drop",
    "cluster exec show interface port-channel 10": "show interface",
    "cluster exec show interface port-channel 20": "show interface",
}


def find_template(command: str) -> Path | None:
    """Find the TextFSM template file for a cisco_ftd command."""
    template_dir = Path(_get_template_dir())
    canonical = COMMAND_MAP.get(command.strip(), command.strip())

    # Build expected template filename from platform + command
    cmd_slug = canonical.replace(" ", "_").replace("-", "-")
    template_name = f"{PLATFORM}_{cmd_slug}.textfsm"
    template_path = template_dir / template_name

    if template_path.exists():
        return template_path
    return None


def parse_sessions(filepath: str) -> list[list[tuple[str, str]]]:
    """Parse file into sessions, each containing (command, output) pairs."""
    with open(filepath) as f:
        content = f.read()

    sessions = []
    raw_sessions = content.split("-----BEGIN-----")

    for raw in raw_sessions[1:]:  # skip content before first BEGIN
        end_idx = raw.find("-----END-----")
        if end_idx != -1:
            raw = raw[:end_idx]

        # Split into command blocks by "> " prompt at start of line
        lines = raw.split("\n")
        blocks: list[tuple[str, str]] = []
        current_cmd = None
        current_output: list[str] = []

        for line in lines:
            if line.startswith("> ") and len(line.strip()) > 2:
                # Save previous block
                if current_cmd is not None:
                    blocks.append((current_cmd, "\n".join(current_output)))
                current_cmd = line[2:].strip()
                current_output = []
            elif line.rstrip() == ">":
                # Bare prompt line — skip (not a command, not output)
                continue
            elif current_cmd is not None:
                current_output.append(line)

        # Save last block
        if current_cmd is not None:
            blocks.append((current_cmd, "\n".join(current_output)))

        if blocks:
            sessions.append(blocks)

    return sessions


def parse_block(command: str, output: str) -> list[dict] | str | None:
    """Parse a single command output block through its TextFSM template.

    Returns list of dicts on success, error string on parse failure, None if no template.
    """
    template_path = find_template(command)
    if template_path is None:
        return None

    with open(template_path) as f:
        fsm = textfsm.TextFSM(f)

    # Strip echoed queued commands from the first line of output.
    # The FTD CLI sometimes echoes the next queued command as a bare line
    # (without "> " prefix) at the start of the current command's output.
    lines = output.split("\n")
    if lines and re.match(
        r"^(cluster exec )?(show |clear )", lines[0].strip()
    ):
        output = "\n".join(lines[1:])

    try:
        result = fsm.ParseText(output)
    except textfsm.TextFSMError as e:
        return f"TextFSM error: {e}"

    headers = fsm.header
    return [dict(zip(headers, (_coerce(v) for v in row))) for row in result]


def _coerce(value: str) -> str | int | float:
    """Convert string to int or float if it looks numeric, otherwise keep as string."""
    if not value:
        return value
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass
    return value


def get_session_timestamp(blocks: list[tuple[str, str]]) -> str | None:
    """Extract timestamp from the show time command in a session."""
    for command, output in blocks:
        if command.strip() == "show time":
            result = parse_block(command, output)
            if isinstance(result, list) and result:
                return result[0].get("UTC") or result[0].get("LOCALTIME")
    return None


def list_sessions(sessions: list[list[tuple[str, str]]]) -> None:
    """Display a table of sessions with timestamps and command counts."""
    print(f"{'Session':>8}  {'Timestamp':<36}  {'Commands':>8}")
    print(f"{'─' * 8}  {'─' * 36}  {'─' * 8}")
    for i, blocks in enumerate(sessions, 1):
        timestamp = get_session_timestamp(blocks) or "(no show time)"
        print(f"{i:>8}  {timestamp:<36}  {len(blocks):>8}")
    print(f"\n{len(sessions)} sessions total")


def main():
    parser = argparse.ArgumentParser(description="Parse FTD examples through TextFSM templates")
    parser.add_argument("file", help="Path to FTD examples file")
    parser.add_argument("--session", type=int, help="Parse only this session number (1-based)")
    parser.add_argument("--command", help="Parse only blocks matching this command substring")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--summary", action="store_true", help="Show record counts only")
    parser.add_argument("--list", action="store_true", dest="list_sessions",
                        help="List sessions with timestamps and command counts")
    args = parser.parse_args()

    sessions = parse_sessions(args.file)
    print(f"Found {len(sessions)} sessions in {args.file}\n")

    if args.list_sessions:
        list_sessions(sessions)
        return

    if args.session:
        if args.session < 1 or args.session > len(sessions):
            print(f"Error: session {args.session} out of range (1-{len(sessions)})")
            sys.exit(1)
        sessions_to_process = [(args.session, sessions[args.session - 1])]
    else:
        sessions_to_process = list(enumerate(sessions, 1))

    all_results = {}
    total_commands = 0
    total_parsed = 0
    total_records = 0
    total_failed = 0

    for session_num, blocks in sessions_to_process:
        session_results = {}

        for command, output in blocks:
            if args.command and args.command.lower() not in command.lower():
                continue

            total_commands += 1
            canonical = COMMAND_MAP.get(command.strip(), command.strip())
            result = parse_block(command, output)

            if result is None:
                total_failed += 1
                if not args.summary:
                    print(f"Session {session_num} | {command}")
                    print(f"  ⚠ No template found for: {canonical}\n")
                continue

            if isinstance(result, str):
                # Parse error
                total_failed += 1
                if not args.summary:
                    print(f"Session {session_num} | {command}")
                    print(f"  ✗ {result}\n")
                else:
                    print(f"Session {session_num:2d} | {canonical:45s} | ERROR")
                continue

            records = result
            total_parsed += 1
            total_records += len(records)
            session_results[command] = records

            if args.json:
                continue

            if args.summary:
                print(f"Session {session_num:2d} | {canonical:45s} | {len(records):3d} records")
            else:
                print(f"Session {session_num} | {command}")
                print(f"  Template: {PLATFORM}_{canonical.replace(' ', '_')}.textfsm")
                print(f"  Records:  {len(records)}")
                if records:
                    # Show first record as sample
                    print(f"  Fields:   {', '.join(records[0].keys())}")
                    print(f"  Sample:   {records[0]}")
                print()

        if session_results:
            all_results[f"session_{session_num}"] = session_results

    # Summary
    print(f"{'─' * 60}")
    print(f"Commands: {total_commands}  Parsed: {total_parsed}  "
          f"Failed: {total_failed}  Records: {total_records}")

    if args.json:
        print(json.dumps(all_results, indent=2))


if __name__ == "__main__":
    main()

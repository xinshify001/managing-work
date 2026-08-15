#!/usr/bin/env python3
"""Issue batch CLI for creating and updating GitHub issues in bulk."""

from __future__ import annotations

import argparse
import csv
import json
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional


def load_issue_rows(path: str) -> List[Dict[str, str]]:
    suffix = Path(path).suffix.lower()

    if suffix == ".json":
        with open(path, "r", encoding="utf-8-sig") as handle:
            raw = json.load(handle)
        rows = raw if isinstance(raw, list) else [raw]
        return [{str(key): str(value) for key, value in row.items()} for row in rows]

    if suffix in {".csv", ".tsv"}:
        delimiter = "," if suffix == ".csv" else "\t"
        with open(path, "r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, delimiter=delimiter)
            return [
                {str(key).lstrip("\ufeff"): ("" if value is None else str(value)) for key, value in row.items()}
                for row in reader
            ]

    raise ValueError(f"Unsupported input format for '{path}'. Use .csv, .tsv, or .json.")


def parse_list(value: Optional[str]) -> List[str]:
    if value is None or value == "":
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def validate_issue(issue: Dict[str, str]) -> None:
    title = (issue.get("title") or "").strip()
    if not title:
        raise ValueError(f"Each issue requires a non-empty title: {issue}")

    number = (issue.get("number") or "").strip()
    if number and not number.isdigit():
        raise ValueError(f"Issue number must be numeric when provided: {issue}")


def build_gh_command(repo: str, issue: Dict[str, str]) -> List[str]:
    title = (issue.get("title") or "").strip()
    body = (issue.get("body") or "").strip()
    labels = parse_list(issue.get("labels"))
    assignees = parse_list(issue.get("assignees"))
    number = (issue.get("number") or "").strip()

    if number:
        command = ["gh", "issue", "edit", number]
        if repo:
            command.extend(["--repo", repo])
        if title:
            command.extend(["--title", title])
        if body:
            command.extend(["--body", body])
        if labels:
            command.extend(["--add-label", ",".join(labels)])
        if assignees:
            command.extend(["--add-assignee", ",".join(assignees)])
        return command

    command = ["gh", "issue", "create"]
    if repo:
        command.extend(["--repo", repo])
    if title:
        command.extend(["--title", title])
    if body:
        command.extend(["--body", body])
    if labels:
        command.extend(["--label", ",".join(labels)])
    if assignees:
        command.extend(["--assignee", ",".join(assignees)])
    return command


def execute_batch(repo: str, issue_rows: Iterable[Dict[str, str]], dry_run: bool = False) -> List[str]:
    commands: List[str] = []
    for raw_issue in issue_rows:
        issue = {key: (value or "") for key, value in raw_issue.items()}
        validate_issue(issue)
        command = build_gh_command(repo, issue)
        commands.append(shlex.join(command))
        if dry_run:
            print(shlex.join(command))
            continue
        result = subprocess.run(command, check=False)
        if result.returncode != 0:
            raise RuntimeError(f"Command failed: {shlex.join(command)}")
    return commands


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Bulk-create or update GitHub issues.")
    parser.add_argument("--repo", required=True, help="GitHub repository in owner/repo form.")
    parser.add_argument("--input", required=True, help="CSV, TSV, or JSON file containing issue rows.")
    parser.add_argument("--dry-run", action="store_true", help="Print the commands without running them.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        issue_rows = load_issue_rows(args.input)
        if not issue_rows:
            raise ValueError(f"No issues found in '{args.input}'.")
        execute_batch(args.repo, issue_rows, dry_run=args.dry_run)
        return 0
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

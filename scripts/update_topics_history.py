#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Update PsychologicalCard topics history.

- Reads topics_history.md (markdown table)
- Normalizes topics and checks for duplicates (within same type file)
- Appends a new row if unique

Exit codes:
- 0: appended successfully
- 2: duplicate topic
- 1: other error
"""

import argparse
import os
import re
from datetime import datetime

HISTORY_ACTIONABLE_DEFAULT = os.path.expanduser('~/WorkSpace/PsychologicalCard/topics_history_actionable.md')
HISTORY_THEORY_DEFAULT = os.path.expanduser('~/WorkSpace/PsychologicalCard/topics_history_theory.md')

HEADER = """# Psychological Card Topics History

| Date | Type | Topic |
|------|------|-------|
"""


def normalize_topic(topic: str) -> str:
    s = (topic or "").strip().lower()
    # remove common duplicate suffixes
    s = re.sub(r"\s*\(duplicate\)\s*$", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*\[duplicate\]\s*$", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*-\s*duplicate\s*$", "", s, flags=re.IGNORECASE)
    # collapse whitespace
    s = re.sub(r"\s+", " ", s)
    return s


def extract_existing_topics(history_text: str):
    topics = set()
    for line in history_text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        # Skip header separators
        if line.startswith("| Date ") or line.startswith("|------"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 3:
            continue
        topic = parts[2]
        n = normalize_topic(topic)
        if n:
            topics.add(n)
    return topics


def ensure_history_file(path: str):
    if os.path.exists(path):
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(HEADER)


def append_row(path: str, date_str: str, typ: str, topic: str):
    row = f"| {date_str} | {typ} | {topic} |\n"
    with open(path, 'a', encoding='utf-8') as f:
        f.write(row)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--history-actionable', default=HISTORY_ACTIONABLE_DEFAULT)
    ap.add_argument('--history-theory', default=HISTORY_THEORY_DEFAULT)
    ap.add_argument('--type', required=True, choices=['Actionable', 'Theory', 'ACTIONABLE', 'THEORY', 'actionable', 'theory'])
    ap.add_argument('--topic', required=True)
    # Backward-compatible: keep --file optional/ignored
    ap.add_argument('--file', default=None, help='(Deprecated) kept for backward compatibility; ignored')
    ap.add_argument('--date', default=None, help='YYYY-MM-DD (default: today)')
    args = ap.parse_args()

    actionable_path = os.path.expanduser(args.history_actionable)
    theory_path = os.path.expanduser(args.history_theory)

    topic = args.topic.strip()
    if not topic:
        print('Error: empty topic')
        return 1

    typ = args.type.strip().capitalize()
    typ = 'Actionable' if typ.lower().startswith('a') else 'Theory'

    date_str = args.date or datetime.now().strftime('%Y-%m-%d')

    try:
        target_path = actionable_path if typ == 'Actionable' else theory_path
        ensure_history_file(target_path)

        txt = open(target_path, 'r', encoding='utf-8').read()
        existing = extract_existing_topics(txt)
        n = normalize_topic(topic)
        if n in existing:
            print(f"DUPLICATE_TOPIC: {topic}")
            return 2

        append_row(target_path, date_str, typ, topic)

        # quick verification
        lines = open(target_path, 'r', encoding='utf-8').read().splitlines()
        print('OK_APPEND')
        print('HISTORY_FILE: ' + target_path)
        print('LAST_ROW: ' + (lines[-1] if lines else ''))
        return 0
    except Exception as e:
        print(f'Error: {e}')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

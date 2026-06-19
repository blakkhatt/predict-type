"""
Core predictor logic.

Loads shell history, builds simple frequency + bigram model,
and returns ranked command suggestions.
"""

import os
import re
import collections
from pathlib import Path

DEFAULT_HISTORY = os.environ.get("HISTFILE", os.path.expanduser("~/.bash_history"))
MAX_HISTORY_LINES = 20000


def load_history(path: str = DEFAULT_HISTORY, max_lines: int = MAX_HISTORY_LINES):
    """Load and clean history.

    Returns list of commands with most recent last.
    Deduplicates while preserving recency.
    """
    commands = []
    p = Path(path).expanduser()

    try:
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # Skip zsh/bash timestamp markers: #1234567890
                if line.startswith("#") and line[1:].isdigit():
                    continue
                # Respect HISTCONTROL=ignorespace
                if line.startswith(" "):
                    continue
                commands.append(line)
    except FileNotFoundError:
        pass

    # Dedup while keeping last (most recent) occurrence
    seen = set()
    deduped = []
    for cmd in reversed(commands[-max_lines:]):
        if cmd not in seen:
            seen.add(cmd)
            deduped.append(cmd)
    return list(reversed(deduped))


def build_token_model(commands):
    """Simple bigram model: previous token -> Counter of following tokens."""
    model = collections.defaultdict(collections.Counter)
    for cmd in commands:
        tokens = re.findall(r"\S+", cmd)
        for i in range(len(tokens) - 1):
            model[tokens[i]][tokens[i + 1]] += 1
    return model


class Predictor:
    def __init__(self, history_path: str = DEFAULT_HISTORY):
        self.history_path = history_path
        self.commands = load_history(history_path)
        self.token_model = build_token_model(self.commands)

    def predict(self, prefix: str, limit: int = 8):
        """Best full command suggestions for a given prefix."""
        prefix = prefix.strip()
        if not prefix:
            return list(reversed(self.commands[-limit:]))

        matches = []
        p_lower = prefix.lower()

        # 1. Exact prefix match (strong signal)
        for cmd in reversed(self.commands):
            if cmd.lower().startswith(p_lower):
                matches.append(cmd)
                if len(matches) >= limit:
                    return matches

        tokens = re.findall(r"\S+", prefix)

        # 2. Next-token prediction (great for partial last word)
        if tokens:
            last = tokens[-1]
            prev = tokens[-2] if len(tokens) >= 2 else None
            candidates = collections.Counter()

            if prev and prev in self.token_model:
                candidates.update(self.token_model[prev])

            # Scan history for partial last token completions
            for cmd in reversed(self.commands):
                cmd_tokens = re.findall(r"\S+", cmd)
                for i, t in enumerate(cmd_tokens):
                    if t.lower().startswith(last.lower()) and i + 1 < len(cmd_tokens):
                        candidates[cmd_tokens[i + 1]] += 1

            for next_word, _ in candidates.most_common():
                candidate = prefix.rstrip() + " " + next_word if not prefix.endswith(" ") else prefix + next_word
                for cmd in reversed(self.commands):
                    if cmd.startswith(candidate) or (candidate + " ") in cmd:
                        if cmd not in matches:
                            matches.append(cmd)
                            break
                if len(matches) >= limit:
                    break

        # 3. Fallback: contains all words
        if len(matches) < limit and tokens:
            words = [w.lower() for w in tokens]
            for cmd in reversed(self.commands):
                cl = cmd.lower()
                if all(w in cl for w in words) and cmd not in matches:
                    matches.append(cmd)
                    if len(matches) >= limit:
                        break

        return matches[:limit]

    def predict_next_token(self, prefix: str, limit: int = 5):
        """Suggest the most probable next word/token."""
        tokens = re.findall(r"\S+", prefix.strip())
        if not tokens:
            return []

        last = tokens[-1]
        prev = tokens[-2] if len(tokens) >= 2 else None

        c = collections.Counter()
        if prev and prev in self.token_model:
            c.update(self.token_model[prev])

        for cmd in self.commands:
            ts = re.findall(r"\S+", cmd)
            for i, t in enumerate(ts[:-1]):
                if t == last:
                    c[ts[i + 1]] += 1

        return [tok for tok, _ in c.most_common(limit)]

    @property
    def stats(self):
        return {
            "total_commands": len(self.commands),
            "unique_tokens": len(self.token_model),
        }

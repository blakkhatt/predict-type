"""
Core predictor logic.

Loads shell history, builds simple frequency + bigram model,
and returns ranked command suggestions.

Cross-platform support:
- Linux / macOS / WSL: bash, zsh
- Windows: Git Bash / MSYS2 (bash history), PowerShell / pwsh
"""

import os
import re
import sys
import collections
from pathlib import Path


def _get_powershell_history_paths():
    """Return possible PowerShell history file locations (Windows)."""
    paths = []
    appdata = os.environ.get("APPDATA", "")

    if appdata:
        # Windows PowerShell 5.1
        paths.append(os.path.join(
            appdata, "Microsoft", "Windows", "PowerShell", "PSReadLine", "ConsoleHost_history.txt"
        ))
        # PowerShell 7+ (pwsh)
        paths.append(os.path.join(
            appdata, "Microsoft", "PowerShell", "PSReadLine", "ConsoleHost_history.txt"
        ))

    # Also try user profile based path as fallback
    userprofile = os.environ.get("USERPROFILE", "")
    if userprofile:
        paths.append(os.path.join(
            userprofile, "AppData", "Roaming", "Microsoft", "Windows", "PowerShell",
            "PSReadLine", "ConsoleHost_history.txt"
        ))
        paths.append(os.path.join(
            userprofile, "AppData", "Roaming", "Microsoft", "PowerShell",
            "PSReadLine", "ConsoleHost_history.txt"
        ))

    return paths


def get_default_history():
    """
    Return the best guess for the user's shell history file.
    Works on Linux, macOS, WSL, Git Bash, and Windows (PowerShell).
    """
    # 1. Respect explicit HISTFILE if set (common in bash/zsh)
    histfile = os.environ.get("HISTFILE")
    if histfile:
        p = Path(histfile).expanduser()
        if p.exists():
            return str(p)

    # 2. Windows detection
    if os.name == "nt" or sys.platform.startswith("win"):
        # Prefer existing PowerShell histories
        for candidate in _get_powershell_history_paths():
            p = Path(candidate).expanduser()
            if p.exists():
                return str(p)

        # Git Bash / MSYS / Cygwin style home
        bash_hist = Path("~/.bash_history").expanduser()
        if bash_hist.exists():
            return str(bash_hist)

        # Last resort: try to find any ConsoleHost_history
        for candidate in _get_powershell_history_paths():
            return candidate  # return first possible even if not exist yet

        # Fallback
        return str(Path("~/.bash_history").expanduser())

    # 3. Unix-like (Linux, macOS, WSL, Git Bash on Windows when os.name != nt)
    # Try common zsh/bash locations
    candidates = [
        Path("~/.bash_history").expanduser(),
        Path("~/.zsh_history").expanduser(),
        Path("~/.local/share/fish/fish_history").expanduser(),  # fish (different format, still usable)
    ]

    for cand in candidates:
        if cand.exists():
            return str(cand)

    # Return bash as default even if it doesn't exist yet (will be created)
    return str(Path("~/.bash_history").expanduser())


DEFAULT_HISTORY = get_default_history()
MAX_HISTORY_LINES = 20000


def _normalize_history_line(line: str) -> str:
    """Strip shell-specific history metadata and return clean command."""
    line = line.strip()
    if not line:
        return ""

    # Zsh extended history: : 1699123456:0;ls -l
    # or with duration: : 1699123456:0;command here
    if line.startswith(": ") and ";" in line:
        parts = line.split(";", 1)
        if len(parts) > 1:
            line = parts[1].strip()

    # Bash zsh timestamp markers like #1234567890 (ignore)
    if line.startswith("#") and len(line) > 1 and line[1:].isdigit():
        return ""

    # Respect HISTCONTROL=ignorespace (leading space)
    if line.startswith(" "):
        return ""

    return line


def load_history(path: str = DEFAULT_HISTORY, max_lines: int = MAX_HISTORY_LINES):
    """Load and clean history from a file.

    Supports:
      - Bash history
      - Zsh history (including extended :timestamp; format)
      - PowerShell / pwsh ConsoleHost_history.txt
      - Git Bash on Windows

    Returns list of clean commands, most recent last.
    Deduplicates preserving recency.
    """
    commands = []
    p = Path(path).expanduser()

    try:
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            for raw in f:
                clean = _normalize_history_line(raw)
                if clean:
                    commands.append(clean)
    except FileNotFoundError:
        pass
    except Exception:
        # Be robust on weird files
        pass

    # Dedup while keeping last (most recent) occurrence
    seen = set()
    deduped = []
    for cmd in reversed(commands[-max_lines:]):
        if cmd not in seen:
            seen.add(cmd)
            deduped.append(cmd)
    return list(reversed(deduped))


def load_histories(paths, max_lines: int = MAX_HISTORY_LINES):
    """Load and merge history from multiple files (e.g. bash + powershell)."""
    all_cmds = []
    for p in paths:
        all_cmds.extend(load_history(p, max_lines=max_lines))
    # Re-dedup across files, most recent wins
    seen = set()
    deduped = []
    for cmd in reversed(all_cmds[-max_lines:]):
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
    def __init__(self, history_path=None):
        """
        history_path: str or list of str
            Path(s) to history file(s). If None, auto-detects the best one
            for the current platform (Linux, Windows PowerShell, Git Bash, etc).
        """
        if history_path is None:
            history_path = get_default_history()

        self.history_path = history_path
        self.history_files = [history_path] if isinstance(history_path, (str, os.PathLike)) else list(history_path)

        if len(self.history_files) > 1:
            self.commands = load_histories(self.history_files)
        else:
            self.commands = load_history(self.history_files[0])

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

    def predict_with_ai(self, prefix: str, limit: int = 8, use_ai: bool = True):
        """Blend history predictions with AI suggestions when available."""
        history_matches = self.predict(prefix, limit=limit)
        if not use_ai:
            return history_matches

        try:
            from .ai_predictor import ai_suggest
            ai_matches = ai_suggest(prefix, self.commands, limit=limit)
        except Exception:
            ai_matches = []

        if not ai_matches:
            return history_matches

        merged = []
        seen = set()
        for cmd in ai_matches + history_matches:
            if cmd not in seen:
                seen.add(cmd)
                merged.append(cmd)
            if len(merged) >= limit:
                break
        return merged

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

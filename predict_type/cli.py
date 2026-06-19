"""
Command-line interface for pred / predict-type.
"""

import argparse
import os
import sys

from .predictor import Predictor, get_default_history

DEFAULT_HISTORY = get_default_history()


def format_suggestions(suggestions, next_tokens=None):
    lines = []
    if next_tokens:
        lines.append("Next word ideas: " + " | ".join(next_tokens))
    lines.append("Full command suggestions:")
    for i, s in enumerate(suggestions, 1):
        lines.append(f"  {i}. {s}")
    return "\n".join(lines)


def interactive_mode(predictor: Predictor):
    print("pred interactive  |  type partial command + Enter for suggestions")
    print("!N to pick a suggestion,  quit / Ctrl-D / Ctrl-C to exit")
    print(f"Loaded {len(predictor.commands)} commands from history.\n")

    # readline is great on Unix but unreliable or missing on Windows.
    # We make completion optional and graceful.
    use_readline = False
    try:
        import readline
        # Only enable on platforms where GNU readline is likely present
        if hasattr(readline, "set_completer") and not (os.name == "nt" or sys.platform.startswith("win")):
            def completer(text, state):
                buffer = readline.get_line_buffer()
                matches = [cmd for cmd in predictor.commands if cmd.startswith(buffer)]
                try:
                    return matches[state]
                except IndexError:
                    return None

            readline.set_completer(completer)
            readline.parse_and_bind("tab: complete")
            readline.set_completer_delims(" \t\n`~!@#$%^&*()=+[{]}\\|;:'\",<>?")
            use_readline = True
            print("TAB completion enabled.\n")
        else:
            print("(TAB completion disabled on this platform — type and press Enter)\n")
    except Exception:
        print("(Basic input mode — no TAB completion)\n")

    while True:
        try:
            user = input("pred> ").rstrip()
        except (EOFError, KeyboardInterrupt):
            print("\nbye")
            break

        if not user:
            continue
        low = user.lower()
        if low in ("q", "quit", "exit", "bye"):
            break

        if user.startswith("!") and user[1:].strip().isdigit():
            idx = int(user[1:].strip()) - 1
            suggs = predictor.predict("", limit=max(idx + 2, 10))
            if 0 <= idx < len(suggs):
                print(suggs[idx])
            else:
                print("No such suggestion")
            continue

        suggestions = predictor.predict(user, limit=8)
        next_toks = predictor.predict_next_token(user, limit=4)
        print(format_suggestions(suggestions, next_toks))
        print()


def main():
    parser = argparse.ArgumentParser(
        prog="pred",
        description="Predict your next shell command from history. Save keystrokes.",
    )
    parser.add_argument(
        "prefix",
        nargs="?",
        default="",
        help="Partial command (e.g. 'git co', 'docker run')",
    )
    parser.add_argument(
        "--top", action="store_true",
        help="Print only the single best match (great for scripting)"
    )
    parser.add_argument(
        "--list", "-l", type=int, metavar="N", default=0,
        help="Number of suggestions (default 8)"
    )
    parser.add_argument(
        "--history", default=DEFAULT_HISTORY,
        help="History file to learn from"
    )
    parser.add_argument(
        "--no-interactive", "-n", action="store_true",
        help="Disable interactive mode"
    )
    parser.add_argument(
        "--version", "-V", action="version",
        version="%(prog)s 0.1.0"
    )

    args = parser.parse_args()
    predictor = Predictor(args.history)
    limit = args.list or 8

    if args.prefix:
        suggestions = predictor.predict(args.prefix, limit=limit)
        if args.top:
            if suggestions:
                print(suggestions[0])
            else:
                sys.exit(1)
            return

        next_tokens = predictor.predict_next_token(args.prefix, limit=4)
        print(format_suggestions(suggestions, next_tokens))
        return

    # No prefix given
    if not args.no_interactive:
        interactive_mode(predictor)
    else:
        for cmd in predictor.predict("", limit=limit):
            print(cmd)


if __name__ == "__main__":
    main()

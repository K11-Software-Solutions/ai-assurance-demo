"""Ask the bot from the command line.

    python -m support_bot "Can I get a refund after 12 days?"
    echo "Can I get a refund?" | python -m support_bot      # prompt on stdin (used by Prompt Regression Studio)
"""

import sys

from .bot import answer


def main() -> int:
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    message = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else sys.stdin.read()
    if not message.strip():
        print("usage: python -m support_bot \"customer message\"", file=sys.stderr)
        return 2
    print(answer(message.strip()))
    return 0


sys.exit(main())

#!/usr/bin/env python3
"""
Interactive CLI demo for the rate limiter.

Run:  python3 demo.py
"""
import logging
import time

from rate_limiter.factory import ALGORITHMS, create_rate_limiter

logging.basicConfig(level=logging.INFO, format="  LOG | %(message)s")

BANNER = """
╔══════════════════════════════════════╗
║         Rate Limiter  Demo           ║
╚══════════════════════════════════════╝"""

HELP = """
Commands:
  check  <client>         — send one request for <client>
  burst  <client> <n>     — send <n> requests in a row
  sleep  <seconds>        — pause (lets token bucket / sliding window advance)
  status                  — show current limiter config
  reset                   — reconfigure the limiter
  help                    — show this menu
  quit                    — exit
"""


def _print_result(result: dict) -> None:
    icon = "✅ ALLOWED" if result["allowed"] else "❌  DENIED"
    print(f"  {icon}  |  client={result['client_id']}")


def _setup() -> object:
    print(BANNER)
    print(f"\nAvailable algorithms: {', '.join(ALGORITHMS)}\n")
    algo = input("Algorithm  [sliding_window]: ").strip() or "sliding_window"
    limit = int(input("Limit (requests)      [5]: ").strip() or "5")
    window = float(input("Window (seconds)     [10]: ").strip() or "10")
    limiter = create_rate_limiter(algo, limit, window)
    print(f"\n  Created: {algo}  |  {limit} req / {window}s\n")
    return limiter


def main() -> None:
    limiter = _setup()
    print(HELP)

    while True:
        try:
            raw = input(">>> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not raw:
            continue

        parts = raw.split()
        cmd = parts[0].lower()

        if cmd in ("quit", "exit", "q"):
            print("Bye!")
            break

        elif cmd == "help":
            print(HELP)

        elif cmd == "check":
            if len(parts) < 2:
                print("  Usage: check <client>")
                continue
            _print_result(limiter.check(parts[1]))

        elif cmd == "burst":
            if len(parts) < 3:
                print("  Usage: burst <client> <n>")
                continue
            client, n = parts[1], int(parts[2])
            print(f"  Sending {n} requests for '{client}' …")
            for _ in range(n):
                _print_result(limiter.check(client))

        elif cmd == "sleep":
            if len(parts) < 2:
                print("  Usage: sleep <seconds>")
                continue
            secs = float(parts[1])
            print(f"  Sleeping {secs}s …")
            time.sleep(secs)
            print("  Done.")

        elif cmd == "status":
            print(f"  Algorithm : {limiter.__class__.__name__}")
            print(f"  Limit     : {limiter.limit} req / {limiter.window_seconds}s")

        elif cmd == "reset":
            limiter = _setup()

        else:
            print(f"  Unknown command '{raw}'. Type 'help' for the menu.")


if __name__ == "__main__":
    main()

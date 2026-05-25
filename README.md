# Rate Limiter

A clean, extensible rate limiter in Python with three interchangeable algorithms, a swappable storage layer, and an interactive CLI demo.

---

## Table of Contents

- [Phases](#phases)
- [Getting Started](#getting-started)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [How to Run](#how-to-run)
- [Clean Run Process](#clean-run-process)
- [CLI Usage / Demo Script](#cli-usage--demo-script)
- [Architecture Diagram](#architecture-diagram)
- [Algorithm Comparison](#algorithm-comparison)
- [Future Enhancements](#future-enhancements)

---

## Phases

| Phase | Scope | Status |
|-------|-------|--------|
| 1 | `Store` abstraction + Sliding Window (TDD) | ✅ Done |
| 2 | Fixed Window + Token Bucket (TDD) | ✅ Done |
| 3 | CLI demo + README | ✅ Done |

---

## Getting Started

```bash
# 1. Clone / open project
cd "Rate Limiter"

# 2. Install test dependency (pytest only)
pip3 install -r requirements.txt

# 3. Run tests
python3 -m pytest tests/ -v

# 4. Launch interactive demo
python3 demo.py
```

---

## Tech Stack

| Layer | Choice | Reason |
|-------|--------|--------|
| Language | Python 3.9+ | Requirement |
| Tests | pytest | Lightweight, standard |
| Storage | In-memory dict | Swap seam for Redis/Memcached |
| Concurrency | `threading.Lock` | Thread-safe in-memory ops |
| CLI | stdlib `input()` | Zero dependencies, easy to demo |

---

## Project Structure

```
Rate Limiter/
├── rate_limiter/
│   ├── __init__.py          # public re-exports
│   ├── base.py              # RateLimiter ABC + check() helper
│   ├── store.py             # Store ABC + InMemoryStore
│   ├── sliding_window.py    # Sliding Window algorithm
│   ├── fixed_window.py      # Fixed Window algorithm
│   ├── token_bucket.py      # Token Bucket algorithm
│   └── factory.py           # create_rate_limiter() factory
├── tests/
│   ├── test_sliding_window.py
│   ├── test_fixed_window.py
│   └── test_token_bucket.py
├── demo.py                  # Interactive CLI demo
├── requirements.txt
└── README.md
```

---

## How to Run

### Tests

```bash
python3 -m pytest tests/ -v
```

### Interactive Demo

```bash
python3 demo.py
```

---

## Clean Run Process

```bash
# Full clean run from scratch
pip3 install -r requirements.txt
python3 -m pytest tests/ -v   # 15 tests, all green
python3 demo.py               # interactive session
```

---

## CLI Usage / Demo Script

```
╔══════════════════════════════════════╗
║         Rate Limiter  Demo           ║
╚══════════════════════════════════════╝

Available algorithms: sliding_window, fixed_window, token_bucket

Algorithm  [sliding_window]: sliding_window
Limit (requests)      [5]: 3
Window (seconds)     [10]: 10
```

**Commands available at the `>>>` prompt:**

| Command | Example | Description |
|---------|---------|-------------|
| `check <client>` | `check alice` | Send one request for a client |
| `burst <client> <n>` | `burst alice 5` | Send n requests in a row |
| `sleep <seconds>` | `sleep 10` | Advance time (lets window slide / tokens refill) |
| `status` | `status` | Show active limiter config |
| `reset` | `reset` | Reconfigure with new algorithm/limit/window |
| `help` | `help` | Show command menu |
| `quit` | `quit` | Exit |

**Live demo script (copy-paste friendly):**

```
>>> burst alice 3       # fill quota
>>> check alice         # ❌ DENIED
>>> sleep 11            # slide the window
>>> check alice         # ✅ ALLOWED
>>> reset               # switch to token_bucket, limit=5, window=10
>>> burst alice 5       # drain bucket instantly
>>> check alice         # ❌ DENIED
>>> sleep 10            # refill
>>> check alice         # ✅ ALLOWED
```

---

## Architecture Diagram

```
┌──────────────────────────────────────────────────────────┐
│                    demo.py  (CLI)                         │
│   check / burst / sleep / status / reset                 │
└────────────────────────┬─────────────────────────────────┘
                         │ calls
┌────────────────────────▼─────────────────────────────────┐
│               factory.py                                  │
│         create_rate_limiter(algo, limit, window)          │
└──────────────┬────────────────┬──────────────┬───────────┘
               │                │              │
   ┌───────────▼────┐  ┌────────▼───┐  ┌───────▼──────────┐
   │ SlidingWindow  │  │ FixedWindow│  │  TokenBucket     │
   │                │  │            │  │                  │
   │ prune_and_count│  │ increment  │  │  get/set_dict    │
   └───────────┬────┘  └────────┬───┘  └───────┬──────────┘
               │                │              │
               └────────────────┼──────────────┘
                                │ implements
                   ┌────────────▼────────────┐
                   │      Store  (ABC)        │
                   │  prune_and_count()       │
                   │  increment()             │
                   │  get_dict() / set_dict() │
                   └────────────┬────────────┘
                                │
                   ┌────────────▼────────────┐
                   │    InMemoryStore        │
                   │  (threading.Lock)       │
                   │                         │
                   │  → swap in RedisStore,  │
                   │    MemcachedStore, etc. │
                   └─────────────────────────┘
```

**Key design decisions:**

- `now` is injectable in `is_allowed(client_id, now=float)` — no `time.time()` in tests, fully deterministic.
- Each storage operation is atomic (lock held for the full read-modify-write), so no double-spend race.
- Algorithms never import each other — all extension points are through `Store` and `RateLimiter` ABCs.

---

## Algorithm Comparison

| Algorithm | Accuracy | Memory | Burst | Best for |
|-----------|----------|--------|-------|----------|
| Sliding Window | ★★★ | O(n) per client | No boundary burst | APIs where accuracy matters most |
| Fixed Window | ★★ | O(1) | 2× burst at boundary | Simple throughput caps |
| Token Bucket | ★★★ | O(1) | Yes (up to capacity) | Allowing short bursts, smoothing traffic |

---

## Future Enhancements

- [ ] `RedisStore` — production-grade distributed rate limiting
- [ ] Per-route / per-tier limits (pricing tiers, endpoint-level config)
- [ ] HTTP middleware wrapper (FastAPI / Flask decorator)
- [ ] Prometheus metrics: request count, deny rate, bucket fill level
- [ ] Sliding window log compaction (cap list size with reservoir sampling)

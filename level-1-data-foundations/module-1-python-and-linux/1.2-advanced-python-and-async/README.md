# Topic 1.2 — Advanced Python & Async

**Module:** Python & Linux
**Level:** 1 — Data Foundations
**Member:** Deep Nikhil Raj

---

## What I Built

An async API caller that calls 50 mock APIs concurrently using `asyncio` and compares the time against a sequential version and a `ThreadPoolExecutor` version.

**File:** `async_vs_sequential_api_caller.ipynb`

---

## Flow

```
Sequential (blocking) → Async (concurrent) → ThreadPool (parallel threads) → Compare → Save JSON
```

---

## Results

| Method | Time | Speedup |
|--------|------|---------|
| Sequential | ~10s | 1x (baseline) |
| Async | ~0.3s | ~33x faster |
| ThreadPool | ~1s | ~10x faster |

- Zero failed records across all 50 API calls
- Async speedup exceeds the required 8x minimum

---

## Concepts Covered

| Concept | What it means |
|---------|---------------|
| Event loop | Single-threaded scheduler that switches between coroutines at await points |
| Coroutines & tasks | `async def` functions scheduled with `asyncio.create_task()` |
| `asyncio.gather()` | Runs all tasks concurrently and collects results |
| Concurrency vs parallelism | Concurrency = overlapping in time (asyncio), Parallelism = simultaneous threads (ThreadPool) |
| ThreadPoolExecutor | Runs blocking functions in a thread pool for I/O-bound work |

---

## How to Run

1. Open `async_vs_sequential_api_caller.ipynb` in Jupyter
2. Run all cells top to bottom
3. Results are saved to `api_results.json`

No external libraries needed — uses only the Python standard library.

---

## Tasks

- [x] Complete assignment
- [x] Add notes and results
- [x] Submit for review

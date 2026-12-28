# Topic 1.2 — Advanced Python & Async

**Module:** Python & Linux
**Level:** 1 — Data Foundations
**Member:** Deep Nikhil Raj

---

## What I Built

An async API caller that calls 50 real-time endpoints distributed round-robin across **3 free public APIs** (no API keys required) concurrently using `asyncio` + `aiohttp` and compares the time against a sequential (`urllib.request`) version and a `ThreadPoolExecutor` version.

| Source | Endpoint Template | Calls |
|--------|-------------------|------:|
| JSONPlaceholder | `https://jsonplaceholder.typicode.com/posts/{id}` | 17 |
| DummyJSON | `https://dummyjson.com/products/{id}?select=id,title,category,price` | 17 |
| Rick and Morty API | `https://rickandmortyapi.com/api/character/{id}` | 16 |

**File:** `async_vs_sequential_api_caller.ipynb`

---

## Flow

```
Sequential (blocking) → Async (concurrent) → ThreadPool (parallel threads) → Compare → Save JSON
```

---

## Results (live run across 3 public APIs)

| Method | Library | Time | Speedup | Failed |
|--------|---------|------|---------|--------|
| Sequential | `urllib.request` (blocking) | `32.67s` | 1x (baseline) | 0 |
| Async | `aiohttp` (concurrent + connection pool) | `2.18s` | **14.97x faster** | 0 |
| ThreadPool | `ThreadPoolExecutor` + `urllib.request` | `3.79s` | 8.62x faster | 0 |

### Async breakdown by source

| Source | Calls | Failed | Avg Latency |
|--------|------:|-------:|------------:|
| `jsonplaceholder` | 17 | 0 | `657.53 ms` |
| `dummyjson` | 17 | 0 | `840.70 ms` |
| `rickandmorty` | 16 | 0 | `731.52 ms` |

- Zero failed records across all 50 live API calls (transient errors/timeouts are retried up to `MAX_RETRIES = 2` with linear backoff)
- Timings vary with network latency; re-run the notebook to save fresh compact results (`~53 KB`) to `api_results.json`

---

## Concepts Covered

| Concept | What it means |
|---------|---------------|
| Event loop | Single-threaded scheduler that switches between coroutines at await points |
| Coroutines & tasks | `async def` functions scheduled with `asyncio.create_task()` |
| `asyncio.gather()` | Runs all tasks concurrently and collects results |
| Async context managers | `async with` opens and safely closes async resources (`aiohttp.ClientSession` and responses) |
| Semaphores | `asyncio.Semaphore` caps max simultaneous in-flight async requests |
| Concurrency vs parallelism | Concurrency = overlapping tasks on one thread (`asyncio`), Parallelism = multiple workers/threads (`ThreadPoolExecutor` for blocking I/O) |
| ThreadPoolExecutor | Runs blocking functions in a thread pool for I/O-bound work |

---

## How to Run

1. Install `aiohttp` if not already installed:
   ```bash
   pip install aiohttp
   ```
2. Open `async_vs_sequential_api_caller.ipynb` in Jupyter
3. Run all cells top to bottom (Jupyter uses native top-level `await AsyncRunner().run_async(NUM_APIS)` — no `nest_asyncio` needed)
4. Results are saved to `api_results.json`

The sequential and `ThreadPoolExecutor` runners use only the Python standard library (`urllib.request`); the async runner uses `aiohttp`.

---

## Tasks

- [x] Complete assignment
- [x] Add notes and results
- [x] Submit for review

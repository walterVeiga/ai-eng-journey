# Tutorial: Measuring Website Speed with Concurrent Requests

**Level:** beginner to intermediate Python · **Time:** about 45 minutes · **Files:** `bench.py`, `slow_server.py`, `urls.txt`

You'll learn how to fetch many web pages *at the same time* with Python, how to stop yourself from
sending too many at once, and how to describe "how fast was it?" the way professional engineers do:
with **p50** and **p95** percentiles.

---

## Learning objectives

By the end you'll be able to:

1. Explain why `async`/`await` makes network-heavy programs faster.
2. Use `asyncio.Semaphore` to cap how many requests run at once.
3. Reuse connections with a single `httpx.AsyncClient`.
4. Time a request correctly with `time.perf_counter()`.
5. Calculate and **interpret** p50 and p95 latency, and say why an average can mislead you.
6. Run controlled experiments and predict their results before you run them.

## How this tutorial is organised

| Part | What you do |
|---|---|
| 0. Setup | Get the project running (5 min) |
| 1. Quick start | Run the tool once to see the goal (5 min) |
| 2. The command line | Learn every argument |
| 3. Concepts, step by step | Understand how the code works (20 min) |
| 4. Reading the report | Learn to interpret every line of output |
| 5. Lab exercises | Predict, run, compare (15 min) |
| 6. Troubleshooting & glossary | Look things up when you need them |

> **Tip:** Don't skip the "✋ Check yourself" questions. Answers are at the end.

---

## Part 0 — Setup

**You need:** Python 3.12+ and [`uv`](https://docs.astral.sh/uv/) installed.

```bash
cd ~/coding/ai-eng-journey/awesome-project
uv sync                          # installs fastapi, uvicorn and httpx into .venv
uv run python bench.py --help    # should print the usage text below
```

Expected output:

```
usage: bench.py [-h] [--urls URLS | --local] [-n COUNT] [-c CONCURRENCY]
                [--timeout TIMEOUT]

Fetch URLs concurrently and report p50/p95 latency.
...
```

If you see that, you're ready.

### What's in the folder

| File | Role | Analogy |
|---|---|---|
| `bench.py` | The CLI tool we're studying | The stopwatch and the clipboard |
| `slow_server.py` | A fake website on your own machine that waits 50–500 ms before answering | A practice track |
| `urls.txt` | 50 real websites, one per line (`#` lines are ignored) | The real race |

**Why a fake server?** Real websites give different numbers on every run, because your Wi-Fi, their
servers and the internet in between all vary. The fake server lets you run **controlled experiments**
where you know the right answer in advance. Learn on the practice track first, then race for real.

---

## Part 1 — Quick start (see the goal first)

You need **two terminals**, both in `awesome-project/`.

**Terminal 1: start the fake website and leave it running.**

```bash
uv run uvicorn slow_server:app --port 8001
```

| Piece | Meaning |
|---|---|
| `uv run` | Run inside this project's virtual environment |
| `uvicorn` | A web server program that runs Python web apps |
| `slow_server:app` | "In the file `slow_server.py`, use the object called `app`" |
| `--port 8001` | Listen at `http://127.0.0.1:8001` (`bench.py --local` expects this port) |

You should see `Uvicorn running on http://127.0.0.1:8001`. To stop it later, press **Ctrl+C**.

**Terminal 2: run the benchmark.**

```bash
uv run python bench.py --local -c 10
```

In about 1.5 seconds you'll get a report. Part 4 explains every line. For now, notice that **50 requests
finished in roughly 1.5 s**, even though each one takes about 0.25 s on its own. One after another,
they would have taken about 13 s. The rest of this tutorial explains how that happens.

---

## Part 2 — The command line, argument by argument

```
uv run python bench.py [--urls FILE | --local] [-n COUNT] [-c CONCURRENCY] [--timeout SECONDS]
```

| Argument | Default | What it means | Example |
|---|---|---|---|
| `--urls FILE` | `urls.txt` | Read URLs from this file, one per line. Blank lines and lines starting with `#` are skipped. | `--urls my_sites.txt` |
| `--local` | off | Ignore the file and build URLs pointing at `slow_server.py` (`http://127.0.0.1:8001/delay?id=1`, `id=2`, …). **The server must be running.** | `--local` |
| `-n`, `--count` | `50` | How many URLs to fetch. With a file, it takes the first N lines. | `-n 5` |
| `-c`, `--concurrency` | `10` | The most requests allowed **in flight at the same time**. This is the size of the semaphore, and it must be 1 or more. | `-c 1` (one at a time), `-c 50` (all at once) |
| `--timeout` | `10` | Give up on a single request after this many seconds. A request that times out is reported as `ReadTimeout` or `ConnectTimeout`. | `--timeout 0.3` |
| `-h`, `--help` | | Show the help text | |

`--urls` and `--local` are **mutually exclusive**: use one or the other, never both.

### Common recipes

```bash
uv run python bench.py --local                 # 50 local URLs, 10 at a time
uv run python bench.py --local -c 1            # one at a time (slowest, the baseline)
uv run python bench.py --local -n 5 -c 5       # quick smoke test: 5 URLs, all at once
uv run python bench.py --urls urls.txt -c 10   # 50 real websites (needs internet)
uv run python bench.py --local --timeout 0.3   # see what timeouts look like
```

### The fake server's knobs (`slow_server.py`)

You can control the fake website through the URL itself:

| URL | Behaviour |
|---|---|
| `/delay` | Wait a **random** 50–500 ms, then answer `200 OK` |
| `/delay?ms=200` | Wait **exactly** 200 ms |
| `/delay?fail=0.2` | Answer with an error (`HTTP 500`) **20%** of the time |
| `/delay?id=7` | No effect on behaviour; it just labels the request so you can tell them apart |

Try it in a browser or with curl: `curl "http://127.0.0.1:8001/delay?ms=300"`. The answer arrives after
300 ms.

---

## Part 3 — Concepts, step by step

The code in `bench.py` is split into 7 numbered sections. Each step below covers one of them.

### Step 1 — Why async? The restaurant waiter

Fetching a URL is mostly **waiting**. Your computer sends a request and then sits idle while the
answer travels across the internet.

- A **sequential** program is a waiter who takes one table's order, stands at the kitchen until the
  food is ready, serves it, and only then walks to the next table.
- An **async** program is a smart waiter. They take an order, hand it to the kitchen, and go straight
  to the next table. When a dish is ready, they come back for it.

```
SEQUENTIAL (one at a time)                 time ──────────────────────►
  url1 ████
  url2     ██████
  url3           ███
  url4              █████                  total = SUM of all waits   😴

CONCURRENT (waits overlap)
  url1 ████
  url2 ██████
  url3 ███
  url4 █████                               total ≈ the SLOWEST one    🚀
```

Three keywords do this in Python:

| Keyword | Plain meaning |
|---|---|
| `async def` | "This function is allowed to pause." |
| `await` | "Pause here while I wait, and go serve someone else in the meantime." |
| `asyncio.run(...)` | "Start the waiter (the *event loop*) and run until everything is done." |

> **Key idea:** async doesn't make any single request faster. It makes the *waiting* overlap.

✋ **Check yourself 1:** Would async help a program that spends all its time on heavy maths, with
no waiting at all?

### Step 2 — `asyncio.Semaphore`: the club bouncer

If async lets you send everything at once, why not send 10,000 requests in one go? Because you'd
overload your own network, run out of connections, or get blocked by the website for looking like an
attack.

A **semaphore** is a bouncer holding N wristbands. You may only go in while you hold one, and when
you leave you hand it back so the next person in line can enter.

```
Semaphore(3)       inside (max 3)          waiting in line
                 ┌────────────────┐
                 │ url1 url2 url3 │ ◄──── url4 url5 url6 … url50
                 └────────────────┘
       url2 finishes → hands back its wristband → url4 walks in
```

The code (`bench.py:45-54`):

```python
async def fetch(client, sem, url):
    async with sem:                  # wait here for a wristband
        start = time.perf_counter()  # stopwatch starts only once we're inside
        try:
            response = await client.get(url)
            elapsed_ms = (time.perf_counter() - start) * 1000
            return Result(url, response.status_code, elapsed_ms)
        except httpx.HTTPError as exc:   # timeout, DNS failure, connection refused...
            elapsed_ms = (time.perf_counter() - start) * 1000
            return Result(url, None, elapsed_ms, error=type(exc).__name__)
```

- `async with sem:` takes a wristband and **always** gives it back, even if the request fails.
- The `try/except` turns a failure into a `Result` with an `error`. So **one broken website can't
  crash the whole run**: it gets counted as failed and the other 49 carry on.

The `-c` argument is the number of wristbands.

### Step 3 — One shared `httpx.AsyncClient`: keep the phone line open

Before any data can flow, the computer has to set up a connection to the website: a "hello"
exchange, plus a security handshake for HTTPS. Doing that again for every request is like hanging
up and redialling for every sentence of a conversation. A single shared **client** keeps connections
open and reuses them.

`bench.py:58-65`:

```python
async def run(urls, concurrency, timeout):
    sem = asyncio.Semaphore(concurrency)
    limits = httpx.Limits(max_connections=concurrency)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True, limits=limits) as client:
        start = time.perf_counter()
        results = await asyncio.gather(*(fetch(client, sem, url) for url in urls))
        wall_s = time.perf_counter() - start
    return results, wall_s
```

| Line | What it does |
|---|---|
| `Semaphore(concurrency)` | Create the bouncer with `-c` wristbands |
| `Limits(max_connections=…)` | Tell httpx never to open more connections than we have wristbands |
| `timeout=timeout` | Give up on a request after `--timeout` seconds, so one dead site can't hang the run |
| `follow_redirects=True` | If `google.com` says "go to `www.google.com`", follow it |
| `asyncio.gather(...)` | Start all 50 `fetch` tasks and wait until **every one** has finished. Results come back **in the same order** as the URLs. |
| `wall_s` | The **total** time for the whole batch (see Step 4) |

### Step 4 — Two different clocks: latency vs wall time

The tool measures two different things. Don't mix them up.

| Measure | Question it answers | Where |
|---|---|---|
| **Latency** (per request) | "How long did *this website* take to answer?" | stopwatch inside `fetch` |
| **Wall time** (whole run) | "How long did *I* wait for all 50 to finish?" | stopwatch around `gather` in `run` |

We use `time.perf_counter()`, a high-precision stopwatch. We avoid `time.time()` because that reads the
wall clock, which can jump if your computer syncs its time in the middle of a measurement.

**Design decision: the stopwatch starts *after* the bouncer lets you in.**
With `-c 1`, request #50 stands in line for about 13 seconds. If the line counted, its "latency" would
look like 13 s, when the website really answered in about 0.25 s. We want to measure **the website**,
not **our own queue**. The queueing cost shows up in wall time instead.

✋ **Check yourself 2:** If you raise `-c`, which of the two numbers should change a lot, and which
should stay about the same?

### Step 5 — Percentiles: p50 and p95 (why averages lie)

Imagine 10 requests, sorted from fastest to slowest:

```
  100  110  120  130  140 │ 150  160  170  180  2000     (ms)
                          ▲                      ▲
                     p50 = 145              one very slow request

  average = 336 ms   ← no real request took anywhere near 336 ms!
```

- **p50 (median):** half the requests were faster, half were slower. It's the **typical** experience.
- **p95:** 95% of requests were faster than this. It shows the **slow tail**: the bad experience that
  about 1 in 20 users gets.
- **Average:** one outlier pulls it up, so it describes nobody. That's why engineers report percentiles.

> **Real-world meaning:** if a page makes 20 requests and each request's p95 is 900 ms, then on a
> typical page load **at least one** request is probably that slow. That's why teams care about p95
> (and p99) more than the average.

**How the calculation works** (`bench.py:69-78`):

```python
ordered = sorted(values)
position = (len(ordered) - 1) * p / 100   # where in the sorted list p falls
lower = int(position)                     # the item just below that position
upper = min(lower + 1, len(ordered) - 1)  # the item just above it
fraction = position - lower               # how far between the two we are
return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction
```

Worked example with the 10 numbers above (positions count from 0):

| | p50 | p95 |
|---|---|---|
| position | `9 × 0.50 = 4.5` | `9 × 0.95 = 8.55` |
| between | item 4 (140) and item 5 (150) | item 8 (180) and item 9 (2000) |
| result | `140 + 10 × 0.5 = 145` | `180 + 1820 × 0.55 = 1181` |

This is the same method as Python's built-in `statistics.quantiles(values, n=100, method="inclusive")`.
You can confirm the two agree:

```bash
uv run python -c "
import bench, statistics
v = [100,110,120,130,140,150,160,170,180,2000]
print(bench.percentile(v, 50), bench.percentile(v, 95))
q = statistics.quantiles(v, n=100, method='inclusive'); print(q[49], q[94])"
```

Both lines should print `145.0` and about `1181.0`.

✋ **Check yourself 3:** If all 50 requests take exactly 200 ms, what are p50 and p95?

### Step 6 — The histogram: a picture of the spread

`histogram()` (`bench.py:82`) splits the range from fastest to slowest into **10 equal-width buckets
("bins")**. It counts how many requests land in each one and draws a bar proportional to that count.
The longest bar is always 40 characters wide, and the number after the bar is the exact count.

### Step 7 — The CLI glue

`main()` (`bench.py:129`) uses Python's built-in `argparse` to read the arguments from Part 2. It picks
the URL list (`load_urls` for a file, `local_urls` for `--local`), calls `asyncio.run(run(...))`, and
prints the report.

---

## Part 4 — Reading the report

Here is a real run against the 50 websites in `urls.txt` (`-c 10`), with every section labelled:

```
Fetched 50 URLs with concurrency=10 in 2.29 s (wall clock)    ← ① headline
  ok: 45   failed: 5                                          ← ② success count
  ✗ HTTP 403           https://www.wikipedia.org              ← ③ failures and why
  ✗ HTTP 401           https://www.reuters.com
  ✗ HTTP 403           https://www.nytimes.com
  ✗ HTTP 403           https://stackoverflow.com
  ✗ HTTP 403           https://www.oracle.com

Latency of successful requests:                               ← ④ the percentiles
  min     89.7 ms
  p50    262.9 ms   <- half the requests were faster than this
  p95    862.7 ms   <- 95% were faster; the slow tail starts here
  max   1383.9 ms

Histogram:                                                    ← ⑤ the shape
        90 - 219      ms │████████████████████████████████████████ 16
       219 - 349      ms │████████████████████████████████ 13
       349 - 478      ms │████████████████████ 8
       478 - 607      ms │█████ 2
       607 - 737      ms │█████ 2
       737 - 866      ms │██ 1
       866 - 996      ms │██ 1
       996 - 1125     ms │██ 1
      1125 - 1254     ms │ 0
      1254 - 1384     ms │██ 1

Slowest 5:                                                    ← ⑥ who to blame
    1383.9 ms  200  https://www.debian.org
    1051.8 ms  200  https://www.netflix.com
     874.4 ms  200  https://www.sqlite.org
     816.2 ms  200  https://www.europa.eu
     701.5 ms  200  https://www.postgresql.org
```

| # | How to read it | In this example |
|---|---|---|
| ① | **Wall time**: how long you waited for the whole batch. Compare it with the sum of all latencies to see what concurrency saved you. | 2.29 s for 50 sites. One at a time would have been roughly 50 × 0.3 s ≈ 15 s. |
| ② | **Success rate.** Percentiles only use the `ok` requests, so always check this line first. | 45 of 50 succeeded (90%). |
| ③ | **Why each failure happened.** `HTTP 4xx` means the site answered "no"; `HTTP 5xx` means the site broke; a name like `ConnectError` or `ReadTimeout` means no proper answer arrived at all. | 401/403 means these sites block automated clients. httpx identifies itself as `python-httpx/0.29`, and some sites refuse bots. Normal and expected. |
| ④ | **p50** = the typical speed. **p95** = the slow tail. The **gap between them** tells you how consistent the sites are. | p50 263 ms but p95 863 ms: about 3× apart, so the sites are fairly inconsistent. A typical site is quick, but 1 in 20 is slow. |
| ⑤ | **Where the requests pile up.** A tall bar on the left with a thin trail to the right is the classic "long tail" of real networks. | Most sites are under 480 ms, and a few stretch to 1.4 s. |
| ⑥ | **Which URLs are slow.** Re-run a few times: if the same names keep appearing, the slowness is real, not bad luck. | debian.org was slowest *this time*. |

### Quick interpretation guide

| You see… | It probably means… |
|---|---|
| p95 close to p50 | Consistent, predictable responses |
| p95 much bigger than p50 (3× or more) | A long tail: some requests are much slower than usual |
| Wall time ≈ sum of latencies | No concurrency benefit (you probably used `-c 1`) |
| Wall time ≈ slowest single request | Maximum concurrency: everything overlapped |
| Many `ReadTimeout` / `ConnectTimeout` | `--timeout` is too short, or the site or network is overloaded |
| All failed with `ConnectError` | The server isn't running, or there's no internet |
| Lots of `HTTP 403`/`429` | The site is blocking or rate-limiting you. Lower `-c`. |

> ⚠️ **Watch out:** the percentiles only count **successful** requests. If the slow ones time out,
> they disappear from the numbers, and latency looks *better* than it really is. Always read ② before ④.
> (Exercise D shows this happening.)

---

## Part 5 — Lab exercises: predict, run, compare

Keep **Terminal 1** running the fake server (`uv run uvicorn slow_server:app --port 8001`).
For each exercise, **write your prediction down first**, then run the command.

### A useful formula

```
wall time  ≈  max( N × average_latency / c ,  slowest_single_request )
```

N = number of URLs, c = concurrency. In plain words: the work gets shared across `c` lanes, but you can
never finish faster than the slowest single request.

### Exercise A — The concurrency experiment (main lab)

The local server's delays are random between 50 and 500 ms, so the average is about 275 ms.

```bash
uv run python bench.py --local -c 1
uv run python bench.py --local -c 10
uv run python bench.py --local -c 50
```

Fill in the table: predict first, then measure. Our reference results are shown.

| `-c` | Predicted wall time | Our measured wall time | p50 | p95 |
|---|---|---|---|---|
| 1  | 50 × 0.275 ≈ 13.75 s | **13.53 s** | 243 ms | 481 ms |
| 10 | 13.75 / 10 ≈ 1.4 s | **1.52 s** | 243 ms | 485 ms |
| 50 | ≈ slowest ≈ 0.5 s | **0.53 s** | 284 ms | 495 ms |

```
wall time (s)
 13.5 ┤█
      ┤█
      ┤█
  1.5 ┤█   █
  0.5 ┤█   █   █
      └──────────────
       c=1 c=10 c=50
```

**What to notice:**
- Wall time dropped about 25× while **p50 and p95 barely changed**. Concurrency didn't make the website
  faster; it made the waits overlap.
- p50 rose slightly at `-c 50` because the client and the server now juggle 50 requests at once.
  That's a small overhead.

Your numbers will differ a little (the delays are random), but the pattern will be the same.

### Exercise B — A perfectly predictable server

Create a list of 50 URLs that each wait **exactly** 200 ms:

```bash
for i in $(seq 50); do echo "http://127.0.0.1:8001/delay?id=$i&ms=200"; done > urls_fixed.txt
uv run python bench.py --urls urls_fixed.txt -c 10
```

**Predict:** wall time ≈ 50 × 0.2 / 10 = **1.0 s**. p50 and p95 should both be about **200 ms**.

**Our result:** wall 1.07 s, p50 206 ms, p95 215 ms. The few milliseconds above 200 are the cost of
the network and Python itself. With no randomness, p50 and p95 almost meet: **no tail**.

### Exercise C — A flaky server

```bash
for i in $(seq 50); do echo "http://127.0.0.1:8001/delay?id=$i&fail=0.2"; done > urls_flaky.txt
uv run python bench.py --urls urls_flaky.txt -c 10
```

**Predict:** about 20% of 50 = **about 10 failures**, shown as `✗ HTTP 500`.
**Our result:** `ok: 41  failed: 9`. The run kept going, and every successful request was still
measured. That's the `try/except` from Step 2 doing its job.

### Exercise D — Timeouts hide slow requests

```bash
uv run python bench.py --local -c 10 --timeout 0.3
```

**Predict:** delays are random between 50 and 500 ms, so anything over 300 ms gets cut off. That's
roughly 200/450 ≈ **44% of requests showing `ReadTimeout`**.
**Our result:** `ok: 27  failed: 23`.

Now look at p95. It's **below 300 ms**, because every slower request was dropped. The server didn't
get faster; the slow requests simply weren't counted. This is the warning from Part 4 in action.

### Exercise E — The real internet

```bash
uv run python bench.py --urls urls.txt -c 10
```

Run it **three times**. Which numbers stay stable? Which sites always appear in "Slowest 5"? Then
try `-c 2` and `-c 25`: does the real internet follow the formula as neatly as the fake server does?

### Stretch goals

1. Add `--json` to print the results as JSON (hint: `dataclasses.asdict`).
2. Add a p99 line. Why is p99 of only 50 requests not very trustworthy? (Hint: how many requests
   are in the slowest 1%?)
3. Set a custom `User-Agent` header on the client and see whether any `403`s disappear.

When you're done, stop the fake server with **Ctrl+C** in Terminal 1.

---

## Part 6 — Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `--local` run: every request fails with `ConnectError` and the report says "No successful requests" | The fake server isn't running | Start it in Terminal 1 (Part 1) |
| `address already in use` when starting the server | Another copy is already running on port 8001 | Use the running one, or stop it with Ctrl+C in its terminal |
| `error: argument --urls: not allowed with argument --local` (or the reverse) | You used both options | Pick one |
| `error: --concurrency must be at least 1` | `-c 0` or a negative number | Use 1 or more |
| `FileNotFoundError: ... urls.txt` | You're running from the wrong folder | `cd awesome-project` first |
| Real sites: many `403`/`401` | The sites block bots | Expected. See Part 4 ③ and stretch goal 3. |
| Real sites: everything fails | No internet, or a proxy/firewall | Check that `curl https://www.python.org` works |

---

## Glossary

| Term | Meaning |
|---|---|
| **Latency** | Time for one request, from sending it until the full answer has arrived |
| **Wall time** | Real elapsed time for the whole run, as a wall clock would show it |
| **Concurrency** | How many tasks are in progress at the same time |
| **Event loop** | The "waiter" in asyncio that switches between paused tasks |
| **Coroutine** | A function defined with `async def`, which can pause at `await` |
| **Semaphore** | A counter that allows at most N holders at once (the bouncer) |
| **Percentile (pN)** | The value that N% of measurements fall below |
| **p50 / median** | The middle value: the typical experience |
| **Tail latency** | The slow end of the distribution (p95, p99) |
| **HTTP status** | The website's answer code: `2xx` OK, `3xx` redirect, `4xx` client problem, `5xx` server problem |
| **Timeout** | Giving up on a request that takes too long |

---

## Answers to "Check yourself"

1. **No.** Async helps when a program spends its time *waiting* (for the network, a disk, a database).
   Pure maths keeps the CPU busy the whole time, so there's no waiting to overlap. That needs
   multiple processes instead.
2. **Wall time** drops a lot, because more waits overlap. **Latency (p50/p95)** stays about the same,
   because each website is just as fast as before. It may rise slightly at very high concurrency.
3. **Both are 200 ms.** When every value is the same, every percentile equals that value. Exercise B
   shows a real-world version of this.

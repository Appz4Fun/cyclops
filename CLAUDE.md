# CLAUDE.md

Guidance for AI assistants working in this repository.

## Project

`nzbcyclops` is a single-file async NZB verifier. It reads an `.nzb`, extracts every
article `Message-ID`, and checks availability against one or more NNTP servers using
persistent async connections. Normal mode uses `STAT` only; an optional deep-check mode
downloads a sample of `BODY` responses and validates yEnc framing, size, CRC, and
multipart ranges.

**Standard library only.** Python 3.10+ (the code uses `X | None` annotations plus
`from __future__ import annotations`). Do not add third-party dependencies — "no external
packages" is a deliberate product constraint stated in the README.

## Layout

```
verify_nzb.py            # the entire implementation (~900 lines)
tests/test_verify_nzb.py # the entire test suite (~930 lines)
tests/__init__.py        # exists only so unittest discovery treats tests/ as a package
config.ini.example       # template for the INI file users copy to config.ini
README.md                # user-facing docs — keep in sync when CLI/behavior changes
```

There is no package directory, no build system, no CI config, and no linter/formatter
config. Keep it that way unless asked; if you add a module, the tests import
`verify_nzb` by top-level name and rely on the repo root being on `sys.path`.

## Commands

```bash
# Run the full test suite (from the repo root — cwd must be on sys.path)
python3 -B -m unittest -v

# Run one test
python3 -B -m unittest tests.test_verify_nzb.TestVerifyNzbAsync.test_shared_queue_keeps_fast_workers_busy

# Run the tool
python3 verify_nzb.py path/to/file.nzb --config config.ini
python3 verify_nzb.py path/to/file.nzb --config config.ini --deep-check --sample-percent 2 --sample-seed 123
```

Tests are fully hermetic: they spin up a `FakeNntpServer` on `127.0.0.1:0` and use
`tempfile.TemporaryDirectory()`. No network access and no real NNTP credentials are
needed, and the whole suite finishes in well under a second.

## Architecture

`verify_nzb.py` is layered top to bottom:

1. **Dataclasses / errors** — `ServerConfig`, `VerificationSummary`, `DeepCheckSummary`,
   `YencValidationResult`, `DeepCheckResult`, plus the `NntpError` hierarchy:
   `TransientNntpError` (retryable: timeouts, dropped sockets), `ProtocolNntpError`
   (unexpected response code — never retried on the same connection),
   `MissingArticleError` (`430` during `BODY`).
2. **Pure helpers** — `parse_nzb_message_ids` (streaming `ET.iterparse`, namespace-agnostic
   via `_local_name`, calls `elem.clear()` to bound memory on huge NZBs),
   `normalize_message_id` (adds the `<...>` brackets), `validate_yenc_body`,
   `select_deep_sample`, `load_config`.
3. **`AsyncNntpConnection`** — one persistent socket. Lazily connects on first use,
   handles the greeting and optional `AUTHINFO`, exposes `stat()` / `body()` / `close()`.
   `_retry` re-runs an operation up to `retries + 1` times on `TransientNntpError`,
   closing the socket between attempts so the next call reconnects.
4. **`_Verifier`** — the normal-mode engine (see the concurrency section below).
5. **`_DeepVerifier`** — the sampled `BODY` pass. Simpler model: one `asyncio.Queue` of
   idle connections per server, `asyncio.gather` over the whole sample, and each article
   starts at server `sample_index % server_count` so load spreads across servers.
6. **`verify_nzb()` / `build_arg_parser()` / `main()`** — orchestration and CLI.

### Concurrency model (`_Verifier`)

This is the delicate part; most of the git history is bug fixes here. Read carefully
before changing anything.

- One `asyncio.Task` per connection, i.e. `sum(max_connections)` workers total. All
  servers are active from the start (active-active), not failover-on-demand.
- A **single shared `deque` of `_Job`** feeds every worker, guarded by one
  `asyncio.Condition` (`self.job_condition`). A shared queue is intentional: it keeps
  fast servers busy while slow ones lag (`test_shared_queue_keeps_fast_workers_busy`
  guards this).
- A `_Job` may carry `target_server_index`. `_find_job_for_server` scans the deque for
  the first untargeted job or one targeted at that worker's server, so a targeted job
  never blocks the queue head.
- `_MessageState` tracks `tried_servers`, `queued`, `in_flight`, `final_status`,
  `had_error`. Duplicate segment IDs are common in real NZBs — the state map dedupes them
  so an ID is only ever checked once on the wire, and `_pending_messages` counts *unique*
  messages, not enqueue calls.
- **Any method ending in `_locked` assumes the caller already holds `job_condition`.**
  Never call one outside `async with self.job_condition:`.
- `_finalize_locked` is the single place a message reaches a terminal state: it sets
  `final_status`, bumps exactly one counter, decrements `_pending_messages`, calls
  `_maybe_finish_locked`, and writes progress. Keeping this atomic under the lock is what
  prevents the hangs and miscounts fixed earlier; don't split it up.
- Completion is `_input_complete and _pending_messages == 0` → `self._finished.set()`.
  Anything that can leave a message neither queued, in flight, nor finalized will hang
  the run.
- `_worker_loop` wraps `_handle_job` in a bare `except Exception` that finalizes the
  message as `error`. This is deliberate: an unexpected failure (e.g. a non-ASCII
  message ID raising in `_send_command`) must not strand `_pending_messages`.
- Progress goes to `progress_stream` as an in-place `\r` line. `_write_progress`
  swallows `OSError` and latches `_progress_failed` so a closed stdout can never block
  or crash completion; `_finish_progress` emits the trailing newline only if something
  was actually written.

### Status semantics (do not weaken these)

- `present` — as soon as **any** server returns `223`.
- `missing` — only when **every** configured server returned `430` and no error occurred
  for that message.
- `error` / indeterminate — attempts exhausted with at least one transient or protocol
  failure. Note `_handle_job` finalizes a `430` as `error`, not `missing`, when
  `state.had_error` is set: a server we never reached cannot vote "missing".

Failover walks servers with `_next_server_index_locked`, which rotates from the current
index and skips anything already in `tried_servers`, returning `None` once all servers
have been tried.

## Conventions

- `@dataclass(frozen=True)` for value objects; plain `@dataclass` for mutable state.
- Leading underscore for internals (`_Verifier`, `_Job`, `_handle_job`); the public
  surface is `parse_nzb_message_ids`, `normalize_message_id`, `validate_yenc_body`,
  `select_deep_sample`, `load_config`, `verify_nzb`, `build_arg_parser`, `main`.
- Type hints everywhere, modern union syntax.
- Errors surface as exceptions from the layer that detects them; validation failures in
  `load_config` raise `ValueError` with a message naming the offending section.
- No logging module — output is `print()` for summaries and `progress_stream` for the
  live line.

### Test conventions

- `import verify_nzb` **inside** each test method, not at module scope. Follow this.
- Plain `assert` statements, never `self.assertEqual` (89 asserts, 0 unittest asserts).
- Sync tests in `TestVerifyNzbParsingAndConfig(unittest.TestCase)`; anything touching the
  event loop in `TestVerifyNzbAsync(unittest.IsolatedAsyncioTestCase)`.
- `FakeNntpServer` is an async context manager configured with `stat_responses`,
  `body_responses`, and optional `greeting_delay` / `stat_delay` / `body_delay` to
  simulate slow or timing-out servers. It records `commands`, `stat_commands`,
  `body_commands`, and `connection_count` — assert on these to prove connection reuse and
  that no unintended commands (`HEAD`, `ARTICLE`) were sent.
- Helpers: `make_nzb` (dedents an inline NZB), `yenc_encode` / `yenc_body` (build valid
  or deliberately corrupt yEnc bodies), `BrokenProgress` (a stream that raises
  `BrokenPipeError` on every write).
- Always pass `progress_stream=io.StringIO()` in tests so output doesn't pollute results.
- Any change to the concurrency model needs a test that would **hang** without the fix —
  that is the existing pattern (`..._without_deadlock`, `..._does_not_deadlock_...`).

## Gotchas

- `.gitignore` is aggressive: `docs/`, `nzbs/`, `config.ini`, `*.log`, `*.txt`, and `.*`
  (with only `!.gitignore` re-included). A new `.github/` workflow, a `docs/` page, or a
  `requirements.txt` will be silently ignored by git — use `git add -f` or amend
  `.gitignore` if such a file is genuinely wanted.
- `config.ini` holds real NNTP credentials. Never commit one, never echo its contents
  into output, and keep `config.ini.example` free of real hosts or passwords.
- `load_config` requires `host`, `port`, `ssl`, `max_connections`, `timeout`; username and
  password must be both set or both absent; `max_connections >= 1`, `port >= 1`,
  `timeout > 0`.
- `--sample-percent` must be in `(0, 100]`; `select_deep_sample` dedupes first and always
  returns at least one ID for a non-empty input.
- Deep check only ever considers IDs already confirmed `present`.
- SSL uses `ssl.create_default_context()` with verification on. Don't disable it.
- Update `README.md` (usage block, flag docs, sample output) whenever the CLI or summary
  format changes.

## Git workflow

- Develop on the branch specified for the task; commit with clear, conventional messages
  (`feat:`, `fix:`, `docs:`, `chore:` — matching existing history).
- Push with `git push -u origin <branch-name>`.
- Do not open a pull request unless explicitly asked.
- Run `python3 -B -m unittest -v` before every commit; the suite is fast, so there is no
  excuse for skipping it.

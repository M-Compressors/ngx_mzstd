# Compressing on a thread pool

By default the module compresses in the worker's event loop, as
tokers/zstd-nginx-module does. While one response is being compressed, every
other connection of that worker waits. At low levels and for short responses
that is cheap; at levels 15–19, or for responses of a megabyte and more, it is
not.

One directive moves compression onto an NGINX
[thread pool](https://nginx.org/en/docs/ngx_core_module.html#thread_pool):

```nginx
zstd_thread_pool default;
```

NGINX must be built with `--with-threads` (nginx.org's packages and most
distributions' are).

## How a response is compressed

1. The response is cut into segments of
   [`zstd_parallel_segment_size`](directives.md#zstd_parallel_segment_size)
   (`1m` by default).
2. Up to [`zstd_parallel_tasks`](directives.md#zstd_parallel_tasks) segments
   (`4`) of one response are compressed at once, each by one of the pool's
   threads.
3. Compressed segments are sent in order as they complete, while the next
   segments are read. When all tasks are busy or waiting to be sent, NGINX
   stops reading the response until the first of them has been sent.

A response that fits in one segment is compressed in one piece by one
thread. Each segment is compressed with only a limited overlap of the input
before it, so a response longer than one segment compresses slightly worse,
and a flush (for example with `proxy_buffering off`) ends the current segment
early. The response is still one standard zstd frame, which any decoder reads.

## Choose a pool

The pool named `default` exists without being declared: 32 threads per worker
process, shared with `aio threads`. To size compression on its own, declare a
pool in the main context and name it:

```nginx
thread_pool zstd threads=4;

http {
    zstd_thread_pool zstd;
}
```

Every worker process has its own threads, so `worker_processes` times the
pool's `threads` run at once. A pool with as many threads as the worker has
CPUs to spare is a good start.

## When to leave it off

Turn it off, per `location`, where compressing in the event loop is cheaper
than handing work to a thread:

```nginx
location /api/ {
    proxy_pass http://127.0.0.1:8080;
    zstd_thread_pool off;
}
```

- **Short responses at low levels.** In the [benchmarks](benchmarks.md),
  `small.json` (1.9 KB) at level 3 is served faster from the event loop.
  At level 9 and above even short responses gain from the pool.
- **Responses compressed with a dictionary.** They are always compressed in the
  event loop: the parallel compressor does not take dictionaries.

## Memory

A response being compressed holds up to `zstd_parallel_tasks` + 1 segments of
input, their compressed output, and an encoder for each segment being
compressed. At high levels on long responses this is the largest cost of the
pool: in the [benchmarks](benchmarks.md#peak-memory) one worker serving
`libraries.json` (2.2 MB) at level 15 peaks at 523 MiB with 1 task and
1,119 MiB with 4.

To bound it:

- lower `zstd_parallel_tasks`, so fewer segments of one response are in
  flight;
- lower `zstd_parallel_segment_size`, so each segment and its encoder are
  smaller (at the cost of ratio);
- set [`zstd_parallel_compressors`](directives.md#zstd_parallel_compressors),
  which limits how many compressors each worker keeps segment encoders for;
- pick a [`zstd_retention_policy`](memory.md#retention-policies) other than
  `aggressive`.

See [Memory and encoder reuse](memory.md) for how idle compressors are kept.

## Tuning summary

| Goal | Change |
|---|---|
| Better ratio on long responses | Raise `zstd_parallel_segment_size` (up to `16m`) |
| More parallelism per response | Raise `zstd_parallel_tasks`, and give the pool the threads |
| Less memory per response | Lower `zstd_parallel_tasks` or `zstd_parallel_segment_size` |
| Less memory kept between responses | Lower `zstd_parallel_compressors` or use a stricter `zstd_retention_policy` |
| Isolate compression from `aio threads` | Declare a pool of its own with `thread_pool` |

[How it works](implementation.md#thread-pool-tasks) describes how segments are
scheduled inside NGINX.

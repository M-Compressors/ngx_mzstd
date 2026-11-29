# Directives

Every directive of `ngx_http_zstd_filter_module` and
`ngx_http_zstd_static_module`. Directives marked *Not in
tokers/zstd-nginx-module* are extensions; the rest behave as in
[tokers/zstd-nginx-module](https://github.com/tokers/zstd-nginx-module), except
where [Migrating](migrating.md#what-behaves-differently) says otherwise.

| Directive | Default | Context |
|---|---|---|
| [`zstd_static`](#zstd_static) | `off` | `http`, `server`, `location` |
| [`zstd`](#zstd) | `off` | `http`, `server`, `location`, `if` |
| [`zstd_types`](#zstd_types) | `text/html` | `http`, `server`, `location` |
| [`zstd_buffers`](#zstd_buffers) | `32 4k\|16 8k` | `http`, `server`, `location` |
| [`zstd_comp_level`](#zstd_comp_level) | `1` | `http`, `server`, `location` |
| [`zstd_window`](#zstd_window) | `8m` | `http`, `server`, `location` |
| [`zstd_min_length`](#zstd_min_length) | `20` | `http`, `server`, `location` |
| [`zstd_dict_file`](#zstd_dict_file) | `off` | `http`, `server`, `location` |
| [`zstd_reuse_memory`](#zstd_reuse_memory) | `on` | `http`, `server`, `location` |
| [`zstd_retention_policy`](#zstd_retention_policy) | `aggressive` | `http`, `server`, `location` |
| [`zstd_idle_encoders`](#zstd_idle_encoders) | `4` | `http` |
| [`zstd_thread_pool`](#zstd_thread_pool) | `off` | `http`, `server`, `location` |
| [`zstd_parallel_segment_size`](#zstd_parallel_segment_size) | `1m` | `http`, `server`, `location` |
| [`zstd_parallel_tasks`](#zstd_parallel_tasks) | `4` | `http`, `server`, `location` |
| [`zstd_parallel_compressors`](#zstd_parallel_compressors) | `4` | `http` |

## `zstd_static`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_static on|off|always</code></dd>
<dt>Default</dt><dd><code>off</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Enables or disables checking for pre-compressed files with the `.zst` extension.
With `always`, the pre-compressed file is served whether or not the client
supports it. With `on` and
[`gzip_vary`](https://nginx.org/en/docs/http/ngx_http_gzip_module.html#gzip_vary),
`Vary: Accept-Encoding` is added whenever the `.zst` file exists, as with
`gzip_static`.

To serve `file.js.zst` in place of `file.js`, create it next to the original with `zstd -19 file.js` (zstd keeps the input file).

## `zstd`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd on|off</code></dd>
<dt>Default</dt><dd><code>off</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code>, <code>if</code></dd>
</dl>

Enables or disables on-the-fly compression of responses.

## `zstd_types`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_types &lt;mime_type&gt; [..]</code></dd>
<dt>Default</dt><dd><code>text/html</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Compresses responses with the listed MIME types as well as `text/html`, which is
always compressed. The special value `*` matches any MIME type.

## `zstd_buffers`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_buffers &lt;number&gt; &lt;size&gt;</code></dd>
<dt>Default</dt><dd><code>32 4k|16 8k</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Sets the number and size of the buffers that hold compressed output. The default
is one memory page per buffer, up to 128k in total. It works the same way as
[`gzip_buffers`](https://nginx.org/en/docs/http/ngx_http_gzip_module.html#gzip_buffers).

## `zstd_comp_level`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_comp_level &lt;level&gt;</code></dd>
<dt>Default</dt><dd><code>1</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Sets the compression level, from `1` to `22`, or a negative level from `-1` to
`-131072` for faster compression at a lower ratio. Level `0` is not accepted.

Levels 20–22 would need a window larger than 8 MB, which browsers reject; they
are limited by [`zstd_window`](#zstd_window).

## `zstd_window`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_window &lt;size&gt;</code></dd>
<dt>Default</dt><dd><code>8m</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Sets the largest window, the distance back that matches may reach. Acceptable
values are `1k`, `2k`, `4k`, `8k`, `16k`, `32k`, `64k`, `128k`, `256k`, `512k`,
`1m`, `2m`, `4m` and `8m`. A level whose own window is no larger is not
affected, and when the response length is known, a smaller window is used if it
is enough.

[RFC 9659](https://www.rfc-editor.org/rfc/rfc9659) limits the window of the
[`zstd`](#zstd) content coding to 8 MB, and Chrome rejects responses that need more. With
the default, levels 1–19 compress exactly as without a limit, and levels 20–22
stay within 8 MB.

<p class="ext">Not in tokers/zstd-nginx-module.</p>

## `zstd_min_length`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_min_length &lt;length&gt;</code></dd>
<dt>Default</dt><dd><code>20</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Sets the minimum length of a response that will be compressed. The length comes
only from the `Content-Length` response header.

## `zstd_dict_file`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_dict_file /path/to/dict | off</code></dd>
<dt>Default</dt><dd><code>off</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Compresses responses with the dictionary in the file. A relative path is
taken relative to the directory of `nginx.conf`. Both kinds of dictionary
that zstd reads are accepted: one in the Zstandard format, such as
`zstd --train` produces, whose ID each frame names, and raw content, any file
without the dictionary magic number, which the frames do not name.

**Only clients that already have the dictionary can decode these responses.**
They are sent with `Content-Encoding: zstd`, as with tokers/zstd-nginx-module,
and nothing in the response tells a client which dictionary it needs; browsers
do not have it and fail to decode them. Use it only for clients you control.
Compression dictionary transport ([RFC 9842](https://www.rfc-editor.org/rfc/rfc9842),
`Content-Encoding: dcz`) is not supported.

The file is read once, when the configuration is loaded, and a malformed
Zstandard dictionary is rejected there. It is prepared once for each
[`zstd_comp_level`](#zstd_comp_level) and [`zstd_window`](#zstd_window) that locations with `zstd on` use it with,
and the prepared copies are shared by all such locations. With `off`, a
location inherits no dictionary.

A dictionary helps most with short responses that resemble it, such as small
JSON documents; on long ones the gain is small. Responses compressed with a
dictionary are compressed in the event loop even with [`zstd_thread_pool`](#zstd_thread_pool):
the parallel compressor does not take dictionaries.

<p class="ext">In tokers/zstd-nginx-module it is only allowed in <code>http</code> and has no <code>off</code>.</p>

See [Dictionaries](dictionaries.md).

## `zstd_reuse_memory`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_reuse_memory on|off</code></dd>
<dt>Default</dt><dd><code>on</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Enables or disables reusing encoders between responses. When on, each worker
keeps up to [`zstd_idle_encoders`](#zstd_idle_encoders) idle encoders, so a response can reuse the
match finder tables, window and buffers a previous one allocated. How much
memory an idle encoder keeps is set by [`zstd_retention_policy`](#zstd_retention_policy). When off, every
response gets a new encoder that is freed when the response is complete, as
with tokers/zstd-nginx-module.

<p class="ext">Not in tokers/zstd-nginx-module.</p>

See [Memory and encoder reuse](memory.md).

## `zstd_retention_policy`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_retention_policy aggressive | current_config | release_all | bounded &lt;size&gt;</code></dd>
<dt>Default</dt><dd><code>aggressive</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Sets how much working memory an encoder keeps between responses. It matters only
when [`zstd_reuse_memory`](#zstd_reuse_memory) is on.

- `aggressive` keeps every buffer, so a worker allocates only what its largest
  responses grow into. This is the fastest option, but each worker keeps memory
  for its largest responses at its highest [`zstd_comp_level`](#zstd_comp_level).
- `current_config` keeps buffers only while they suit the current level and
  window. They are released when the encoder is reused for a location with
  different settings.
- `bounded <size>` keeps buffers while they fit within `size`, and releases them
  after a response that grew past it.
- `release_all` keeps nothing between responses; only the encoder itself is reused.

Idle encoders are reused only by locations with the same retention policy; when a
worker's [`zstd_idle_encoders`](#zstd_idle_encoders) slots are full, the least recently used encoder is
freed.

With [`zstd_thread_pool`](#zstd_thread_pool), an idle compressor keeps the encoders its segments
used, up to [`zstd_parallel_tasks`](#zstd_parallel_tasks) of them, and the policy applies to all of them
together. A response holds its compressor until it has been sent, including
while its segments wait for a free thread, so a worker keeps encoders for at
most [`zstd_parallel_compressors`](#zstd_parallel_compressors) compressors, idle or in use; other responses
allocate encoders for their segments and free them once they have been sent.
An idle compressor is reused only for the same level, window and segment size.

<p class="ext">Not in tokers/zstd-nginx-module.</p>

See [Memory and encoder reuse](memory.md#retention-policies).

## `zstd_idle_encoders`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_idle_encoders &lt;number&gt;</code></dd>
<dt>Default</dt><dd><code>4</code></dd>
<dt>Context</dt><dd><code>http</code></dd>
</dl>

Sets how many idle encoders each worker keeps for reuse with
[`zstd_reuse_memory`](#zstd_reuse_memory) on, from `0` to `1024`; when they are all taken, the least
recently used one is freed. Compressors for [`zstd_thread_pool`](#zstd_thread_pool) are kept
separately, up to the same number. With `0` nothing is kept, so every response
gets a new encoder.

Idle encoders are reused only by locations with the same
[`zstd_retention_policy`](#zstd_retention_policy), so a worker that serves locations with several
policies may need more of them.

<p class="ext">Not in tokers/zstd-nginx-module.</p>

## `zstd_thread_pool`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_thread_pool &lt;name&gt; | off</code></dd>
<dt>Default</dt><dd><code>off</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Compresses responses on the named thread pool instead of in the worker's event
loop, so that a long response or a high [`zstd_comp_level`](#zstd_comp_level) does not hold up the
worker's other connections. The pool is declared with
[`thread_pool`](https://nginx.org/en/docs/ngx_core_module.html#thread_pool) in the
main context; a pool named `default` with 32 threads exists without being
declared. Requires NGINX built with `--with-threads`.

A response is cut into segments of [`zstd_parallel_segment_size`](#zstd_parallel_segment_size), and up to
[`zstd_parallel_tasks`](#zstd_parallel_tasks) of them are compressed on the pool's threads at once. They
are sent in order as they complete, while the next segments are read. A response
that fits in one segment is compressed in one piece by one thread. Each segment
is compressed with only a limited overlap of the input before it, so a response
longer than one segment compresses slightly worse, and a flush (for example with
`proxy_buffering off`) ends the current segment early. The response is still
one standard zstd frame.

Every worker process has its own threads, so `worker_processes` times the pool's
`threads` run at once. A response being compressed holds up to
[`zstd_parallel_tasks`](#zstd_parallel_tasks) + 1 segments of input, their compressed output, and an
encoder for each segment being compressed.

<p class="ext">Not in tokers/zstd-nginx-module.</p>

See [Compressing on a thread pool](thread-pool.md).

## `zstd_parallel_segment_size`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_parallel_segment_size &lt;size&gt;</code></dd>
<dt>Default</dt><dd><code>1m</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Sets the size of the segments a response is cut into for [`zstd_thread_pool`](#zstd_thread_pool),
from `64k` to `16m`. The larger the segments, the better a response compresses,
but the fewer of its segments are compressed at once. Smaller segments spread
responses over more threads and compress worse.

<p class="ext">Not in tokers/zstd-nginx-module.</p>

## `zstd_parallel_tasks`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_parallel_tasks &lt;number&gt;</code></dd>
<dt>Default</dt><dd><code>4</code></dd>
<dt>Context</dt><dd><code>http</code>, <code>server</code>, <code>location</code></dd>
</dl>

Sets how many segments of one response may be compressed, or wait to be sent, at
once with [`zstd_thread_pool`](#zstd_thread_pool), from `1` to `1024`. When they all are, NGINX stops
reading the response until the first of them has been sent.

<p class="ext">Not in tokers/zstd-nginx-module.</p>

## `zstd_parallel_compressors`

<dl class="directive">
<dt>Syntax</dt><dd><code>zstd_parallel_compressors &lt;number&gt;</code></dd>
<dt>Default</dt><dd><code>4</code></dd>
<dt>Context</dt><dd><code>http</code></dd>
</dl>

Sets for how many compressors used with [`zstd_thread_pool`](#zstd_thread_pool) each worker keeps
segment encoders, from `0` to `1024`, counting both idle ones and ones held by
responses. A response holds its compressor until it has been sent, including
while its segments wait for a free thread, so without a limit every response in
flight could keep the encoders a previous response grew. Responses beyond the
limit allocate encoders for their segments and free them once they have been
sent. Idle compressors are also limited by [`zstd_idle_encoders`](#zstd_idle_encoders). Requires NGINX
built with `--with-threads`.

<p class="ext">Not in tokers/zstd-nginx-module.</p>

See [Memory and encoder reuse](memory.md#with-a-thread-pool).

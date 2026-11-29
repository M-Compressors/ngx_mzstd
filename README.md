# ngx_mzstd

**Zstandard compression for NGINX, freenginx and Angie, written in Rust.**

A drop-in replacement for
[tokers/zstd-nginx-module](https://github.com/tokers/zstd-nginx-module): the same
two modules, directives, defaults and variable, so existing configurations keep
working unchanged. Built with [ngx-rust](https://github.com/nginx/ngx-rust) on
the [mzstd](https://github.com/M-Compressors/mzstd) encoder.

[![Tests](https://github.com/M-Compressors/ngx_mzstd/actions/workflows/ci.yml/badge.svg?branch=main)][ci]
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](#license)

**[Documentation][site]** · [Installation][install] · [Configuration][config] · [Directives][directives] · [Thread pools][pool] · [Benchmarks][bench] · [Changelog](CHANGELOG.md)

## Why ngx_mzstd

- **Faster where it hurts.** Serving a 1.9 KB JSON response at level 15, it
  handles 156× the requests per second of the C module in the event loop and
  487× on a thread pool; an 85 KB script at level 3, 3.7× on a thread pool.
- **Less memory.** Encoders size their tables for the response: the same JSON
  at level 19 peaks at 5 MiB per worker instead of 85 MiB.
- **The event loop stays free.** `zstd_thread_pool default;` moves compression
  onto NGINX threads and spreads one long response over several of them.
- **Up to date with zstd 1.6.0, no C dependency.** mzstd is a pure-Rust port of
  the zstd 1.6.0 encoder: compressed in the event loop, a response is
  byte-identical to what libzstd 1.6.0 writes with the same parameters.
- **Responses browsers accept.** The window stays within the 8 MB that RFC 9659
  and Chrome allow, even at levels 20–22.
- **Encoders are reused** between responses instead of allocated for each one.

Both modules, `ngx_http_zstd_filter_module` (compression on the fly) and
`ngx_http_zstd_static_module` (pre-compressed `.zst` files), are built into one
dynamic library, so one `load_module` line loads both. It has the same
extensions as its sibling [ngx_mbrotli](https://github.com/M-Compressors/ngx_mbrotli),
and the two can be loaded together.

## Supported servers

| Server | Tested in CI | Install |
|---|---|---|
| NGINX 1.25.4 and newer | 1.28, 1.30, 1.31 | [packages][install] or [from source][building] |
| [freenginx](https://freenginx.org) | 1.31 | [from source][forks] |
| [Angie](https://angie.software) | 1.12 | [from source][forks] |

Prebuilt amd64 and arm64 packages for nginx.org's nginx (stable and mainline)
and for Debian's, Ubuntu's, RHEL's and Fedora's own nginx are published to
[Cloudsmith](https://cloudsmith.io/~m-compressors/repos/):

```sh
curl -1sLf 'https://dl.cloudsmith.io/public/m-compressors/ngx_mzstd/setup.deb.sh' | sudo -E bash
sudo apt-get install nginx-module-mzstd        # for nginx.org's nginx
sudo apt-get install libnginx-mod-http-mzstd   # for Debian's or Ubuntu's nginx
```

See [Installation][install] for RPM-based distributions, mainline and which
package to pick. Package repository hosting is graciously provided by
[Cloudsmith](https://cloudsmith.com).

## Example

Compression on a thread pool, so that long responses and high levels do not hold
up the worker's event loop. NGINX must be built with `--with-threads`:

```nginx
load_module /path/to/libngx_mzstd.so;

# The pool named `default` exists without being declared: 32 threads per worker
# process, shared with `aio threads`. To size compression on its own, declare
# a pool of its own and name it in `zstd_thread_pool`:
#
#     thread_pool zstd threads=4;

http {
    zstd on;
    zstd_comp_level 3;
    zstd_types text/plain text/css application/javascript application/json
               image/svg+xml;
    zstd_static on;

    # Responses are cut into 1m segments; up to 4 of them per response are
    # compressed at once on the pool's threads.
    zstd_thread_pool default;
    zstd_parallel_segment_size 1m;
    zstd_parallel_tasks 4;

    server {
        listen 80;

        location / {
            root /var/www;
        }

        # Small API responses: compressing them in the event loop is cheaper.
        location /api/ {
            proxy_pass http://127.0.0.1:8080;
            zstd_thread_pool off;
        }
    }
}
```

Without `zstd_thread_pool` the module compresses in the event loop, as
tokers/zstd-nginx-module does. See the [directive reference][directives]
for every directive.

## Documentation

The [documentation website][site] covers:

- [Installation from packages][install] and [building from source][building],
  including [freenginx and Angie][forks];
- [Configuration][config], with a complete sample and ngx_mbrotli side by side;
- guides to [thread pools][pool], [memory and encoder reuse](https://m-compressors.github.io/ngx_mzstd/memory.html)
  and [dictionaries](https://m-compressors.github.io/ngx_mzstd/dictionaries.html);
- [every difference from tokers/zstd-nginx-module][migrating];
- the [directive][directives] and [variable](https://m-compressors.github.io/ngx_mzstd/variables.html) reference;
- [benchmarks][bench] against tokers/zstd-nginx-module;
- [how it works](https://m-compressors.github.io/ngx_mzstd/implementation.html) and [testing](https://m-compressors.github.io/ngx_mzstd/testing.html).

The book's sources are in [`docs/`](docs/); see
[Documentation website](https://m-compressors.github.io/ngx_mzstd/website.html) to build it locally.

## Contributing

Bug reports and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md)
for the setup and the checks a change must pass, and follow the
[Code of Conduct](CODE_OF_CONDUCT.md). If the module behaves differently from
tokers/zstd-nginx-module with the same configuration, open an issue with the
[Differs from tokers/zstd-nginx-module](https://github.com/M-Compressors/ngx_mzstd/issues/new?template=compatibility.yml)
template. Report security vulnerabilities privately as described in
[SECURITY.md](SECURITY.md), not as public issues.

## License

MIT; see [LICENSE](LICENSE). The directives and their behaviour follow
[tokers/zstd-nginx-module](https://github.com/tokers/zstd-nginx-module) (BSD 2-Clause).

[site]: https://m-compressors.github.io/ngx_mzstd/
[install]: https://m-compressors.github.io/ngx_mzstd/installation.html
[building]: https://m-compressors.github.io/ngx_mzstd/building.html
[forks]: https://m-compressors.github.io/ngx_mzstd/building.html#nginx-forks
[config]: https://m-compressors.github.io/ngx_mzstd/configuration.html
[directives]: https://m-compressors.github.io/ngx_mzstd/directives.html
[pool]: https://m-compressors.github.io/ngx_mzstd/thread-pool.html
[migrating]: https://m-compressors.github.io/ngx_mzstd/migrating.html
[bench]: https://m-compressors.github.io/ngx_mzstd/benchmarks.html
[ci]: https://github.com/M-Compressors/ngx_mzstd/actions/workflows/ci.yml

# Variables

## `$zstd_ratio`

The achieved compression ratio: the original size divided by the compressed
size, truncated to three decimal places (for example `3.254`), as in
tokers/zstd-nginx-module.

It is available in the log phase, for example in
[`log_format`](https://nginx.org/en/docs/http/ngx_http_log_module.html#log_format);
see [Logging the ratio](configuration.md#logging-the-ratio).

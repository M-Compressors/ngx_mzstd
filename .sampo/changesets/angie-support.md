---
cargo/ngx_mzstd: minor
---

Support building against Angie. ngx-rust now comes from git, pinned to a commit on its main branch, until a release includes Angie support (nginx/ngx-rust#349). CI now also runs the unit and integration tests against Angie 1.12.6, and against NGINX 1.30.8 and 1.31.10 and freenginx 1.31.6.

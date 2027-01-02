# Security Policy

## Supported Versions

Security fixes apply to the latest release on the `main` branch (`v0.1.x`).

## Execution & Trust Model

- **Static translation (`translate`, `workspace`, `bridge`, `bench` without `--verify` / `--build` / `--check`):** Pure offline lexical, syntactic, semantic, and code-generation passes over Rust source text. No Rust compiler, Cargo build script, or procedural macro is executed.
- **Active verification & builds (`--verify`, `--bench`, `--build`, `--check`):** Compiles and executes generated Blood code and/or the input Rust code via `blood` and `rustc`. Only run these flags on **trusted** Rust inputs or inside an isolated sandbox such as [`vsection --copy --no-net`](https://github.com/cinderflaer/Vsection).
- **Path & output hygiene:** Do not point output directories at symlinks or untrusted shared paths when running `--verify` or `--build`.

## Reporting a Vulnerability

If you discover a security vulnerability (such as arbitrary command injection in CLI/verifier subprocess invocation, path traversal in workspace/bridge generation, or memory safety issues in generated C-ABI bridges):

1. **Do not** disclose the exploit publicly before maintainers can respond.
2. Open a private GitHub Security Advisory at [cinderflaer/2blood/security/advisories/new](https://github.com/cinderflaer/2blood/security/advisories/new), or contact the maintainer directly.
3. Include a minimal reproducer, affected commit SHA or release tag, and impact summary.

We aim to acknowledge reports within 72 hours and ship a fix with a regression test promptly.

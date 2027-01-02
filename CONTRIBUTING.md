# Contributing to 2blood

Contributions, minimal Rust bug reproducers, and pull requests are welcome.

## Development Environment

`2blood` is written in **100% Pure Blood (`v0.0.30`)** and ships a zero-Nix reproducible [`vsection`](https://github.com/cinderflaer/Vsection) workspace definition ([`system.conf`](system.conf) + [`system.lock`](system.lock)).

### Option 1: Reproducible `vsection` Worktree (Recommended)

```sh
WORK=$(vsection up -c system.conf --name r2b-dev --worktree . --branch feat/my-fix --print-path)

# Edit files in "$WORK/src/..."
vsection exec r2b-dev --cwd /work -- blood test
vsection exec r2b-dev --cwd /work -- blood check
vsection exec r2b-dev --cwd /work -- blood build --release --opt 3 -o /tmp/2blood

# Tear down the disposable session when finished
vsection down r2b-dev
```

### Option 2: Direct Blood `v0.0.30` Toolchain

Install Blood `v0.0.30` plus Clang 16+ (and `rustc` if running `--verify` differential tests):

```sh
blood test
blood check
blood build --release --opt 3 -o 2blood
```

## Coding & Testing Guidelines

- **Pure Blood only:** Keep all compiler, emitter, bridge, verifier, and CLI logic in `.blood` under [`src/`](src/) with zero `.c`/`.h` sources and zero `std.Unsafe`.
- **Blood `v0.0.30` idioms:** Use explicit `pub`/`priv` visibility, no `let mut`, no `/* */` block comments, leading-dot enum variants (`.Some(x)`, `.None`), and single-buffer `std.bytes.Bytes` emission.
- **English only:** Write all comments, doc comments (`///`), diagnostics, tests, commit messages, and documentation in clear English.
- **Regression tests:** Every parser, sema, emitter, or verifier fix must include a live E2E test (e.g. `check_emitted_pkg` in [`src/emit_tests.blood`](src/emit_tests.blood) running real `blood check` on generated output) that fails before the fix and passes after.
- **No wall-clock assertions in unit tests:** Put performance measurements under [`benches/`](benches/) or `2blood bench`.

## Reporting Bugs

Before opening a new issue, search existing open issues on [GitHub Issues](https://github.com/cinderflaer/2blood/issues). Include:

1. Exact `2blood --version` output
2. A minimal, self-contained Rust reproducer (sanitized of any private or proprietary data)
3. Exact command and flags (`2blood translate ...` / `workspace ...` / `bridge ...`)
4. Generated Blood snippet and `blood check` / `rustc` diagnostic output

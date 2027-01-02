<p align="center">
  <img src="docs/assets/2blood-header.svg" alt="2blood" width="100%">
</p>

<p align="center">
  <a href="/system.conf"><img src="https://img.shields.io/badge/Pure%20Blood-v0.0.30-e51e3b?style=flat-square" alt="Pure Blood v0.0.30"></a>
  <a href="/src/main.blood"><img src="https://img.shields.io/badge/Blood%20LOC-76%2C280-b8142c?style=flat-square" alt="76,280 production lines of Pure Blood"></a>
  <a href="/system.conf"><img src="https://img.shields.io/badge/Rust-1.101.0%20(Ed.%202024)-d4622b?style=flat-square" alt="Rust 1.101.0 Edition 2024"></a>
  <a href="/LICENSE"><img src="https://img.shields.io/badge/License-MIT-3a7ca5?style=flat-square" alt="License: MIT"></a>
  <a href="/.github/workflows/ci.yml"><img src="https://img.shields.io/badge/Tests-621%2F621-2f855a?style=flat-square" alt="621/621 Tests"></a>
  <a href="https://github.com/cinderflaer/2blood/releases"><img src="https://img.shields.io/badge/Platform-Linux%20x86__64%20%7C%20arm64-4a5568?style=flat-square" alt="Platform: Linux x86_64 | arm64"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a> ·
  <a href="#verified-benchmarks">Benchmarks</a> ·
  <a href="#language-coverage">Coverage</a> ·
  <a href="#cli-reference">CLI</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#build-from-source">Build</a> ·
  <a href="https://github.com/cinderflaer/2blood/releases">Releases</a>
</p>

<br>

**2blood** is a native **Rust 1.101.0 (Edition 2024) → Blood (`v0.0.30`)** transpiler, multi-file workspace migrator, multi-host C-ABI bridge generator, and differential verifier written in **100% Pure Blood (`v0.0.30`)**. It compiles to a single native binary with **zero Python**, **zero Tree-sitter C bindings**, and **zero pinned nightly `rustc_private`** dependencies. The compiler tree under [`/src`](/src) holds `29` `.blood` files (`20` non-test production files totaling `76,280` LOC excluding `*_tests.blood` and inline tests, `9` test files, `0` `.c`/`.h` files, `0` `std.Unsafe`).

> **Status:** `v0.5.0` ships **generic trait-method lifting & full `--rules` coverage** on Pure Blood `v0.0.30` with **`621/621` passing native tests** (`0` lint errors, `0` third-party/corpus hardcodes across all 20 production files, verified by `@professor` 6-point gate). Declarative specs ([`/specs/blood-0.0.30.toml`](/specs/blood-0.0.30.toml), [`/specs/rust-to-blood.toml`](/specs/rust-to-blood.toml)) validate live at **`73` type maps, `41` method maps** (`ok: true`, real `std.sys.IoError { kind, path }`, `Result::unwrap_err`, `String::new`, `char::default`, wildcard `receiver = "*"`). Wave 5 lifts generic trait methods when `!allow_generic_trait_methods` (**`trait_call`/other corpus errors `41 -> 3`, `-92.7%`!**), cascades `[skip] items` across structs/enums/traits+impls (`Type::method` scoped), extends `--rules` to qualified/assoc calls, `dyn Trait`, match-arm `[[const_map]]`, and `[[trait_map]]`, auto-enables `--package` for `translate --check`, ranks `syntax` clusters #1 in `diagnose` with `sample_snippet`, `cli_error`, and UTF-8-safe truncation (`ws_truncate_utf8`), and wires `--features`/`--no-default-features`/`--target-os`/`--target-arch`/`--cfg` into `plan` and active `mod`-tree discovery. Reproducible zero-Nix [`vsection`](https://github.com/cinderflaer/Vsection) builds live in [`/system.conf`](/system.conf).

<table width="100%">
  <tr>
    <td width="25%" valign="top">
      <strong>1.46M LOC/s In-Process</strong><br>
      Zero-copy byte-slice lexer, flat <code>u32</code> arena AST, and single-buffer <code>std.bytes.Bytes</code> emitter — <code>11.3x faster</code> end-to-end than Python <code>ba.py</code>.
    </td>
    <td width="25%" valign="top">
      <strong>Rust 1.101.0 / Ed. 2024</strong><br>
      Parses structs, enums, traits, generic <code>impl</code>s, let-chains, inline <code>const {}</code>, <code>impl Fn</code>, <code>u128</code> <code>(lo, hi)</code> consts, macros, and inline <code>mod</code>s.
    </td>
    <td width="25%" valign="top">
      <strong>Zero-Alloc Iterator Fusion</strong><br>
      Fuses <code>iter</code> / <code>filter</code> / <code>map</code> / <code>enumerate</code> / <code>take</code> / <code>skip</code> / <code>rev</code> / <code>fold</code> / <code>any</code> / <code>all</code> / <code>find</code> / <code>collect</code> chains into native Blood loops.
    </td>
    <td width="25%" valign="top">
      <strong>Bridge &amp; Differential Verify</strong><br>
      Emits Rust, Python, Go, C, and Node-API bindings and verifies numeric, <code>bool</code>, and <code>&amp;[u8]</code> exports against <code>rustc 1.101.0</code>.
    </td>
  </tr>
</table>

---

## Verified Benchmarks

Measured on `Linux 7.4.0 x86_64` (`AMD Ryzen 5 7600 6-Core Processor`, `runs=7`, release `2blood` built with `blood 0.0.25 --release --opt 3` at `1,478,248` bytes vs Python `ba.py`). Reproducible via [`/benches/run_bench.py`](/benches/run_bench.py) and `2blood bench`.

| Fixture | LOC | `2blood` (median CLI) | `ba.py translate` (median CLI) | `ba.py translate --ast` | Speedup / Result |
| :--- | ---: | ---: | ---: | :--- | :--- |
| [`small_numeric.rs`](/benches/small_numeric.rs) | `51` | **`12.27 ms`** (`9.13 ms` min) | `138.34 ms` (`56.41 ms` min) | FAIL (no Tree-sitter) | **`11.3x faster`** |
| [`medium_module.rs`](/benches/medium_module.rs) | `139` | **`5.38 ms`** (`4.97 ms` min) | FAIL (unsupported syntax) | FAIL (no Tree-sitter) | **`15/15` `blood check` ok** |
| `large_numeric_2201loc` | `2,201` | **`8.11 ms`** (`271k LOC/s`) | FAIL | FAIL (no Tree-sitter) | **`200/200` `blood check` ok** |

In-process throughput (`2blood bench benches/medium_module.rs --iters 200`, timed internally with `std.perf.now_ns()`): **`19.01 ms`** for 200 full parse + sema + emit passes = **`1,462,371 LOC/s`** (**`26.94 MB/s`**).

```text
CLI Wall-Clock Time (█ = 2blood, ░ = Python ba.py baseline 100%)

small_numeric (51 LOC)       ██░░░░░░░░░░░░░░░░░░░░░░   11.3x faster   (12.27 ms vs 138.34 ms)
medium_module (139 LOC)      █                        5.38 ms          (ba.py: FAIL)
large_numeric (2,201 LOC)    █                        8.11 ms          (ba.py: FAIL)
```

---

## Quick Start

### Install Prebuilt Release (`v0.5.0`; prior releases through `v0.1.14` used `rust2blood`)

Download the SHA-256-verified Linux `x86_64` tarball from [GitHub Releases](https://github.com/cinderflaer/2blood/releases):

```sh
ver=v0.5.0
base="https://github.com/cinderflaer/2blood/releases/download/${ver}"
curl -fsSLO "${base}/2blood-${ver}-linux-x86_64.tar.gz"
curl -fsSLO "${base}/SHA256SUMS.txt"
grep "2blood-${ver}-linux-x86_64.tar.gz" SHA256SUMS.txt | sha256sum -c -
tar -xzf "2blood-${ver}-linux-x86_64.tar.gz" 2blood
install -Dm755 2blood ~/.local/bin/2blood
2blood --version
```

### Translate, Check, and Verify

```sh
# Print idiomatic Blood v0.0.30 to stdout
2blood translate src/lib.rs --stdout

# Emit a standalone Blood package and verify it with `blood check`
2blood translate benches/medium_module.rs /tmp/med-port --package --check --json

# Differentially verify transpiled output against rustc 1.101.0 (or --compiler /path/to/rustc)
2blood translate benches/small_numeric.rs /tmp/verify-port \
  --verify --count 32 --seed 42 --json

# Migrate a multi-file Rust crate / Cargo.toml and check the generated package
2blood workspace ./my-crate/Cargo.toml /tmp/my-crate-blood \
  --namespace my_crate --check --json

# Generate C-ABI exports and Rust / Python / Go / C / Node-API bindings
2blood bridge benches/small_numeric.rs /tmp/bridge-out --batch --build

# Measure in-process transpilation throughput
2blood bench benches/medium_module.rs --iters 200
```

---

## Language Coverage

| Category | Supported Rust 1.101.0 (Edition 2024) Constructs | Lowered Blood `v0.0.30` Output |
| :--- | :--- | :--- |
| **Items & Modules** | `pub`/`pub(crate)`/`priv`, `struct` (named, tuple, unit, generic), `enum` (unit, discriminants, tuple, struct), `trait` + assoc types, inherent & trait `impl`, `const`/`static`, `type` aliases, `extern crate`, inline `mod`, external `mod foo;` (`workspace`) | Explicit `pub`/`priv`, `@derive(Copy, Eq)`, `Enum.to_discriminant`/`from_discriminant`, `pub trait T<Assoc>`, companion `Type.method`, scoped `Type_CONST`, `#[test]` → `test "..."` |
| **Rust 1.101 / Ed. 2024** | `if let ... && let ...` & `while let ... && let ...` let-chains, inline `const { ... }`, const-generic turbofish `f::<4>(x)`, `Vec<_>` placeholders, `cr#"..."#` raw C-strings, `unsafe extern "C" {}`, `#[unsafe(no_mangle)]`, outer `#[cfg(...)]` on statements/blocks/arms/fields, `is_some_and`, `is_none_or`, `div_ceil`, `midpoint`, `cast_signed`/`cast_unsigned` | Native `is` chains, `{ ... }`, lowered const-generic value params, inferred `let`, escaped literals, Blood stdlib calls |
| **Types & Literals** | `i8`–`i64`, `u8`–`u64`, `usize`→`u64`, `isize`→`i64`, `f32`/`f64`, `bool`, `char`→`u32`, `u128`/`i128` constants >64-bit → lossless `(u64, u64)` `(lo, hi)` pairs, `String`/`&str`→`str`, `Vec`, `HashMap`→`Map`, `BTreeMap`→`std.OrderedMap`, `HashSet`→`Set`, `Option`, `Result`, `Box`, `&[T]`/`&mut [T]`, `fn(x: T) -> R`, `impl Fn(&T) -> R` | Idiomatic Blood `v0.0.30` types, `fn(T) -> R` vs `(T) -> R`, Blood keyword escaping (`r#...`), normalized `0.`→`0.0` / `31_`→`31`, `b'\0'`/`b'\xNN'`→`0u8`/`0xNNu8` |
| **Control Flow & Patterns** | `if`/`else`, `if let`, `while`/`while let`, `loop`, `for`, `match` (or-patterns, range guards `b'a'..=b'z' \| b'A'..=b'Z'`, struct/tuple/enum/slice/ref patterns), `let ... else`, `?` propagation, closures, recursion | `if ... is`, `match` range guards, `FieldInit`-accurate struct destructuring, automatic `mut` call-site insertion, transitive `needs`/`fails` propagation |
| **Iterator Fusion & Macros** | `.iter()`/`.into_iter()` + `.filter`/`.map`/`.enumerate`/`.take`/`.skip`/`.rev`/`.step_by` + `.sum`/`.product`/`.count`/`.fold` (closures & fn paths like `u32::saturating_add`)/`.any`/`.all`/`.find`/`.position`/`.collect`/`.for_each` (including closures with early `return`); `vec!`, `format!`, `println!`, `eprintln!`, `assert*!`, `debug_assert*!`, `matches!`, `dbg!`, `panic!`, `todo!`, `unreachable!`, `unimplemented!`, `write!` | Zero-allocation fused Blood `for`/`while` loops (with isolated `loop { ... break }` for closure `return`s) and native Blood assertions/formatters |
| **Graceful Partial Mode** | Unsupported constructs (e.g. `async fn`, inline `asm!`, >64-bit fn-body literals) | Valid `assert(false) // TODO(2blood): <reason>` stub + structured JSON report (or exit `1` under `--strict`) |

---

## CLI Reference

```text
2blood plan <DIR_OR_CARGO_TOML> [--features ...] [--no-default-features] [--target-os OS] [--target-arch ARCH] [--crates ...] [--json]
2blood translate <SRC> [OUT_DIR] [FLAGS]
2blood workspace <DIR_OR_CARGO_TOML> <OUT_DIR> [FLAGS]
2blood diagnose <OUT_DIR> [--blood-bin PATH] [--max-clusters N] [--json]
2blood spec dump [--blood | --rust | --rules]
2blood spec validate [--blood-bin PATH] [--blood-spec FILE] [--rust-spec FILE] [--json]
2blood bridge <SRC> <OUT_DIR> [--batch] [--build]
2blood bench <SRC> [--iters N]
2blood mcp --stdio
2blood --version | --help | <subcommand> --help
```

**Deterministic exit codes:** `0` ok, `1` CLI/config error, `2` Rust parse error (`--strict`), `3` blocked items (`--strict`), `4` `blood check` failed, `5` `blood test`/`--verify` failed.

| Flag | Purpose |
| :--- | :--- |
| `--stdout` | Emit transpiled Blood source directly to stdout |
| `--namespace NS` | Blood namespace name (default: `baport`) |
| `--package` | Emit `package.blood` alongside generated source |
| `--bridge` | Generate C-ABI `exports.blood` + Rust/Python/Go/C/Node-API host bindings |
| `--batch` | Emit `_batch` ABI wrappers for unary numeric exports |
| `--build` | Build `staticlib` and `cdylib` via `blood build --release` |
| `--verify` | Differentially verify generated Blood against the reference Rust compiler |
| `--compiler PATH` | Reference compiler for `--verify` (default: `rustc`) |
| `--edges` | Include boundary vectors (`MIN`, `MAX`, `-0.0`, `INFINITY`, `NEG_INFINITY`, byte slices) |
| `--count N` / `--seed S` | Sample count per function (default `32`) and PRNG seed (default `42`) |
| `--bench` | Compare native Rust vs Blood execution latency during `--verify` |
| `--blood-spec FILE` | Override compiled-in Blood target spec TOML (e.g. [`/specs/blood-0.0.30.toml`](/specs/blood-0.0.30.toml)) |
| `--rust-spec FILE` | Override compiled-in Rust→Blood mapping spec TOML (e.g. [`/specs/rust-to-blood.toml`](/specs/rust-to-blood.toml)) |
| `--rules FILE` | Load declarative per-project agent overlay rules (`port-rules.toml`: live `[[type_map]]`, `[[method_map]]`, `[[macro_map]]`, renames, skips, `ffi_link`) |
| `--integration-tests` | Translate Cargo `tests/*.rs` integration test targets in `workspace` mode |
| `--check` | Run `blood check --all-errors` on the generated Blood package and print full diagnostics |
| `--blood-bin PATH` | Override path to `blood` binary used by `--check`/`--test`/`--build`/`--verify` |
| `--crates LIST` | Filter workspace members to comma-separated crate names (retaining transitive in-workspace `deps:`) |
| `--cfg KEY[=VAL]` | Enable custom `#[cfg(...)]` flag or key/value pair (e.g. `--cfg feature=serde`) |
| `--target-os OS` | Override target OS for `#[cfg(target_os = "...")]` evaluation (default: `linux`) |
| `--target-arch ARCH` | Override target arch for `#[cfg(target_arch = "...")]` evaluation (default: `x86_64`) |
| `--strict` | Exit non-zero if any function is blocked or has parse errors |
| `--json` | Emit machine-readable JSON summary report |
| `--no-tests` / `--no-docs` | Omit `#[test]` lowering or doc comments |

---

## Architecture

```text
Rust 1.101.0 source (.rs / Cargo.toml)
   │
   ├──► src/lexer.blood        Zero-copy [u8] span tokenizer (nested /* */, raw/C/byte strings)
   ├──► src/parser*.blood      Recursive-descent + Pratt parser → flat u32 arena (src/ast.blood)
   ├──► src/sema*.blood        Symbol table, type mapping, mut/needs/fails call-graph propagation
   ├──► src/emit*.blood        Single-buffer std.bytes.Bytes emitter, iterator fusion, macro lowering
   ├──► src/workspace.blood    Multi-file crate/mod tree resolver + translation.json report
   ├──► src/bridge.blood       Multi-host C-ABI bridge (exports.blood, rs/py/go/h/node)
   └──► src/verify.blood       Differential harness compiling blood staticlib vs rustc
```

| Module | File(s) | Responsibility |
| :--- | :--- | :--- |
| **Tokens & Lexer** | [`src/token.blood`](/src/token.blood), [`src/lexer.blood`](/src/lexer.blood) | Zero-copy spans, Rust 2024 tokens, weak `union`, nested block comments, raw & C-strings |
| **Arena AST & Parser** | [`src/ast.blood`](/src/ast.blood), [`src/parser.blood`](/src/parser.blood), [`src/parser_item.blood`](/src/parser_item.blood), [`src/parser_expr.blood`](/src/parser_expr.blood) | Flat `u32` `id_pool` arena (no per-node `Vec` allocations), full items/exprs/patterns/let-chains/const-generics |
| **Semantic Analysis** | [`src/sema.blood`](/src/sema.blood), [`src/sema_types.blood`](/src/sema_types.blood) | Struct/enum/trait/method tables, Rust→Blood type mapping, keyword escaping, transitive `mut`/`needs`/`fails` |
| **Code Emitter & Macros** | [`src/macro_expand.blood`](/src/macro_expand.blood), [`src/emit.blood`](/src/emit.blood), [`src/emit_expr.blood`](/src/emit_expr.blood), [`src/emit_iter.blood`](/src/emit_iter.blood), [`src/emit_macros.blood`](/src/emit_macros.blood) | Boolean `#[cfg(...)]` evaluator (`CfgContext`), recursive `macro_rules!` expansion, Blood `v0.0.30` codegen, iterator chain fusion, lossless 128-bit const splitting, honest `// TODO(2blood)` stubs |
| **Declarative Specs** | [`src/spec_tables.blood`](/src/spec_tables.blood), [`specs/blood-0.0.30.toml`](/specs/blood-0.0.30.toml), [`specs/rust-to-blood.toml`](/specs/rust-to-blood.toml) | Target/mapping/capability/keyword/unsupported TOML specs, `PortOverlayRules` merger, and Blood probe generator |
| **Tooling, MCP & CLI** | [`src/bridge.blood`](/src/bridge.blood), [`src/verify.blood`](/src/verify.blood), [`src/workspace.blood`](/src/workspace.blood), [`src/mcp.blood`](/src/mcp.blood), [`src/cli.blood`](/src/cli.blood), [`src/main.blood`](/src/main.blood) | `plan`, `diagnose` (full-template clusters), `spec dump [--blood\|--rust\|--rules]\|validate`, `mcp --stdio` (`7` tools), active `mod`-tree discovery, cross-file aliases, multi-crate `sourcemap.json`, C-ABI bindings, verifier, CLI |
| **Test Suites** | [`src/lexer_tests.blood`](/src/lexer_tests.blood), [`src/parser_tests.blood`](/src/parser_tests.blood), [`src/macro_cfg_tests.blood`](/src/macro_cfg_tests.blood), [`src/spec_tables_tests.blood`](/src/spec_tables_tests.blood), [`src/sema_tests.blood`](/src/sema_tests.blood), [`src/emit_items_tests.blood`](/src/emit_items_tests.blood), [`src/emit_tests.blood`](/src/emit_tests.blood), [`src/iter_tests.blood`](/src/iter_tests.blood), [`src/tooling_tests.blood`](/src/tooling_tests.blood) | `621/621` unit, live E2E `blood check`, overlay-rules, runtime, MCP, spec-probe, and verifier tests |

---

## Build from Source

### Reproducible Zero-Nix Workspace (`vsection`)

```sh
WORK=$(vsection up -c system.conf --name r2b-dev --worktree . --branch dev --print-path)
vsection exec r2b-dev --cwd /work -- blood check
vsection exec r2b-dev --cwd /work -- blood test
vsection exec r2b-dev --cwd /work -- blood build --release --opt 3 -o /tmp/2blood
vsection down r2b-dev
```

[`/system.conf`](/system.conf) and [`/system.lock`](/system.lock) pin **Blood `v0.0.30`**, **Rust `1.101.0`**, and **Clang 21 + LLD 21** with SHA-256 verification and zero host Nix requirement.

### Direct Blood `v0.0.30` Build

```sh
blood check
blood test
blood build --release --opt 3 -o 2blood
```

---

## Honest Limits

- **No procedural macro expansion or Cargo build-script execution:** `2blood` operates purely on Rust syntax and semantic analysis without loading `rustc_private`. Proc-macros, unexpanded third-party macros, `env!`/`option_env!`, `file!`, `offset_of!`, and expression-position `thread_local!` emit explicit `// TODO(2blood)` stubs and diagnostics rather than fake values.
- **`async`/`.await`, inline `asm!`, `transmute`, and unsafe raw pointers (`*const T`/`*mut T`, `addr_of!`, `slice::from_raw_parts`):** Emit honest blocked stubs rather than unsound code or silent null pointers; use `--strict` to fail CI on any stubbed function.
- **128-bit arithmetic inside function bodies:** `u128`/`i128` constants >64-bit split losslessly into `(u64, u64)` `(lo, hi)` pairs, while >64-bit literals/128-bit `from_*_bytes` inside function bodies are flagged as unsupported instead of truncating silently.
- **`--edges` on unchecked integer arithmetic:** Inputs such as `i32::MIN + i32::MIN` intentionally panic on the Rust reference side under `rustc -C overflow-checks=yes`.
- **Borrow-checker aliasing & custom `Drop`:** Complex mutable reference graphs, interior mutability (`Cell`/`RefCell`), and custom destructors require manual review after translation.
- **Real-world multi-crate coverage is improving:** On our 14-crate corpus, parsing succeeds with `0` errors across `6,952` functions, but `13/14` crates still require manual porting for unlowered stdlib/trait-call/const-generic items (see `translation.json` `blocked_reasons` and `--check` output).

---

## Contributing & Security

- Read [`/CONTRIBUTING.md`](/CONTRIBUTING.md) for the `vsection` workflow and regression-test guidelines.
- Report security issues via [`/SECURITY.md`](/SECURITY.md).
- Release history lives in [`/CHANGELOG.md`](/CHANGELOG.md).

## License

[MIT](/LICENSE)

# Changelog

All notable changes to `2blood` (formerly `rust2blood`) are documented in this file.

## [v0.5.0] - 2027-01-02

### Added
- **Generic trait-method lifting & complete `--rules` overlay wiring (`src/{emit,emit_expr,spec_tables,emit_macros}.blood`, `specs/rust-to-blood.toml`):**
  - Lifted generic trait methods out of `trait` and `impl Trait` blocks when `!ctx.blood_spec.allow_generic_trait_methods` (cuts `trait_call`/other corpus errors **`41 -> 3`, `-92.7%`**).
  - Cascading `[skip] items` across matching `struct`/`enum`/`trait` declarations and their `impl` blocks, plus scoped `"Type::method"` skipping.
  - Extended `--rules` / `rust_spec` lookups to qualified/associated calls (`is_assoc = true`, `{args}` placeholder, wildcard `receiver = "*"` fallback in `lookup_method_map`), `dyn Trait` types (`overlay_rules.type_map`), match-arm `[[const_map]]` (before `_` flattening), and `[[trait_map]]` overlay round-trip support.
  - Documented `{recv}`, `{0}`, `{args}`, `receiver = "*"`, `is_assoc`, `[[trait_map]]`, and scoped `[skip]` in `dump_overlay_rules_template_toml()`.
  - Verified Blood `0.0.30` `std.sys.IoError { kind: std.sys.IoKind, path: str }` (`IoKind.Other { code: i32 }`) and added official entries: `std::io::Error::new`, `io::Error::new`, `Result::unwrap_err`, `String::new`, `char::default` (and documented `core::array::from_fn`/`std::array::from_fn` under `[[unsupported]]`).
- **Agent ergonomics & `mod`-tree / macro scale (`src/{cli,workspace,macro_expand}.blood`):**
  - `2blood translate <SRC> <OUT> --check` auto-enables `--package`.
  - `2blood diagnose` ranks `syntax` clusters **first**, attaches `sample_snippet`, and surfaces `cli_error` when `blood check` fails without diagnostics.
  - `2blood plan` and active `mod`-tree discovery honor `--features`, `--no-default-features`, `--target-os`, `--target-arch`, and `--cfg` (including `any(...)`).
  - Qualified and `r#`-clean `sourcemap.json` lookup in `diagnose`; recursive `ws_collect_macros_from_item` for inline `mod` `macro_rules!`; raised `me_match_seq` `max_count` (`512 -> 4096`) and `fuel` (`65536 -> 262144`) for `define_keywords!`-scale item macros.

### Fixed
- **UTF-8-safe truncation (`ws_truncate_utf8`, `src/workspace.blood`):** snapped byte cutoffs (`96` / `120` / `300`) back past `0x80` continuation bytes in `diagnose` normalization, `sample_snippet`, and `cli_error` (`#122` review finding).
- **Round 5 codegen & hygiene (`src/{emit,emit_expr,emit_macros}.blood`):**
  - Guarded `.as_str()` stripping on non-`String` user structs (`Alphabet.as_str()`).
  - Lowered `Result.unwrap_err()` and `str.fmt(f)`; parenthesized struct-literal-headed `match` scrutinees; filtered inline `#[cfg(...)] mod` blocks (preserving `mod tests` when `emit_tests` is enabled).
  - Escaped Blood keywords (`${r#namespace}`) and flattened `crate.`/`crate::` paths inside `format!`/`write!` interpolation (without touching struct field accesses).
  - Resolved all 3 `#111` minors: overflow-safe signed `abs_diff`, word-boundary `Display +` check, and single-pass `emit_method_template` placeholder substitution.
- **Parser regression tests (`src/parser_tests.blood`):** added Wave 5 coverage for turbofish calls, `PatKind.Or` `@` binders (`Ast.find_at_pat_binder`), and nested double-qualified UFCS `ast.qpaths`.

### Verified (`v0.5.0` Release Gate)
- Pure-Blood source tree (`29` `.blood` files in `src/`, `20` prod files = `76,280` LOC, `9` test files, `0` `.c`/`.h`, `0` `std.Unsafe`) and `@professor` 6-point gate: **PASS** (`0` Blockers, `0` Majors, `0` hardcodes/silent stubs).
- Colab VM (`blood 0.0.30`): `blood check --all-errors` OK; `blood lint --json` `0` errors; `blood test --all-reaching`: **`621/621` passed** (`0` failed, `0` skipped, `0` refused); `2blood spec validate --json`: **`ok: true`** (`73` type maps, `41` method maps).
- 14-crate corpus (`v0.4.0` → `v0.5.0`): total errors **`1,133 -> 1,044` (`-89`)**, `other`/trait_call **`41 -> 3` (`-92.7%`)**, `num-traits` `435 -> 372`, `serde_core` `76 -> 57` (`trait_call=0`), `dup=0`, `view_esc=0`, `parse=0`, `itoa` `PASS`.

## [v0.4.0] - 2027-01-02

### Added
- **Live `--rules` overlay wiring & `[[macro_map]]` (`src/{spec_tables,emit_macros,emit,emit_expr}.blood`, `specs/rust-to-blood.toml`):**
  - Added `MacroMapEntry`, `[[macro_map]]` TOML parsing (`action`: `"noop"` -> `{}` | `"emit"` -> `body`), `lookup_overlay_macro(rules, name)`, and `dump_overlay_rules_template_toml()`.
  - Exposed **`2blood spec dump --rules`** emitting a copy-paste-ready `port-rules.toml` template documenting all overlay sections (`[skip]`, `[[rename]]`, `[[type_map]]`, `[[trait_map]]`, `[[method_map]]`, `[[const_map]]`, `[[macro_map]]`, `[[unsupported]]`, `[[ffi_link]]`).
  - Wired `overlay_rules.type_map` + `rust_spec` `OsString`/`OsStr` into `emit_type_inner`, `overlay_rules.method_map` (`{recv}`/`$self`/`{N}`/`$N`) into `emit_method_call`, and `overlay_rules.macro_map` into `emit_macro_call` (verified live by `w4d_overlay_rules_end_to_end`).
  - Added official Rust `core`/`std` spec entries (`std::env::args_os`, `std::ops::{Range, RangeInclusive, Bound}`, `i*/u*::abs_diff`, `i*::rem_euclid`, `std::time::UNIX_EPOCH`; documented `RangeToInclusive` and `BufReader` under `[[unsupported]]`).
- **Workspace & AST hardening (`src/{ast,parser,workspace,cli}.blood`):**
  - Added `ast.macro_tys: Vec<MacroTyInfo>` + `Ast.find_macro_ty(ty_id)` for macro invocations inside generic type argument lists (calling `mark_unsupported` instead of leaking raw `!` syntax).
  - Active `mod`-tree file discovery (skipping orphan and commented-out `.rs` files, falling back only when no `lib.rs`/`main.rs` exists).
  - Cross-file generic `pub type` aliases with simultaneous single-pass identifier substitution (`ws_subst_idents_simultaneous`) and cross-file `use X as Y` alias resolution.
  - Bare-call-only sibling-submodule `priv fn` collision mangling (`ws_replace_bare_fn_call_in_line`, leaving `.method()`, `.field`, and local bindings untouched).
  - Single-file `translate --features` / `--no-default-features` support.

### Fixed
- **Empty `macro_rules!` & precedence (`src/{macro_expand,emit_macros}.blood`):** `expand_macro_call` now returns `.Some("")` for valid empty expansions (`($($tt:tt)*) => {}`); `emit_macros` checks `lookup_overlay_macro`, `ctx.rust_spec`, and crate-local `macro_rules!` before falling back to unsupported built-in diagnostics.
- **Multi-line `#[cfg_attr(...)]` attribute skipping (`src/workspace.blood`):** `ws_skip_attr_lines` tracks bracket depth across all 5 attribute-skip sites (resolving `clap_builder/src/builder/arg.rs` `2189:19` dangling attribute parse errors).
- **Deep emitter & diagnostics fixes (`src/{emit,emit_expr,workspace}.blood`):**
  - Lowered `rem_euclid`, signed-to-unsigned `abs_diff`, `std::env::args_os` -> `std.os.args()`, `-> impl Display + 'a` -> `str`, `<[T; N]>::try_from(v)` -> `Result.Ok(v)`, tuple-struct param destructuring (`.f0`), width-safe bitwise `!lit`, associated-fn trait-impl trampolines (no `val.` without `self`), generic enum `Self::Variant` -> `.None`, `super::Enum::*` in fn bodies, and `strip_self` / `crate::` flattening in type paths.
  - Full-template `2blood diagnose` clustering (checking `type_mismatch` before `expected `), accurate `impl` method `source_map` entries (`kind: "method"`), and populated `rust_line` on multi-crate `sourcemap.json`.

### Verified (`v0.4.0` Release Gate)
- Pure-Blood source tree (`29` `.blood` files in `src/`, `20` prod files = `75,830` LOC, `9` test files, `0` `.c`/`.h`, `0` `std.Unsafe`) and `@professor` 6-point gate: **PASS** (`0` Blockers, `0` Majors, `0` hardcodes/silent stubs).
- Colab VM (`blood 0.0.30`): `blood check --all-errors` OK; `blood lint --json` `0` errors; `blood test --all-reaching`: **`613/613` passed** (`0` failed, `0` skipped, `0` refused); `2blood spec validate --json`: **`ok: true`** (`73` type maps, `36` method maps); `2blood spec dump --rules`: `RC=0`.
- Round 4 crates & 14-crate corpus: `chrono` `81 -> 15` diagnostics (`-81.5%`, `parse_err=0`); `clap` `parse_err=0`; 14-crate corpus `1,148 -> 1,133` total (`blocked` `980 -> 948`, `type` `10 -> 5`, `itoa` `PASS`).

## [v0.3.0] - 2027-01-02

### Added
- **Data-driven versioned spec engine (`specs/blood-0.0.30.toml`, `specs/rust-to-blood.toml`, `src/spec_tables.blood`, `src/spec_tables_tests.blood`):**
  - Declarative `BloodTargetSpec`, `RustMappingSpec`, `CapabilityEntry`, `TypeMapEntry`, `TraitMapEntry`, `MethodMapEntry`, `ConstMapEntry`, `UnsupportedEntry`, and zero-dep TOML loader/dumper matching compiled-in defaults.
  - Declarative agent overlay rules (`PortOverlayRules`, `RenameRule`, `FfiLinkRule`, `load_overlay_rules_toml`, `merge_overlay_rules`) via `--rules <port-rules.toml>` so agents apply per-project overrides without hand-editing generated `.blood` files.
  - Live target compatibility probe (`generate_blood_probe_source`, `2blood spec dump|validate`).
- **Agent-first CLI & native MCP server (`src/mcp.blood`, `src/cli.blood`, `src/workspace.blood`):**
  - **`2blood plan <DIR_OR_CARGO>`:** read-only topological DAG, disjoint parallel shard waves, missing required vs optional deps, feature flags, hotspots, and estimated blocked items (`schema_version: 2`).
  - **`2blood diagnose <OUT_DIR>`:** parses `blood check --all-errors`, joins with `sourcemap.json` (`blood_file:line -> rust_file:line + rust_symbol`), and returns deduplicated impact-ranked error clusters.
  - **`2blood spec dump|validate`** with `--blood-spec`, `--rust-spec`, and `--blood-bin`.
  - **`2blood mcp --stdio`:** Pure-Blood JSON-RPC 2.0 MCP server exposing `7` tools (`2blood_plan`, `2blood_translate`, `2blood_workspace`, `2blood_diagnose`, `2blood_bridge`, `2blood_verify`, `2blood_spec_validate`), with JSON-escaped `out_dir` and raw-byte `\n`-framed UTF-8 stdio reading.
  - `--integration-tests` (`tests/*.rs`), `Ffi.links` from `#[link]`/`extern "C"`+overlays, subcommand `--help`, and deterministic exit codes (`0` ok, `1` CLI/config, `2` parse, `3` blocked, `4` check fail, `5` test/verify fail).
- **Deep systems lowering (`src/{emit,emit_expr,sema_types,macro_expand,emit_macros}.blood`):**
  - `TranspileOutput.source_map` (`SourceMapEntry`) powered by O(log N) `Ast.byte_offset_to_line`.
  - Pure-Blood `U128` helper gated on `!blood_spec.has_native_u128`.
  - Direct-style `async fn` -> `needs { std.tasks.Tasks }` (keeping trait impls pure).
  - `Display -> impl std.Show` bridge (skipping already-derived types).
  - `#[cfg_attr(pred, attrs...)]` directive evaluator (nested + multi-attr) and recursive `expand_macro_call_items`.

### Fixed
- **Closes `#122`** (`either` `Either<L, R>.Item` = `0` hits in corpus via stdlib `core::iter` supertrait `Item` lift; `0` open issues remaining).
- Replaced `try std.num.parse_{u64,i64}` (2-failure mismatch in Blood `0.0.30`) with explicit `catch` arms in `specs/rust-to-blood.toml`, `src/spec_tables.blood`, and `src/emit_expr.blood`.
- NaN-safe `PartialOrd::partial_cmp`; `compute_cfg_skipped_impl_fns` now uses active `ctx.cfg_ctx` + leading-attr `extract_item_cfg_pred`.
- Escaped `out_dir` in `2blood_bridge` MCP JSON response, raw-byte chunk-safe UTF-8 framing in `run_mcp_stdio`, and `ws_opts.strict` check in `2blood_workspace`.

### Verified (`v0.3.0` Release Gate)
- Pure-Blood source tree (`29` `.blood` files in `src/`, `20` prod files = `74,543` LOC, `9` test files, `0` `.c`/`.h`, `0` `std.Unsafe`) and `@professor` 6-point gate: **PASS** (`0` Blockers, `0` Majors, `0` hardcodes/silent stubs).
- Colab VM (`blood 0.0.30`, `clang 19.1.1`, `rustc 1.101.0`): `blood check --all-errors` OK; `blood lint --json` `0` errors (`1,015` warnings, `68` advice); `blood test --all-reaching`: **`599/599` passed** (`0` failed, `0` skipped, `0` refused); `2blood spec validate --json`: **`ok: true`** (`69` type maps, `20` method maps).

## [v0.2.1] - 2027-01-02

### Fixed
- **Wave 2F micro-polish & issue closures (`#128`, `#133`; `#122` remains open for callback `Self::Item` in `either`):**
  - `replace_whole_ident` prevents substring mangling (`BString` is no longer rewritten to `Bstr`).
  - Flattened intra-crate `crate::` paths in `lower_pat_path`.
  - Resolved local fn-body `use Enum::*` and `use Enum::{A, B}` (including `Ordering::{Less, Equal, Greater}`).
  - Extended `resolve_const_pat` 3+-segment enum variant check to `match` OR-patterns (`A::CR | A::LF`).
  - Lowered `char::from_digit` and `PartialOrd::partial_cmp`; marked `u128`/`i128::from_str` honestly via `mark_unsupported`.
  - Wired `cfg_item_select_winner` into `emit_impl_decl` for trait & inherent impl deduplication (`#128`).
  - Sanitized remaining non-ASCII Unicode identifiers in `lower_pat_path` `Self::` + `.Struct` pattern fields and added trailing commas to `to_discriminant`/`emit_match` arms (`#133`: `0` non-ASCII non-comment lines and `0` syntax errors in `icu4x-calendrical/src/hebrew_keviyah.blood`).
  - Snapped UTF-8 continuation bytes in `extract_item_cfg_pred` and `workspace.blood` lookback (fixes `bytes` `utf8_boundary` crash).
  - Reverted identity `struct_impl_assocs` rule and scoped sibling assoc lifting to `Self::<Assoc>` refs (restores `itoa` `PASS` and removes unused `Item` from `Either.extend`).
  - Activated Cargo `[features] default = [...]` automatically unless `--no-default-features` is set, and replaced raw `contains("[workspace]")` with section-header detection.
- **Additive Wave 3A AST prep (`af4b061`):** Added `ast.const_params`, `ast.where_bounds`/supertraits, `ast.cfg_attr_directives`, `ast.repr_attrs`, and O(log N) `Ast.byte_offset_to_line`.

### Verified (`v0.2.1` Release Gate)
- `@professor` 6-point gate: **PASS** (`0` Blockers, `0` Majors, `0` hardcodes/silent stubs).
- Colab VM (`blood 0.0.30`): `blood check --all-errors` OK; `blood lint --json` `0` errors (`943` warnings, `55` advice); `blood test --all-reaching`: **`582/582` passed** (`0` failed, `0` skipped, `0` refused).
- 14-crate corpus (`v0.2.0` → `v0.2.1`): `itoa` **PASS** (`37` fns, `0` err); `bytes` crash fixed; `1,156 → 1,138` total Blood errors (`syntax` `12 → 4`, `unbound` `1,094 → 1,082`, `parse` `0`, `view_esc` `0`).

## [v0.2.0] - 2027-01-02

### Changed
- Renamed repository and CLI from `rust2blood` (`cinderflaer/rust2blood`) to **`2blood`** (`cinderflaer/2blood`); Blood package/namespace is `twoblood` (`v0.2.0`, `toolchain: "0.0.30"`) since Blood identifiers cannot start with a digit.
- Updated CLI `--version` (`2blood 0.2.0 (pure Blood v0.0.30)`), help text, `// TODO(2blood):` diagnostics, `system.conf`, GitHub Actions workflows, docs, and `docs/assets/2blood-header.svg`.
- **Anti-benchmaxxing purge (0 Blockers, 0 Majors, 0 third-party/corpus hardcodes across all 18 production files):** Removed hardcoded third-party crate/symbol shims (`log`/`tracing`, `izip!`, `smallvec!`/`thin_vec!`, `static_assertions`, `cfg_if!`, `bitflags!`, `newtype_index!`, `subtle`, `fastcpy`, `PercentDecode`, `ThinVec`/`SmallVec`/`Fx*`/`IndexMap`/`OnceCell`, `slice::Iter<` text scan, `add_edge`/`dijkstra`/`graph`, `put_at`) and replaced silent fake stubs (`ptr::from_ref`/`from_mut`/`read`/`write`/`copy`, `transmute`, `MaybeUninit::uninit`, `from_utf8_unchecked`, `slice::from_raw_parts`, `env!`, `option_env!`, `file!`, `offset_of!`, `addr_of!`, `thread_local!` expr position) with honest `mark_unsupported` diagnostics.
- **CLI & workspace UX:** Added `--cfg KEY[=VAL]`, `--target-os OS`, `--target-arch ARCH`, `--blood-bin PATH`, and `--crates LIST` (with transitive in-workspace `deps:` closure and exit `1` on zero matches); inferred `[package].name`/`[package].version` from `Cargo.toml`; scoped `type` aliases per-module to prevent cross-module collisions; excluded disabled `optional = true` deps from `missing_deps`; stopped crawling nested sub-manifests on single-`[package]` crates; filtered nested `#[cfg]` `mod` files into `cfg_skipped_files`; printed full `blood check --all-errors` output; emitted per-file `blocked_reasons: [...]` in `translation.json` with `0o644` permissions; migrated bridge/verify manifests to Blood `v0.0.30` `Ffi.links`.

### Fixed
- **Parser & AST (`#124`, `#125`, `#131`, `#132`, `#133`):** Added `sanitize_unicode_ident`/`sanitize_unicode_path` + UTF-8 BOM skip; bare trait-object `+` bounds & `for<'a>` HRTBs in generics; structured `ast.qpaths` (`<_>::method`, `<Type as Trait>::Assoc`, `<[T]>::method`); `@` subpatterns (`Ast.find_at_pat_binder`, `_ @ Pat`); `#[cfg]` preserved across items/`impl`/`trait`/`const`/`type`/`use`/fields/variants/arms/stmts/exprs; `extern_blocks`/`unions`/`neg_impl_ids`/`awaits`/`async_blocks`; contextual `safe fn`/`safe static` inside `unsafe extern "C"`; `()`/`[]`/`{}` delimiters, raw idents, and trailing `;` on `macro_rules!`.
- **Macros & `#[cfg]` (`#128`, `#129`):** Added `CfgContext` boolean evaluator (`all`/`any`/`not`/`true`/`false`/`feature`/`target_*`/`test`/`debug_assertions`) and mutual-exclusion dedup (`cfg_preds_mutually_exclusive`, `cfg_item_select_winner`); normalized `core::`/`std::`/`alloc::` built-in macros; prevented nested unsupported arg macros from dropping outer `assert_eq!`; added `register_macro_def`/`lookup_macro_def` and `expand_macro_call_recursive`; nested repetition var collection; string/char/comment-aware `cfg_if`/`cfg_select` evaluators; lifetime-safe comma/pattern splitters; `{self}`/`{self.field}` renaming to method `self_ident` in `format!`/`write!`/`writeln!`; accurate missing-file diagnostics for `include_str!`/`include_bytes!`.
- **Sema & Emitter (`#121–#124`, `#126`, `#127`, `#129–#133`):** Prevented empty `<>` on const-generic traits; lowered `Self::Item`/`Vec<A::Item>`/`<C as Trait>::Assoc` and `<_>::method`; depth-aware `Fn*` splitter (no `|...| -> R` pipe syntax, `char -> u32` inside `Fn*` sigs); tuple/slice/struct destructuring assignments; local `use` in fn bodies with single-line comments; `map_err` bare ctor beta-reduction; `enum_variants_map` ALL-CAPS variant recognition; 1-arg `unwrap_or_else(|e| ...)` -> `match`; `let [a, b]` & `if let [pre, s @ .., suf]` slice lowering; `Map::retain(|k, v| ...)` with destructuring; `move` inference for bare generic ctor params; `NonNull<T>` -> `std.ffi.MutPtr<T>`, `Ordering` (`uses_atomic_ordering`), `std.sys.{IoKind,Ipv4Addr,Ipv6Addr,IpAddr}`, `Range{Full,From,To}`, `Cow::from`, `PartialEq::{eq,ne}`, `from_str`/`from_{be,le,ne}_bytes`, guarded `.as_bytes()`, `then_some`, ASCII-guarded `trim_{start,end}_matches`, overflow-safe `int pow`; no `mut <literal>`; rvalue `mut` receiver hoisting; exact `std.Range` derive filter; blocked `#[test]` emitted as `test "..." { assert(false) }`; `r#from_from__` collision fix.

### Verified (`v0.2.0` Release Gate)
- Pure-Blood source tree (`26` `.blood` files in `src/`, `18` prod files = `70,006` LOC, `0` `.c`/`.h`, `0` `std.Unsafe`) and `@professor` 6-point anti-benchmaxxing gate: **PASS** (`0` Blockers, `0` Majors, `0` hardcodes/silent stubs).
- Colab VM (Ubuntu 24.04.5 `x86_64`, Blood `v0.0.30`, `clang 19.1.1`, `rustc 1.101.0`): `blood check --all-errors` OK; `blood lint --json` `0` errors (`946` warnings, `56` advice); `blood test --all-reaching`: **`578/578` passed** (`0` failed, `0` skipped, `0` refused).
- 14-crate real-world Rust corpus (`v0.1.14` → `v0.2.0`): `0` parse errors across `6,952` functions; `1,222 → 1,076` Blood errors on 13-crate apples-to-apples comparison (`1,156` total including `serde_core`'s expanded `711` fns); `1/14` zero-error pass (`itoa`); `980` honestly blocked.

## [v0.1.14] - 2027-01-02

### Changed
- **Blood `v0.0.30` upgrade & release:**
  - Audited `9c45242` and all manifest/codegen/bridge emitters against Blood `v0.0.30` (`blood rewrite --to 0.0.30 --from 0.0.26`: `0` files changed; `blood rewrite --pass ffi-links`: `0` files changed; zero `pub impl`, zero `pub`/`priv` on `impl` methods, bridge/verify manifests emit `Ffi { symbols: [...] }`).
  - Added `toolchain: "0.0.30"` to generated root manifests (`cli.blood` `--package`, `workspace.blood` `ws_emit_workspace_blood`, standalone `ws_emit_package_blood`, `ws_emit_verify_package_blood`, `bridge.blood` `gen_package_blood`); omitted `toolchain:` from workspace member `package.blood` files to match Blood `v0.0.30`'s root-only `toolchain` rule.
  - Bumped `package.blood` and CLI `--version` output to `0.1.14` (`rust2blood 0.1.14 (pure Blood v0.0.30)`).
  - Updated `README.md`, `CONTRIBUTING.md`, and `benches/README.md` references from `v0.0.26`/`v0.1.13` to `v0.0.30`/`v0.1.14` (and corrected `src/` file count claim to `25` `.blood` files).
- **Verified `v0.1.14` release gate (Ubuntu 24.04.5 `x86_64`, Blood `v0.0.30`, `clang 19.1.1`, `rustc 1.101.0`):**
  - `blood check`: `ok: check`; `blood lint --json`: `0` errors (`901` warnings, `49` advice); `blood test --all-reaching`: `537/537` passed (`0` failed, `0` skipped, `0` refused); `blood build --release --opt 3`: OK (`7,549,656` bytes).
  - CLI smoke gates: `translate benches/medium_module.rs --package --check --json` (`15` translated, `0` blocked, `0` errors); `translate benches/small_numeric.rs --verify --count 32 --seed 42 --json` (`passed:true`, `8` fns, `256` samples); `bridge benches/small_numeric.rs --batch` (valid `package.blood` with `toolchain: "0.0.30"` + `Ffi { symbols }`); `workspace --check --verify` on single-crate Cargo package (`check_ok:true`, `verify_ok:true`, `1` fn verified).
  - Local `vsection run -c system.conf`: verified `blood 0.0.30`, `rustc 1.101.0`, `clang 21.1.8`.

## [v0.1.13] - 2026-12-30

### Fixed
- **Closes 9 issues (`#112–#120`):**
  - **Parser (`#113`, `#114`, `#115`, `#116`):** Block expressions followed by postfix `.`/`?` fall through to postfix + infix/`as` loops (handles `unsafe { &mut *p }.f = 1` and `unsafe { 1i32 }.min(...) as u32`); Rust 2024 RPIT precise-capturing `+ use<...>` bounds in `parse_type` (`skip_use_capturing_bound`); leading `#![...]` inner attributes and doc comments accepted inside `match` bodies.
  - **Workspace (`#120`):** Added zero-alloc `ws_is_rs_file` (basename `*.rs`, len > 3) and guarded `ws_collect_mod_files`, `ws_parse_cargo_targets`, and `ws_discover_rs_files_ex` (`target_rels`, `bin_dir`, `root_dir`) so non-`.rs` files in `src/`, `#[path = "..."]` overrides, and Cargo targets are skipped.
  - **Items & generics (`#112`):** Merge `impl`- and method-level inline + `where`-clause trait bounds on lowered generic methods (`emit_merged_generics`, `emit_fn_decl`, `emit_stub_fn`) while continuing to drop non-Blood/lowered std traits; handle comments/strings/nested brackets and duplicate `T:` clauses cleanly.
  - **Expressions & patterns (`#117`, `#118`, `#119`):** Byte-slice `strip_prefix`/`strip_suffix` lowered via length + byte loop returning `Option<[u8]>` / `Option<Vec<u8>>` (`str` unchanged); `*d.get_mut(i).{ok_or,ok_or_else,unwrap,expect,?}` assignments lowered to single-eval bounds-checked index writes (guarded against side-effecting receivers via `place_contains_call`, parenthesized `ok_or_else((|| ...))` unwrapped); nested range-binding and `.Or` range patterns preserve bindings and `||`/`&&` guards (including top-level `.Or` expansion and tuple-bind ranges).
- **Verified `v0.1.13` release gate (pure Blood `v0.0.26`):**
  - Pure-Blood source tree (`0` non-Blood files in `src/`, `0` `std.Unsafe`) and Markdown link invariants: OK.
  - `blood check`: `ok: check`; `blood lint --json`: `0` errors (`901` warnings, `58` advice); `blood test --all-reaching`: **`537/537` passed** (`0` failed, `0` skipped, `0` refused); `blood build --release --opt 3`: OK.
  - Adversarial review by `@professor-2` found 2 Major + 2 Minor defects (`#118` receiver double-eval & paren `ok_or_else`, `#119` nested `.Or` ranges & tuple-bind range); all 4 fixed and re-verified (`[Check OK #73]`).
  - CLI smoke gates: `benches/medium_module.rs --package --check` (`15` translated, `0` err); `benches/small_numeric.rs --verify --count 32 --seed 42` (`passed:true`, `8` fns, `256` samples).

## [v0.1.12] - 2026-12-30

### Fixed
- **Closes 47 issues (`#65–#111`):**
  - **Parser & macros (`#68`, `#75`, `#92`, `#93`):** Numeric field indices in tuple-struct literals/patterns (`Wrap { 0: x }`, `Pair { 0: a, 1: b, ..base }`); parenthesized `:expr` closure macro expansions with beta-reduction and `&mut` writebacks (`#75`); outer parens on expr-context `macro_rules!` ops to preserve precedence (`#92`); clear `include_bytes!` fallback diagnostic (`#93`).
  - **Workspace & CLI (`#78`, `#87`, `#93`, `#94`, `#95`, `#96`, `#103`, `#104`):** Active-branch-only `#[cfg(feature = ...)]` / `#[cfg(not(...))]` statement/tail/impl stripping (`#78`, `#94`, `#103`, `#104`; 0 parse errors on `quick-xml-0.41.0` and `serde_json-1.0.157`); private free fn & column-0 hoisted `fn` disambiguation (`#87`, verified on `skrifa-0.44.0`); `include_bytes!` resolution relative to source dir / `CARGO_MANIFEST_DIR` (`#93`); cross-module `@cg:` const-generic arg stripping (`#95`), `@wide_field:` `u128`/`i128` propagation (`#107`), and qualified `mod::Alias` expansion (`#96`).
  - **Items, types & sema (`#66`, `#69`, `#72`, `#73`, `#76`, `#77`, `#80`, `#81`, `#88`, `#89`, `#99`, `#100`, `#102`, `#105`, `#107`):** `Into<prim>` / `fn_bound_substs` generic lowering (`#66`, `#72`); concrete `vec!` type inference without `Vec<_>` leaks (`#69`); const-generic stripping on impls, unknown types, and `{ ... }` brace args (`#73`, `#89`, `#102`); recursive owned slice lowering in `const` compounds (`#76`); `#[repr(u8)]` const/byte/char discriminant eval and dedup (`#77`); forwarding `(&self)` impl collapse (`#80`); `RangeInclusive<T>` -> `std.InclusiveRange` (`#81`); deterministic ASCII `_u<hex>_` identifier encoding (`#88`); `Infallible` -> `()` (`#99`); word-boundary-safe `FnMut` signature prefix stripping & nested `&`/`&mut` stripping (`#100`, `#105`); `(u64, u64)` wide `u128`/`i128` struct fields with cross-module `@wide_field:` (`#107`); `-> &'static [T]` lowered to owned `-> Vec<T>` (`#93`).
  - **Expressions, patterns & operators (`#67`, `#70`, `#71`, `#74`, `#79`, `#82`, `#83`, `#84`, `#85`, `#86`, `#90`, `#91`, `#97`, `#98`, `#101`, `#106`, `#107`, `#108`, `#109`, `#110`, `#111`):** `char::from_u32`/`_unchecked`/`try_from` with pre-truncation source-type range checks, `char::MAX`/`REPLACEMENT_CHARACTER`, and `fmt::Debug::fmt` (`#67`, `#111`); `$$` escaping in `ByteStrLit`/`br"..."` (`#70`); leading `::` stripping and `core::`/`std::`/`alloc::` normalization (`#71`, `#74`); `Self::<Assoc>` substitution (`#79`); removed spurious `loop` wrappers around match-arm `break`/`continue` (`#82`); `wrapping_shl`/`shr`/`rem`/`div` (`#83`, `#109`); `is_some_and`/`is_none_or` fn-path lowering (`#84`); slice patterns with `ip @ ..`, nested `Some([...])`, `d @ lo..=hi`, and `out_binds` in `arm.guard` (`#85`); hoisted `?` compound-assign places (`#86`); `->`-safe turbofish stripping and `OrderedMap` lowering (`#90`); int `!x` -> XOR mask (`#91`); `fmt::Error` -> `"fmt error"` (`#97`); diverging `assert(false)` instead of `Default.default()` (`#98`); `mem::transmute` & `Ptr`/`MutPtr` `offset`/`add`/`sub` stubs without unsafe capability (`#101`, `#110`); signed-bound inclusive `for` ranges guarded at `T::MAX` (`#106`); parenthesized struct/tuple-struct literals in `if`/`while` headers (`#108`).
  - **Iterators (`#65` + variants of `#67`, `#70`, `#74`, `#81`, `#98`):** Resolved `Iterator::Item`/`Self::Item` via `ast.impls`, cloned non-`mut` iterator params, bound `.Map` closure param locals (with `fn_bound_substs` and `override_ret`), handled `char::from_u32`/`_unchecked`/`try_from` with `unary_fn_ret_annot`, stripped leading `::` in `std::iter`/`core::iter` matchers, and recognized `std.InclusiveRange`.
- **Verified `v0.1.12` release gate (pure Blood `v0.0.26`):**
  - Pure-Blood source tree (`0` non-Blood files in `src/`, `0` `std.Unsafe` matches) and Markdown link invariants: OK (fixed broken `/CODE_OF_CONDUCT.md` link in `README.md` left by `e4a3643`).
  - `blood check`: `ok: check`; `blood lint --json`: `0` errors; `blood test --all-reaching`: **`528/528` passed** (`0` failed, `0` skipped, `0` refused); `blood build --release --opt 3`: OK.
  - Adversarial review by `@professor` found 7 Major defects (`#106`, `#85`, `#67`, `#89/#95`, `#100`, `#107`, `#75`); all 7 fixed and re-verified (`[Check OK #49]`).
  - CLI smoke gates: `benches/medium_module.rs --package --check` and `benches/small_numeric.rs --verify --count 32 --seed 42`: OK.

## [v0.1.11] - 2026-12-30

### Fixed
- **Closes 24 issues (`#38–#49`, `#52–#62`, `#64`) plus PR `#63` (`#50`):**
  - **PR `#63` (`#50`):** Move `f32`/`f64` literal suffixes to `let` binding types.
  - **Parser & lexer (`#61`):** Added `TokKind.DotDotDot` for Rust 2015 inclusive range patterns (`...hi`, `a...b`, `MIN...MAX`) while preserving C-variadic `...`.
  - **Workspace & Cargo (`#42`, `#47`, `#48`, `#60`):** Byte-wise UTF-8-safe comparisons (`ws_bytes_eq_at`) in `FnMut` rewriting and `cfg_if!` unwrapping (`#60`); normalized/deduplicated `#[path = "..."]` (`#48`); literal `include!("...")` expansion with cycle/depth guards (`#47`); multi-line + comment-aware `Cargo.toml` feature parsing disabling non-default declared features (`#42`).
  - **Iterators (`#44`, `#59`):** Generalized `zip` RHS `.iter_mut()` write-back across adapters (`.skip`/`.take`/`.enumerate`/`.filter`), sliced bases, and nested mutable `.zip(...)` chains with `defer` write-back on loop exits including labeled `break`/`continue` (`expr_has_loop_exit`).
  - **Items, macros & sema (`#40`, `#52`, `#55`, `#57`, `#62`):** Lifted complex `{...}` debug format args (`#62`); recursive `collect_param_assocs_in_ty` for nested `Add<...>::Output` (`#40`); `pick_self_ident` avoiding `self`/`val` collisions (`#52`); `const_assert*`/`static_assert*` lowering, `fn <method>` trait-impl stubs, and unknown stmt-position macros omitted as comments without poisoning the method body (`#55`); immutable non-interior-mut function-local `static` hoisted to unique module `const` (with `resolve_const_pat` consulting `local_fn_renames`) and mutable/interior-mut statics (including types wrapped in `Option`/`Result`/arrays/tuples) rejected with explicit unsupported diagnostics (`#57`).
  - **Expressions, patterns, closures & maps (`#38`, `#39`, `#41`, `#43`, `#45`, `#46`, `#49`, `#53`, `#54`, `#56`, `#58`, `#64`):** Bare `Some`/`Ok`/`Err` passed as values lowered to closures (`#38`); `Self` substituted with `current_self_ty` in `resolve_const_pat` (`#39`); nested subpattern checks, element typing, and `Option`/`Result.or` in slice/array match arms (`#41`); `.Range` AST lowered before `std.Range` in `.get(...)` (`#43`); preserved generic method turbofish `<T>` while skipping wildcard args via `has_standalone_underscore` (`#45`); `super::`/`self::`/`crate::` module path prefix stripping on local variable collision (`#46`); lazy `match`-based `entry(k).or_insert`/`or_insert_with`/`or_default` with `.clone()` non-Copy `@map_entry:` write-back and shadowing invalidation (`#49`); masked `local_closures` re-entrancy across `.Path`, call inlining, and iterator fn-call adapters (`#53`, `#64`, verified on `toml_parser/src/source.rs`); typed `let` block for parenthesized/binary untyped integer casts (`#54`); stripped `::<...>` segments in `emit_struct_lit` and struct patterns (`#56`); lowered labeled outer `break`/`continue` across nested loops with exit flags, non-int value inference, and value-producing inner loop preservation (`#58`).
- **Verified `v0.1.11` release gate (pure Blood `v0.0.26`):**
  - Pure-Blood source tree (`0` non-Blood files in `src/`, `0` `std.Unsafe`) and Markdown link invariants: OK.
  - `blood check`: `ok: check`; `blood test`: **`468/468` passed** (`0` failed, `0` skipped, `0` refused); `blood build --release --opt 3`: OK.
  - Adversarial review by `@professor` found 5 Major defects (`#49`, `#59/#44`, `#64/#53`, `#58`, `#57`); all 5 fixed and re-verified (`[Check OK]`).
  - CLI smoke gates: `benches/medium_module.rs --package --check` (`15/15` translated, `0` blocked/errors); `benches/small_numeric.rs --verify --count 32 --seed 42` (`passed:true, 8 fns, 256 samples`).

## [v0.1.10] - 2026-12-29

### Added & Hardened
- **227 commits since `v0.1.9`, closing issues `#32–#37`:**
  - `#32`: Parenthesized `??` when lowering `.unwrap_or()` inside binary expressions.
  - `#33`: Iterator chain fusion with `.copied()` and `.cloned()`.
  - `#34`: `str.bytes().map(u32::from).sum()` lowering without `for _ in s` / `u32.r#from(...)`.
  - `#35`: Preserved integer local types and literal suffixes for Blood `0.0.26` inference.
  - `#36`: Const paths in `match` or-patterns no longer emitted as enum variant checks (`is .CONST`).
  - `#37`: Workspace mode preserves `use ... as alias;` imports, accepts single-crate `Cargo.toml`, and runs `--verify`.
- **Universal C-ABI bridge & live `--verify` across all 6 hosts (Blood, C, Rust, Python, Go, Node-API/`.d.ts`):**
  - Tagged payload enums (all 3 Rust variant forms: unit, tuple, and struct variants) via flat `u32` tag + distinct typed scalar slots (`<= 8` payload slots, zero bit-cast/UB), covering by-value, `&T`, `&mut T` (zeroed-slot writeback), `Option<T>` param/return, `Result<T, E>` return, `Result<T, TaggedEnum>` structured error ADTs, inherent `impl TaggedEnum` methods, and SoA `&[T]`/`Vec<T>`/`&mut [T]`/`Vec<T>` returns.
  - Flat/tuple/1-level-nested structs, SoA struct slices/`Vec`/`&mut`/fixed arrays/`Option`, unit enums, inherent `impl` methods, bare `()` unit returns, and `Result<...|(), E>`.
  - Packed UTF-8 `&[&str]`/`&[String]`/`Vec<&str>`/`Vec<String>` params and `Vec<String>`/`Option<Vec<String>>`/`Result<Vec<String>, E>` returns, `Option<&[&str|String]>`/`Option<Vec<&str|String>>`, and `&mut Vec<String>`.
  - Numeric & string `HashMap`/`BTreeMap` (including `Map<String, String>`) and `HashSet`/`BTreeSet` params and returns (sorted on return).
- **Iterators, `CustomIter`, macros & formatting (`Rust 2021/2024`, `1.87+/1.88+`):**
  - `map.iter_mut()` / `values_mut()`, `map_windows`, `Vec::extract_if` (1-arg & 2-arg), `map.extract_if` / `set.extract_if`, `str::split_inclusive` (`.rev()`), closure `slice.split_inclusive.rev()`, `array_chunks::remainder()`, `str::encode_utf16()` (with surrogate pairs), `Iterator::try_find`, `slice.chunk_by_mut`, `rchunks_mut`, `rchunks_exact_mut`, 3-way nested `.zip()`, and `CustomIter.enumerate().rev()`.
  - Qualified macros (`alloc::vec!`, `alloc::format!`, `std::format!`, `core::write!`, `core::writeln!`, `std::print!`/`println!`/`eprint!`/`eprintln!`), aligned alternate-form hex/bin/oct (`{:#>10x}`), scientific notation width/alignment/sign (`{:>12.2e}`, `{:+10.2E}`), `{:02x?}`/`{:02X?}` byte-slice debug hex, Rust 2021 inline captured vars, and `macro_rules!` generating `impl` methods.
- **Workspace & Cargo support:**
  - `--lib`, `--features` / `--no-default-features`, `--test`, `--no-tests` (`#[cfg(test)]` / `#[cfg(all(test, ...))]` stripping via `ws_eval_cfg_expr`), dev-dep stripping, recursive `#[cfg]`, `cfg_if!`, `no_std`, and cross-file metadata.
- **Real-world crate transpilation & emission (`0ce203a`):**
  - Assoc-type primitive trait impls, supertrait path stripping, `Iter<T>` field writeback, `as Self` casts, `get_unchecked(offset..)` range lowering, and `u128::from` same-type elision — flipping `subtle`, `base32`, `percent_encoding`, and `dtolnay/itoa` (`13/24` `--no-tests`).
- **Verified `v0.1.10` release gate (`0ce203a`, `rust2blood 0.1.10 (pure Blood v0.0.26)`, `8.7M` binary):**
  - **Repository gates:** `blood check --all-errors`: `ok: check`; `blood lint`: `0` errors (`822` warnings, `56` advice); `blood test --all-reaching`: **`435/435` PASS** (`334` executed, `101` cached, `0` failed, `0` skipped, `0` refused); `blood build --release`: `ok: built`.
  - **End-to-end suites (vs `917aca9` baseline):** Suite A **`11/11`** check (was `4/11`) + **`11/11` `--verify` vs `rustc`** (was `6/11`); Suite B **`10/10`** (was `2/10`); Suite C **`19/36` FULL / `20/36` `--no-tests`** (`9.5×` baseline `2/36`).
  - **24 GitHub crates:** `24/24` translate (`ws_rc=0`); **`9/24` FULL `blood check`**, **`13/24` `--no-tests` (`54.2%`)**, **`45/45` live native crate tests PASS (`0` fail)**.
  - **Known literal caveats:** `dtolnay/itoa` has `1` blocked stub (`div_rem_1e16` u128), unsigned live parity passes (`0/42/255u8`, `99u32`, `987654321u64`, `std.u64.MAX`), while signed `i*_write` subslice writeback and `Buffer.format` `I::MAX_STR_LEN` remain follow-ups. `sha1-smol` passes `4/4` 20/20B SHA-1 vectors vs `hashlib.sha1`, while `Digest.from_str` roundtrip still fails at runtime.

## [v0.1.9] - 2026-12-28

### Added & Hardened
- **Issue `#31`: Trait impl call sites on `str`, `[u8]` slices, and `std::ffi::CStr`:**
  - `collect_ctx_items` now computes `impl` target types via `ctx.emit_type` (matching `emit_impl_decl` 1-to-1 so `std_ffi_CStr_*` is registered in `ctx.builtin_impl_members`).
  - `emit_path` checks `ctx.builtin_impl_members` for `parts.len() >= 2` paths so `str::method`, `<[u8]>::method`, `CStr::method`, and `std::ffi::CStr::method` all emit exact mangled top-level functions (`str_method`, `slice_u8_method`, `std_ffi_CStr_method`).
- **Compound `where`-clause trait bounds on `impl`-level generic params (Waves 62–62b):**
  - Added `first_clean_trait_bound` with HRTB `for<...>` / `for ` stripping, single-colon associated-type bound rejection (`IntoIterator<Item: AsRef<...>>`), and full Rust std-trait filtering (`Write`, `Read`, `AsRef`, `IntoIterator`, `Fn*`, etc.).
  - Wired into `extract_where_bounds`, `emit_fn_decl` pre-body `fn_param_bounds`, and `emit_merged_generics` so `impl<Ty> S<Ty> { fn f<C>(&self, cx: C) where Ty: Tr<C> + Copy { Ty::m(self.inner, cx) } }` emits `<Ty: Tr<C>, C>` and rewrites `Ty::m(...)` → `Tr.m<Ty>(...)`.
- **Closure IIFEs, nested struct literals & std helpers (Wave 62):**
  - Immediately-invoked zero-arg closures `(|| body)()` emit `{ body }` directly in `emit_call`.
  - `emit_struct_lit` strips all leading local module segments (`a_mod::b_mod::Inner { ... }` → `Inner { ... }`).
  - `core::ptr::from_ref` / `from_mut` → `std.ffi.Ptr.null()` / `std.ffi.MutPtr.null()`, and `core::slice::from_raw_parts` / `from_raw_parts_mut` → `[]`.
- **Core & ecosystem macros (Wave 62):**
  - `env!("VAR")` → `""`, `core::mem::offset_of!(T, f)` → `0`, `itertools::izip!(a, b, ...)` → `(a).zip(b)...`, and RFC 3695 `cfg_select!` (`eval_cfg_select_body` reusing `eval_cfg_macro_pred`).
- **Verified 79-crate `rust-lang/rust/compiler/` benchmark (`2,285` `.rs` files, `~43 MB`, Linux `x86_64`, zero `rustc`-specific code in `src/`):**
  - **`--no-tests` (`rust2blood workspace compiler out --no-tests`, `1,651` files):** **`0.911 s` best / `0.974 s` median** (`-j 1`: `2.723 s`, `100%` bit-identical, **`24.6×` faster** than `22.4 s`), **`28,033 / 28,254` (`99.22%`)** translated, only **`221` blocked** (`−89.1%`), **`0` structural errors** (`syntax_error`, `duplicate_definition`, `unsupported_type`, `unsupported_pattern`, `region_escape_loop_control`, `priv`-qualified), **`7,201` `unbound_name` (`−71.15%` from `24,963`)**, `56` `type_argument`, `40` `not_built_yet`, **`6 / 79` zero-error crates** (`rustc_driver`, `rustc_error_codes`, `rustc_graphviz`, `rustc_llvm`, `rustc_main`, `rustc_ty_walk`).
  - **Full mode with all 82 test files (`rust2blood workspace compiler out`, `1,733` files):** **`0.923 s` best / `0.936 s` median** (`-j 1`: `2.734 s`, `100%` bit-identical), **`28,842 / 29,078` (`99.19%`)** translated, `236` blocked, **`0` structural errors**, `7,739` `unbound_name`, `56` `type_argument`, `40` `not_built_yet`, **`5 / 79` zero-error crates**.
  - **Test suite:** **`187 / 187`** passing (`blood check --all-errors`: `ok: check`).

## [v0.1.8] - 2026-12-28

### Added & Hardened
- **Sub-second real-disk parallel workspace transpile (`0.93 s` on 79 crates, Waves 58–59):**
  - Pass 1b macro expansion caching (`EmitCtx.pre_expanded_macros` via collision-free parallel `pre_macro_keys`/`pre_macro_vals`), parallel Pass 1b item-macro expansion across `std.sys.Threads` workers (O(N) deterministic reassembly indexed by `call_idx`), and parallel per-file `local_mods` extraction in Stage 1.
  - `100%` bit-identical output between `-j 1` and auto parallel `-j`.
- **Cargo workspace globs & `--vendor <dir>` (Wave 58):**
  - Full Cargo `[workspace] members = ["crates/*"]` glob expansion, `[package] name` resolution for nested member paths, and `--vendor <dir>` auto-discovery and transpilation of vendored dependencies (up to depth 2 transitive hops).
- **Macros & Rust 2024/2025 coverage (`99.18%` translated, Waves 55–60):**
  - RFC 3086 `${ignore($var)}` and `$$` literal escape, RFC 2298 nested `$(...)?` optional repetitions, two-token & single-token `$lt:lifetime`, Rust 2021 `$p:pat_param`, bumped macro fuel (`65,536`) / output budget (`512 KiB`).
  - Macro-defining macros (`macro_rules!` / `pub macro` emitted inside expanded item macros registered in Pass 1b and `emit_item`), same-crate cross-file non-exported macro resolution, `smallvec!`/`thin_vec!`, `std::thread_local! { ... }` (item-level including `const { ... }` initializers and function-local), and RFC 2532 defaulted trait associated types.
- **Full workspace test cleanliness (`0` structural errors even WITH all 82 test files, Waves 60–61b):**
  - Deterministic cross-file + top-level-item + same-file inline-mod `test "..."` deduplication (`colliding_tests` + `emitted_test_names`).
  - Turbofish `!` (never type) lowering (`Foo<!, !>` → `Foo<(), ()>`).
  - Exact `.Variant` `for`-binder desugaring in `emit_for` and exported-struct shadowing guard (`dep_export_lists`) in `emit_pat` `.Struct`.
- **Type, path & stdlib resolution (`−70.00%` `unbound_name`, Waves 56–61b):**
  - Leading `self::` / `super::` and same-crate private/pub `mod` prefix stripping, module-only `dep_imports` bare-ident guard (`dep_pub_mod_lists`, preventing local-var hijacking), parameterized-bound `Trait.method<T>(...)` rewriting, `impl` associated-type generic lifting (`impl_extra_generics`), 3-pass transitive `crate_globs`, `reexport_map` chaining.
  - UFCS `<Ty::Assoc as Trait>::output()` and `T::Assoc::output()` lowered cleanly in `emit_call` (zero `(assert(false))()`).
  - `std::ptr` (`null`, `null_mut`, `eq`, `addr_eq`, `drop_in_place`), `std::mem::drop`/`forget` and prelude `drop(x)`, `std::sync::atomic::Ordering`, `std::ffi::CStr`, `std::fs` (`remove_file`, `metadata`, `symlink_metadata`), `LazyLock::new(|| body)`, `CString::new` (`Result<str, str>.Ok`), `VarError`, and `-> impl PartialOrd`/`Ord` → `i64`.
- **Verified 79-crate `rust-lang/rust/compiler/` benchmark (`2,285` `.rs` files, `~43 MB`, Linux `x86_64`, zero `rustc`-specific code in `src/`):**
  - **`--no-tests` (`rust2blood workspace compiler out --no-tests`):** `1,651` `.blood` files, **`28,022 / 28,254` functions translated (`99.18%`)**, only `232` blocked (`−88.6%` vs `v0.1.6`); real-disk transpile **`0.936 s` best / `0.990 s` median** (vs `-j 1` `2.718 s`, `100%` bit-identical, **`23.9×` faster** than initial `22.4 s`); `blood check --all-errors`: **`0` `syntax_error`, `0` `duplicate_definition`, `0` `unsupported_type`, `0` `unsupported_pattern`, `0` `region_escape_loop_control`, `0` `priv`-qualified**; **`7,488` `unbound_name` (`−70.00%` from `24,963`)**, `60` `type_argument`, `42` `not_built_yet`; **`5/79` zero-error crates** (`rustc_driver`, `rustc_error_codes`, `rustc_graphviz`, `rustc_main`, `rustc_ty_walk`).
  - **Full mode with tests (`rust2blood workspace compiler out`):** `1,733` `.blood` files (including all 82 test files), **`28,831 / 29,078` functions translated (`99.15%`)**, `247` blocked; real-disk transpile **`0.927 s` best / `0.938 s` median** (vs `-j 1` `3.085 s`, **`3.3×` parallel speedup**, `100%` bit-identical); `blood check --all-errors`: **`0` `syntax_error`, `0` `duplicate_definition`, `0` `unsupported_type`, `0` `unsupported_pattern`, `0` `region_escape_loop_control`, `0` `priv`-qualified**; `8,027` `unbound_name`, `60` `type_argument`, `42` `not_built_yet`; `4/79` zero-error crates.
  - **Test suite:** **`184 / 184`** passing (`blood check --all-errors`: `ok: check`).

## [v0.1.7] - 2026-12-28

### Added & Hardened
- **Rust Declarative Macros 2.0 (`pub macro`, RFC 1584) & cross-crate macro expansion (Waves 51–52):**
  - Multi-arm `pub macro name { ... }` and single-arm shorthand `pub macro name(...) { ... }`, qualified cross-crate macro calls (`dep::mac!`), transitive `macro_defs` propagation, statement/block macro bodies, and function-local `macro_rules!` inside blocks.
- **Standard Rust `core`/`std` macros, expressions & wrapper constructors (Waves 51–54):**
  - `stringify!`, `concat!`, `format_args!`, compile-time `cfg!` evaluator (`not`/`all`/`any`), `assert_matches!` / `debug_assert_matches!`, `option_env!`, `u128`/`i128` `MAX`/`MIN`, `do yeet [expr]` (RFC 3058), `std::panic::Location::caller()`, and `tracing::*_span!`.
  - Expression-position std wrapper lowering (guarded against local shadows in `local_def_set`): `Arc`/`Rc`/`Box`/`Cell`/`RefCell`/`Mutex`/`RwLock`/`Pin`/`ManuallyDrop`/`MaybeUninit` (`::clone`, `::new`, `::new_unchecked`, `::from`, `::into_inner`, `::take`, `::unwrap_or_clone`, `::make_mut`, `::get_mut`, `::ptr_eq`, `::strong_count`, `::weak_count`), `NonNull` (`::new` → `Option.Some`, `::new_unchecked`/`::from`, `::dangling` → `0u64`), and `OnceLock`/`OnceCell` (`::new` → `.None`).
- **Item macros & workspace dependency discovery (Waves 52–53):**
  - `bitflags!` struct/method lowering, `newtype_index!` `const NAME = VALUE;` constants (indexed in workspace Pass 1, skipping string-literal format consts), `extern crate <dep> [as <alias>];` acyclic workspace dependency discovery, and aliased `pub use AliasEnum::*;` glob expansion through type-alias chains.
- **Hygiene & lowering fixes (Waves 52–53):**
  - Full `$` → `$$` escaping in all plain/raw string literals and `format!` segments, irrefutable `let ... else` guard, and `<_>::method` universal call lowering in direct calls and iterator chains (`_.to_string` → `std.text.show(...)`).
- **Verified 79-crate `rust-lang/rust/compiler/` benchmark (`2,285` `.rs` files, `43 MB`, 12-core Linux host, zero `rustc`-specific code):**
  - **Translated functions/items (`--no-tests`):** **`27,225` translated, only `495` blocked (`98.21%` of all `rustc` functions translated — `blocked` slashed `2,035 → 495`, `−75.7%`!)**.
  - **Real-disk transpile time (auto `-j 12`):** **`1.23 s`** across all 79 crates (`1,651` non-test `.blood` files, `43 MB` Rust).
  - **Unified `blood check --all-errors`:** **`7.8 s`** across all 79 crates.
  - **`79 / 79` crates (`100.0%`):** `0` `syntax_error`, `0` `duplicate_definition`, `0` `unsupported_type`, `0` `unsupported_pattern`, `0` `region_escape_loop_control`, and `0` `priv`-qualified cross-file errors.
  - **`unbound_name`:** `24,963` → **`7,990` (`−68.0%`)** even with **`+1,543` newly translated function bodies**; `not_built_yet`: `41`; `type_argument`: `78`; total diagnostics: **`8,109`**.
  - **Test suite:** **`171 / 171`** passing (`blood check --all-errors`: `ok: check`).

## [v0.1.6] - 2026-12-28

### Added & Hardened
- **Single-pass in-memory pipeline, reusable `EmitCtx`, native `std.sys.Threads` parallelism & zero-copy writes (Waves 48–50):**
  - **Single-pass parse & sema store (`ParsedFileData`):** reads, lexes, parses, and analyzes every workspace `.rs` file once in RAM instead of 4× across Passes 0.5, 1, 1b, and 2.
  - **Reusable per-crate `EmitCtx` (`transpile_parsed_with_ctx` + `EmitCtx.reset_for_file`):** builds crate lookup maps once per crate (or slice) with dirty-bit restoration of `base_dep_mod_aliases`, `base_generic_aliases`, `base_non_generic_aliases`, `base_macro_defs`, and `base_trait_assocs_map`, plus a reusable `64 KiB` `Bytes` buffer (zero per-file leakage).
  - **Native `std.sys.Threads` file-level LPT parallelism (`-j N` / `--jobs N`, auto up to `12` workers):** flattens Stage 1 parse+sema jobs by source byte length (`FlatParseJob`) and chunks large crates in Stage 3 into contiguous byte-balanced slices (`SliceEmitJob`), with zero-clone `Vec.drain_with` reassembly in deterministic `(member_idx, file_idx)` order, sequential per-crate `dedup_workspace_code` (`100%` bit-identical `-j 1 == -j 12`), and graceful inline fallback on `Threads.Denied`.
  - **Zero-copy direct file writes (`ws_write_text_fast`):** uses `std.text.into_bytes` + `Fs.open(.Truncate)` + `Fs.write_all` + `Fs.close_quiet`, eliminating per-file atomic temp+`fsync`+rename stalls on real disk.
  - **O(1) hot-loop improvements:** replaced O(N²) `ws_contains` on `pub_mod_list` with `pub_mod_seen: Set<str>` and pre-sized `dedup_workspace_code` to `code.len() + 64`.
- **Cross-crate type & pattern accuracy (Wave 49):**
  - Recursive `ctx.emit_type` on `TyKind.FnPtr` params and return type (preserving `fn(...)` vs `(...)` via `is_fn_ptr`).
  - Zero-arg all-default generic type alias expansion inside `expand_qualified_non_generic_aliases`.
  - Blood prelude builtin guard (`Result`/`Option`/`Vec`/`Map`/`Set` at prelude arity) preventing dep glob imports from hijacking builtins.
  - Cross-crate `pub use dep::Enum::*;` glob resolution and 2-segment `reexport_map` forwarding in `PatKind.Struct`.
- **Verified 79-crate `rust-lang/rust/compiler/` benchmark (`2,285` `.rs` files, `43 MB`, 12-core Linux host, zero `rustc`-specific code):**
  - **Real-disk transpile (`--no-tests`):** **`22.4 s` → `1.09 s` (`20.5×` speedup, `1.08 s` on tmpfs, `~40 MB/s`)**; single-threaded (`-j 1`): **`22.4 s` → `2.78 s` (`8.1×` speedup)**; **`-j 1` vs `-j 12` verified `100%` bit-identical (`diff -rq`)**.
  - **Unified `blood check --all-errors`:** **`6.9 s`** across all 79 crates (`1,651` non-test `.blood` files, `25,682` translated items).
  - **`79 / 79` crates (`100.0%`):** `0` `syntax_error`, `0` `duplicate_definition`, `0` `unsupported_type`, `0` `unsupported_pattern`, `0` `region_escape_loop_control`, and `0` `priv`-qualified cross-file errors.
  - **`unbound_name`:** `24,963` → **`7,962` (`−68.1%` total, first time under `8,000`)**; `not_built_yet`: `39`; `type_argument`: `73`; total diagnostics: **`8,074`**.
  - **Test suite:** **`164 / 164`** passing (`blood check --all-errors`: `ok: check`).

## [v0.1.5] - 2026-12-28

### Added & Hardened
- **Cross-crate type resolution, transitive deps & real AST `Iterator` lowering (Waves 44–47):**
  - Exact qualified `pkg.NonGenericAlias` expansion and 1-dot `ctx.reexport_map` forwarding inside emitted types (`expand_qualified_non_generic_aliases`), without falling back to bare names and guarded against self-recursion.
  - Cycle-safe transitive workspace dependency graph (BFS over `dep_graph` in `src/workspace.blood`) feeding transitive aliases, re-exports, mod re-exports, enum variants, and sibling `.Path` deps to each member crate.
  - Pass 0.5 `pub use dep::submod;` pre-scan in `src/workspace.blood` applied transitively (up to 3 hops) when building `file_sym_imports`, plus bare submodule `pub use Enum::*;` (`__ENUM_GLOB__`) and `pub use dep::...` propagation across all crate files, and preserving bare same-crate type alias names in `ws_alias_type_str` so chained aliases retain dep crate qualifiers.
  - Recursive 1-arg standard wrapper unwrapping (`Box`, `Arc`, `Rc`, `Pin`, `Cell`, `RefCell`, `UnsafeCell`, `Mutex`, `RwLock`, `ManuallyDrop`, `MaybeUninit`, `NonNull`, `NonZero`, `OnceLock`, `OnceCell`, `LazyLock`, `Weak`), recursive `ControlFlow<B>` / `ControlFlow<B, C>` → `Result<(), B>` / `Result<C, B>`, and user-defined generic type argument recursion (skipping const-generic literal args via `is_const_generic_ast_ty`).
  - Real AST parsing for `impl Iterator` / `IntoIterator<Item = ...>` (using `parse_rust` + `analyze_ast` + `ctx.emit_type` instead of ad-hoc string cleanup).
  - `impl` target (`Self`) and associated type RHS emitted via `ctx.emit_type` (`emit_impl_decl`, `struct_impl_assocs`), plus generic type parameter associated-type lifting (`T::Output`, `B::Error`) onto function generic lists (`fn_param_assoc_substs`).
  - Lexical pattern-local scoping (`collect_pat_bindings`, `clone_locals_map`, `insert_pat_locals`) across `match`, `if let`, `while let`, `for`, and closures so dep module aliases cannot shadow locals.
  - Multi-hop `resolve_alias_base` (up to 3 hops) and 2-segment `ImportedEnum::Variant` / 3-segment struct-variant resolution in `PatKind.Struct`, `ExprKind.StructLit`, and `emit_path` (`emit_collapsed_path_with_alias`).
  - `std::any::Any` / `core::any::Any` (`Box<dyn Any>` → `std.ffi.Ptr<u8>`), `std::hash::Hasher` → `std.hash.Hasher`, `std::str::from_utf8` → `std.text.from_utf8_slice`, and `dep::` qualifier preservation in `extract_fn_bound_sig`.
- **Unified 79-crate `rust-lang/rust/compiler/` benchmark (`2,285` `.rs` files, `43 MB`, zero `rustc`-specific code):**
  - Parse: `2,285 / 2,285` (`100.00%`, `0` parse errors, `0` crashes).
  - Transpile (`--no-tests`): `1,733` `.blood` files, **`25,682`** translated items in **`22.4s`**; unified `blood check --all-errors` in **`7.7s`**.
  - `79 / 79` crates (`100.0%`) with `0` `syntax_error`, `0` `duplicate_definition`, `0` `unsupported_type`, `0` `unsupported_pattern`, `0` `region_escape_loop_control`, and `0` `priv`-qualified cross-file errors.
  - **`unbound_name`:** `24,963` → **`8,018` (`−67.9%` total, `−1,736` since `v0.1.4`)**; `not_built_yet`: `39`; `type_argument`: `73`; multi-segment paths: `311`; total diagnostics: **`8,130`**.
  - Test suite: **`159 / 159`** passing (`blood check --all-errors`: `ok: check`).

## [v0.1.4] - 2026-12-28

### Added & Hardened
- **Pure-Blood `macro_rules!` expander (`src/macro_expand.blood`, Waves 32–33, 39):**
  - Fuel-bounded (`32,768` steps) and output-budgeted (`256 KiB`) declarative macro expander supporting 2-level nested repetitions `$( ... )*`, `///` / `//!` doc-comment desugaring for `$(#[$attr:meta])*`, expression-position macro expansion, cross-crate `#[macro_export]` indexing in workspace Pass 1b, and clean `<'a>` generic lifetime spacing.
- **Rust 2024 `[unsafe] extern "C" { ... }` FFI blocks & C FFI types (Wave 39 & 39b):**
  - Parses and emits `extern "C"` / `unsafe extern "C"` blocks (with `safe`/`unsafe`, `pub`/`pub(crate)`, C variadics `...`, opaque `type Opaque;`, and token-stream parameter paren lookup immune to attribute parens), indexes extern symbols in workspace Pass 1, and maps standard `std::ffi`/`core::ffi`/`libc` primitive types (`c_char`, `c_int`, `c_uint`, `c_long`, `size_t`, `c_void`, etc.).
- **Trait, `impl`, pattern & scoping upgrades (Waves 33–43):**
  - Transitive supertrait associated-type inheritance (`trait Sub: Super`), sibling-`impl` associated-type inheritance (`impl IndexMut` inheriting `Index::Output`), `where`-clause trait bounds (strictly validated), foreign-type `impl` lowering to package-scoped free functions, and empty uninhabited enum lowering (`Never`).
  - Flat-namespace multi-segment path flattening across types, bounds, struct literals, and struct patterns (stripping `<...>` from `PatKind.Struct`, resolving aliases in `emit_pat` / `emit_struct_lit` / `emit_path` / `emit_impl_decl` / `resolve_alias_base`, preventing self-recursive/cross-package alias collisions, and stripping `<current_crate>.` prefixes unconditionally in `EmitCtx.emit_type`).
  - Order-independent `pub use self::Enum::*;` & 3-segment re-exported enum variants, uppercase `use dep::Enum::{self, *};`, `pub use dep::submod;` module re-exports, braced/multi-line `use dep::{self as alias, ...};`, private root `use dep as alias;` propagation, submodule `mod.rs` glob propagation, and braced `use crate::sub::{Local, Dep};` local-def guards.
  - Desugared `for` variant/tuple-struct/`@`-subpattern binders (`else { continue }`), labeled blocks with direct `break` (`loop { ... break }`), indirect/chained calls (`(obj.field)(args)`, `f(a)(b)`), `let Cow::Borrowed(x) = e else { ... }`, string pattern `$` escaping, and `std` lowerings (`Cow`, `NonZero::new`/`new_unchecked`, `Prim::from`/`try_from`, `f16`/`f128`, `std::mem::{size_of, align_of}`, `std::error::Error`, `std::io`/`std::fmt`, `std::iter::zip`).
- **Unified 79-crate `rust-lang/rust/compiler/` benchmark (`2,285` `.rs` files, `43 MB`):**
  - Parse: `2,285 / 2,285` (`100.00%`, `0` parse errors, `0` crashes).
  - Transpile (`--no-tests`): `1,733` `.blood` files, **`25,682`** translated items in **`17.6s`**; unified `blood check --all-errors` in **`7.8s`**.
  - `79 / 79` crates (`100.0%`) with `0` `syntax_error`, `0` `duplicate_definition`, `0` `unsupported_type`, `0` `unsupported_pattern`, `0` `region_escape_loop_control`, and `0` `priv`-qualified cross-file errors.
  - Reduced workspace `unbound_name` by **`60.9%`** (`24,963` → **`9,754`**) and `not_built_yet` by **`68.3%`** (`120` → **`38`**); total diagnostics **`9,851`**.

## [v0.1.3] - 2026-12-28

### Added & Hardened
- **General Rust module, import, alias & scoping upgrades (Waves 24–31):**
  - Intra-crate `use crate::` / `super::` / `self::` re-export resolution, top-level crate `as` aliases (`use dep as alias;`), `use dep::submod::{self, A, B};` & `use crate::submod::{self, ...};` module-alias registration, parent/prelude module wildcard inheritance (`use super::*;`, `use super::prelude::*;`, `use crate::prelude::*;`), and `pub mod` propagation through `use dep::*;`.
  - Cross-file & cross-crate enum variant imports (`use Enum::*;`, `use Enum::{V1, V2};`, `use Enum::V1;` in both expressions and patterns), plus explicit enum variant inheritance in prelude/parent modules.
  - Truly recursive `EmitCtx.emit_type` preserving `alias::Type` / `dep::submod::Type` across `Ref`, `Slice`, `Array`, `Tuple`, `Path`, and turbofish arguments; strict cross-crate alias scoping (`<dep>.<Alias>` only, preventing short-name hijacking), orphaned `<pkg>.` stripping on alias expansion, file-local alias RHS resolution in workspace Pass 1, default type parameters on `type` aliases, and static alias path expansion (`Alias::new()`).
  - Hoisted local nested `fn` items inside function bodies, destructuring `fn` parameter preambles (`let (a, b) = _arg_0`), and method-call receiver isolation (preventing module aliases from shadowing local variables in `.method()` calls).
  - Standard Rust `std`/`core` lowerings: `std.ffi.Ptr<T>`/`std.ffi.MutPtr<T>`, `NonZero<T>` → `T`, `Hasher` → `std.hash.Hasher`, `std::io`/`std::fmt` `Error`/`Result`/`Write`, `std::env::var`/`var_os` → `std.sys.Env.var`, `std::fs` → `std.sys.Fs`, `std::path::PathBuf::from`/`Path::new`, `std::cmp::min`/`max` → `std.num.min`/`max`, `ControlFlow::Continue`/`Break` → `.Ok`/`.Err`, `Cow::Borrowed`/`Owned`, smart-pointer (`Arc`/`Rc`/`Box`/`Cell`/`RefCell`/`Mutex`/`RwLock`/`ManuallyDrop`/`MaybeUninit`/`Pin`) & collection constructors (`FxHashMap`/`FxIndexMap`/`IndexMap`/`HashMap`/`BTreeMap`/`*Set`/`ThinVec`/`SmallVec`), and stripping Rust-only stdlib trait bounds in generics.
- **Fixed Issues #28–#30:**
  - `#28`: Preserve `if` guards in `matches!(expr, pat if guard)` (fixing silent miscompilation, verified with live runtime `blood test`).
  - `#29`: Lower `impl Into<T>`, `impl AsRef<T>`, and `impl Borrow<T>` parameters to `T` and simplify `.into()` on lowered params.
  - `#30`: Mangle non-identifier and builtin-owner qualified call sites (`<[u8]>::method(...)`, `<str>::method(...)`, `<()>::method(...)`) identically to `#24`/`#26` definitions.
- **Unified 79-crate `rust-lang/rust/compiler/` benchmark (`2,285` `.rs` files, `43 MB`):**
  - `79 / 79` crates (`100.0%`) with `0` `syntax_error`, `0` `duplicate_definition`, `0` `reserved_copy`, `0` `unsupported_pattern`, and `0` `unclosed_delimiter`.
  - Reduced workspace `unbound_name` by `55.7%` (`24,963` → `11,051`, `−13,912` errors) with `16.11s` full transpile and `7.55s` unified `blood check`.

## [v0.1.2] - 2026-12-28

### Added & Hardened
- **Multi-crate Cargo workspace → unified Blood workspace (`workspace.blood`):** Automatic discovery of multi-crate workspaces, `Cargo.toml` `[dependencies]` parsing, `Dep { name, source: .Path }` manifest generation, cycle-safe transitive `pub use` & submodule/glob re-export forwarding, cross-crate wildcard `use dep::*;` uppercase symbol qualification, cross-crate generic `pub type` alias expansion, and cross-file symbol/type/const deduplication.
- **`100.0%` `blood check` syntax & structural validity across all `79` `rust-lang/rust/compiler/` crates (`2,285` `.rs` files, `43 MB`):**
  - `79 / 79` crates (`100.0%`) with `0` `syntax_error`, `0` `duplicate_definition`, `0` `reserved_copy`, `0` `unsupported_pattern`, and `0` `unclosed_delimiter` when checked as one unified Blood workspace (`14.24s` transpile + `9.69s` `blood check`).
  - Reduced workspace `unbound_name` by `38.6%` (`24,963` → `15,331`) and `unsupported_type` by `97.0%` (`230` → `7`), with `6 / 79` crates (`rustc`, `rustc_driver`, `rustc_error_codes`, `rustc_graphviz`, `rustc_ty_walk`, `rustc_unicode`) reporting `0` errors in the unified workspace.
- **Blood `v0.0.25` codegen & semantic lowering upgrades (Waves 8A–23):**
  - Merged enclosing `impl<T, ...>` generics with method generics, substituted `impl`-scoped associated `type` aliases (guarded before `<`), qualified imported traits in generic bounds, and replaced `Self` across patterns/slices/callables.
  - Expanded `newtype_index! { ... }` macro items to `@derive(Copy, Eq)` structs with `from_u32`/`from_usize`/`as_u32`/`as_usize`/`index`.
  - Lowered `matches!` (with parsed scrutinee + range/OR guards), slice-pattern `match` arms, tuple/tuple-struct `(..)` rest patterns, nested `@` & range patterns, uninitialized `let`, anonymous `const _:`, local `const` in blocks, non-ASCII byte strings `b"\xDE..."`, literal `${` / odd-backslash `\u{`, `for<'a> fn(...)`, `Fn*` & `Into<Cow<str>>`/`AsRef<str>` generic lifting, const-generic literals (`<T, 3>`, `<N, true>`), builtin-owner free-function scoping (`str_*`, `Vec_*`), non-Linux `#[cfg(...)]` filtering, and Blood-reserved method renaming (`copy`/`clone`/`to_owned`).
  - Mapped Rust `std`/ecosystem wrappers (`Range` → `std.Range`, `PhantomData` → `()`, `ControlFlow` → `Result`, `ThinVec`/`SmallVec` → `Vec`, `FxHashMap`/`FxIndexMap`/`IndexMap` → `Map`, `FxHashSet`/`FxIndexSet`/`IndexSet` → `Set`, `NonZero*` → ints, `CString`/`OsString`/`PathBuf` → `str`, `char::UNICODE_VERSION`).
- **Fixed Issues #26–#27:**
  - `#26`: Mangle non-identifier `impl` owner names on hoisted associated constants (e.g. `[u8]_ZERO_RESULT` → `slice_u8_ZERO_RESULT`).
  - `#27`: Map `core::ops::Range<usize>` / `std::ops::Range<T>` to Blood `v0.0.25`'s non-generic `std.Range`.

## [v0.1.1] - 2026-12-28

### Added & Hardened
- **Parser hardening (`100.00%` of `rust-lang/rust/compiler/`):** All `2,285 / 2,285` `.rs` files (`43 MB`) in `rust-lang/rust/compiler/` parse with `0` parse errors and `0` crashes in `0.68s` (`24,947` translated functions); `3,048 / 3,079` (`99.0%`) files in Rust `1.101.0` `library/` parse cleanly with `0` crashes. Covers Rust 2024 `gen`/`yield`, `try {}`, `&raw const`/`&raw mut`, base-less struct update `Foo { a, .. }`, default struct/enum fields, trait aliases, `for i in 0.. { ... }`, match guard struct literals, half-open range patterns, macro patterns, `final` method modifier, local `macro`, `for<'a>`, variadics `...`, `<<`/`>>` generic splitting, `x.0.0`, `&&` refs in types/patterns/exprs, and shebang lines.
- **Emitter & Blood `v0.0.25` codegen fixes (Issues #22–#25):**
  - `#22`: Lower `impl Iterator<Item = T>` (and `ExactSizeIterator`/`DoubleEndedIterator`/`IntoIterator`) to `Vec<T>`, plus `std::iter::once(x)` -> `[x]` and `empty()` -> `[]`.
  - `#23`: Fold Rust string literal line continuations (`\` + newline + horizontal whitespace) cleanly for Blood `v0.0.25`.
  - `#24`: Mangle non-identifier `impl` self types (`[u8]`, `()`, tuples) into valid free-function names (`slice_u8_*`, `unit_*`, `tuple_*`).
  - `#25`: Lower logging macros (`info!`, `debug!`, `trace!`, `warn!`, `error!`, bare or `log::`/`tracing::`-qualified) to `()` instead of collapsing enclosing function bodies.
  - Emit bare `None` patterns as `.None`, remove inline trailing `//` comments from `panic!`/`unreachable!`/`todo!`/`unimplemented!`, convert `::` -> `.` in generic bounds, sanitize non-ident parameter patterns to `_arg_N`, and keep `// TODO(rust2blood):` comments single-line.
- **Repository hygiene:** Added `.gitattributes` marking `benches/**` as `linguist-vendored` and `system.lock` as `linguist-generated=true`.

## [v0.1.0] - 2026-12-28

Initial release of **rust2blood** — a 100% Pure-Blood (`v0.0.25`) Rust 1.101.0 (Edition 2024) → Blood transpiler, multi-file workspace migrator, multi-host C-ABI bridge generator, and differential verifier (`14,533` LOC across `22` `.blood` files, `60/60` passing tests, `1.41 MiB` single native binary).

### Added
- **Zero-copy Rust 1.101.0 lexer & flat-arena AST** (`src/token.blood`, `src/lexer.blood`, `src/ast.blood`): nested `/* */` comments, raw strings, byte strings, raw C-strings (`c"..."`, `cr#"..."#`), weak `union` keyword, and contiguous `u32` `id_pool` arena.
- **Full Rust 2024 recursive-descent + Pratt parser** (`src/parser*.blood`): structs, enums with discriminants, traits + associated types, inherent & trait `impl`s, generics + const-generic turbofish (`f::<4>(x)`), Edition 2024 `if let ... && let ...` / `while let ... && let ...` let-chains, inline `const { ... }` blocks, qualified trait paths (`<T as Trait>::ASSOC`), `extern crate`, `fn(x: T) -> R`, `impl Fn(&T) -> R`, outer `#[cfg(...)]` attributes on statements/blocks/arms/fields, and error recovery.
- **Semantic analysis & type/effect propagation** (`src/sema*.blood`): symbol table, Rust→Blood type mapping, Blood keyword escaping (`r#...`), and transitive `mut` / `needs` / `fails` call-graph propagation.
- **Single-buffer Blood `v0.0.25` code emitter** (`src/emit*.blood`): companion methods, scoped associated constants (`Type_CONST`), `Default`/`Display`/`From` trait impls, zero-allocation iterator chain fusion (supporting both closures with early `return` via `loop { ... break }` and function-path combiners like `u32::saturating_add`), Rust macro lowering (`vec!`, `format!`, `println!`, `eprintln!`, `assert*!`, `debug_assert*!`, `matches!`, `dbg!`, `panic!`, `todo!`, `unreachable!`, `unimplemented!`, `write!`), Rust 1.85–1.101 stdlib methods (`is_some_and`, `is_none_or`, `div_ceil`, `midpoint`, `cast_signed`/`cast_unsigned`), lossless 128-bit `(lo, hi)` const splitting, inline `mod` emission, hex/null byte escapes (`b'\0'`, `b'\xNN'`), and graceful `// TODO(rust2blood)` stubs.
- **Multi-host C-ABI bridge, differential verifier & workspace CLI** (`src/bridge.blood`, `src/verify.blood`, `src/workspace.blood`, `src/cli.blood`): Rust/Python/Go/C/Node-API bindings, `--verify` against `rustc 1.101.0` or `--compiler quarz` covering numeric, `bool`, and `&[u8]` signatures with boundary probes, `workspace` crate migrator, and internal `std.perf.now_ns()` `bench` command.
- **Release infrastructure**: MIT `LICENSE`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `SECURITY.md`, `docs/assets/rust2blood-header.svg`, zero-Nix `vsection` `system.conf` + `system.lock` (Blood `v0.0.25` + Rust `1.101.0`), and GitHub Actions CI & release workflows.

### Fixed (Issues #1–#21)
- `#1`: Parse `extern crate <name> [as <alias>];` cleanly with 0 parse errors.
- `#2`, `#5`: Resolve `Self` across `impl` methods, associated `const`s, struct literals, enum variants (`Self::String`), and tuple struct constructors (`Self(2)` → `A { f0: 2 }`).
- `#3`: Support function-path combiners in iterator `.fold` / adapters (`u32::saturating_add`) and unwrap `|&x|` ref patterns.
- `#4`: Lower `impl Fn(&T) -> R` / `FnMut` / `FnOnce` to Blood callable types `(T) -> R`.
- `#6`: Fix struct destructuring pattern `FieldInit` arena lookup (eliminating wrong bindings and recursive `SIGSEGV`).
- `#7`: Treat `union` as a weak/contextual keyword so `fn union` and `.union()` parse cleanly.
- `#8`: Scope associated `const` declarations to `Type_CONST` and resolve `Type::CONST` / `Self::CONST` references.
- `#9`: Emit `val: Self` for trait receivers and lift associated types to trait type parameters.
- `#10`: Normalize `0.` → `0.0`, `2_f64` → `2.0`, and strip trailing `_` from integer literals (`31_` → `31`).
- `#11`: Lower `debug_assert!`, `debug_assert_eq!`, `debug_assert_ne!`, and `unimplemented!` without dropping the enclosing function body.
- `#12`: Parse and lower qualified trait paths `<Type as Trait>::ASSOC` in expression and type positions.
- `#13`: Split >64-bit `u128`/`i128` constants losslessly into `(u64, u64)` `(lo, hi)` pairs and guard >64-bit literals in function bodies.
- `#14`: Strip generic args `<T>` from hoisted const prefixes and companion method receiver names (`Boxed_MIN`, `Boxed.get<T>`).
- `#15`: End block statements before leading `*` derefs and isolate closure `return` inside inlined iterator loops via `loop { ... break }`.
- `#16`: Support named parameters in `fn(x: i32) -> i32` and emit `fn(...) -> R` for stored function pointers.
- `#17`: Parse Rust 1.79+ inline `const { ... }` block expressions.
- `#18`: Parse outer attributes (`#[cfg(...)]`) on statements, block expressions, match arms, and struct literal fields inside bodies.
- `#19`: Parse and lower const-generic integer turbofish arguments (`f::<4>(x)`) and `<const N: usize>` parameters.
- `#20`: Parse and lower Rust 2024 `if let ... && let ...` and `while let ... && let ...` let-chains.
- `#21`: Omit `let` type annotations containing `_` placeholders (`Vec<_>`) so Blood type inference resolves them cleanly.

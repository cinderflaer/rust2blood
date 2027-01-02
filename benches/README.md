# Benchmarks

Head-to-head benchmark suite comparing `rust2blood` (Pure Blood `v0.0.30` release binary) against the Python `ba.py` Rust translator (`translate` and `translate --ast`), plus in-process throughput measurements via `rust2blood bench`.

## Fixtures

| Fixture | Description |
|---|---|
| [`small_numeric.rs`](small_numeric.rs) | 51-LOC standalone numeric functions (eligible for `ba.py translate` baseline and `--verify` differential verification) |
| [`medium_module.rs`](medium_module.rs) | 139-LOC structured Rust module with structs, enums with discriminants, `impl` blocks, generics, `match` byte ranges, closures, iterator chains, and macros |
| Generated `large_numeric_2201loc` | 2,201-LOC stress fixture (200 numeric functions) generated on the fly by [`run_bench.py`](run_bench.py) |

## Running Benchmarks

### In-Process Transpiler Throughput (Zero Process-Spawn Overhead)

```sh
rust2blood bench benches/medium_module.rs --iters 200
```

Times the full parse + semantic analysis + Blood code-generation pipeline internally using `std.perf.now_ns()` and prints `elapsed_ms`, `loc_per_s`, and `mb_per_s`.

### End-to-End CLI Head-to-Head (`rust2blood` vs `ba.py`)

```sh
python3 benches/run_bench.py --r2b ./rust2blood --runs 7
```

Pass `--ba /path/to/ba.py` to compare against a specific `ba.py` installation and `--large-fns N` to scale the large synthetic fixture.

### Native Rust vs Blood Execution (`--verify --bench`)

```sh
rust2blood translate benches/small_numeric.rs /tmp/out-bench --verify --bench --count 32 --seed 42
```

Compiles both the original Rust crate (`rustc -O -C overflow-checks=yes`) and the transpiled Blood static library (`blood build --release --emit staticlib`), verifies output equality across all samples, and compares native per-call execution latency.

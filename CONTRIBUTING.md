# Contributing a Verified Circuit Block to VeriBoard

VeriBoard's open-source ecosystem is built around **Verified Circuit Blocks** (`blocks/*.vb`) — reusable, machine-checked hardware modules that any human or AI agent can import, compose, verify, and manufacture.

## Requirements for Every Contributed Block

1. **Typed Port Interface**: Declare every external connection with explicit `port` types (`power(V, max_current=mA)`, `gnd`, `diff_pair(ohm)`, `gpio`, `i2c`) and coordinates.
2. **Zero Violations**: `./dist/veriboard validate blocks/<your_block>.vb` must return `PROVED` with `0 DRC / 0 ERC / 0 LVS / 0 DFM` violations.
3. **Reference Board Composition**: Add or update an example board demonstrating composition of your block with external connectors or another block.
4. **Zero Compiler Warnings**: Any core engine changes must be made in `src/*.rt` (never directly in `build/rs/`) and compile cleanly with `rustc -D warnings`.
5. **100% Green Regression Suite**: Run `python3 tests/integration/run_suite.py` and verify all checks pass with byte-for-byte determinism.

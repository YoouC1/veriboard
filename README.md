# VeriBoard — Formally Verified AI-Native PCB & Hardware Micro-Engine

> **Zero-dependency, ~1.5 MB single-binary, formally verified PCB engine built for AI agents and engineers — centered on reusable Verified Circuit Blocks.**
>
> **零依赖、约 1.5 MB 单二进制、面向 AI Agent 与硬件工程师的形式化验证 PCB 微内核——以可复用、经机器证明的 Verified Circuit Blocks 为核心生态单元。**

## Why VeriBoard? / 核心特点

- **Dual-Track Rattle / Rust Architecture**: Written in a clean Rattle Rust-dialect core (`src/*.rt`) transpiled via `compat.py` into pure standard-library Rust (Track A: zero external crates, static `rustc` release binary ~1.5 MB) while preserving 127 formal contracts and 17 `*_proved` verification targets for Rattle/AnTT (Track B).
- **Exact Integer Nanometer Grid (IMG)**: All geometry, clearances, pads, traces, drills, and pours are computed in exact `i64` nanometers (`1 nm` resolution) with `i128` squared-distance predicates — eliminating floating-point drift.
- **Four Machine-Checked Theorems (`PROVED` / `FAILED`)**:
  1. **T1 — Electrical Zero-Short & Clearance (DRC)**: Sweep-line spatial index over clearance-inflated AABBs + exact `i128` capsule/rect/circle/polygon distance checks.
  2. **T2 — Physical-to-Logical Equivalence (LVS / ERC)**: Cross-layer geometric Disjoint-Set Union (DSU) verifying net bijection (zero open nets, zero cross-net shorts, zero floating pins, zero unconnected ports).
  3. **T3 — Power Domain Isolation & IPC-2221 Ampacity**: Distinct voltage rail DSU isolation, pin voltage ratings, and fixed-point IPC-2221 trace/pour current-carrying width lower bounds.
  4. **T4 — Manufacturing Envelope Compliance (DFM)**: Edge clearances, annular rings, minimum drills, hole-to-hole spacing, minimum trace widths, silkscreen-over-pad checks, and same-side courtyard collision detection.
- **100% Byte-for-Byte Deterministic Outputs**: Every build produces identical SHA-256 hashes across Gerber RS-274X, Excellon 2 drill files, `BOM.csv`, `CPL.csv`, KiCad `.kicad_pcb`, vector SVG, 2x-supersampled software-rasterized PNG, and deterministic `*.cert.json` proof certificates.
- **AI-Native Self-Healing & MCP Server**: Structured `--json` diagnostics with exact geometric counterexamples and deterministic `fix_suggestion` vectors, plus a built-in JSON-RPC 2.0 MCP server (`veriboard mcp`) and Pareto-frontier variant exploration (`veriboard variants`).

## Quick Start / 快速开始

```bash
# Build static release binary (requires only python3 + rustc)
./tools/build.sh release

# Run the kernel formal self-check (43,775 checks)
./dist/veriboard prove

# Validate and build a reference board (Gerber, Excellon, BOM, CPL, KiCad, SVG, PNG, cert.json)
./dist/veriboard build examples/01_usbc_pd_trigger.vb --out out/usbc_pd_trigger

# Explore Pareto-optimal layout/routing variants
./dist/veriboard variants examples/01_usbc_pd_trigger.vb --count 12 --json

# Start the native MCP server over stdio
./dist/veriboard mcp

# Run the full regression suite (kernel, 5 blocks, 5 boards, determinism, 12 adversarial cases, MCP)
python3 tests/integration/run_suite.py
```

## Verified Circuit Blocks (`blocks/`) & Reference Boards (`examples/`)

| Verified Circuit Block | Size | Ports | Reference Board |
| --- | --- | --- | --- |
| `@blocks/usb_c_pd_sink` | 22 × 16 mm | `VBUS (20V/3A)`, `GND`, `PG` | `examples/01_usbc_pd_trigger.vb` |
| `@blocks/esp32_s3_core` | 40 × 30 mm | `VIN (5V)`, `V3V3`, `GND`, `TX/RX`, `IO4..7` | `examples/02_esp32_s3_mini.vb` |
| `@blocks/dual_h_bridge` | 30 × 22 mm | `VM (12V/1.2A)`, `VCC`, `GND`, `IN1..4`, `EN1..2`, `OUT1..4` | `examples/03_dual_motor_driver.vb` |
| `@blocks/i2c_sensor_hub` | 36 × 24 mm | `VCC (3.3V)`, `GND`, `SDA`, `SCL` | `examples/04_i2c_sensor_hub.vb` |
| `@blocks/ldo_3v3_low_noise` | 20 × 14 mm | `VIN (5V)`, `VOUT (3.3V/0.5A)`, `GND`, `EN` | `examples/05_low_noise_ldo.vb` |

## Fab Profiles

Built-in rulesets: `jlcpcb_2l`, `jlcpcb_4l`, `pcbway_2l`, `oshpark_2l`.

## Contributing / 参与贡献

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to author, verify, and submit a new **Verified Circuit Block** to the Commons.

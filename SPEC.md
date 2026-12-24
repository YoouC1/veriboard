# VeriBoard — Formally Verified AI-Native PCB & Hardware Micro-Engine

> **Mission**: Build a zero-dependency, ~1 MB single-binary, formally verified PCB & circuit design engine built specifically for AI Agents — designed to become an enduring open-source **"Commons / 场"** centered on **Verified Circuit Blocks** (reusable, machine-checked hardware modules that anyone or any agent can import, compose, verify, and manufacture).

## 1. Architectural Paradigm & Dual-Track Rattle/Rust Build
- **Language & Build**: Single Rattle Rust-dialect core source (`.rt` / Rattle-compatible Rust subset) paired with a minimal `compat.py` translation layer (inspired by `bndrwe/bob`):
  - **Track A (Immediate Local & Cross-Platform)**: Compiles cleanly with `rustc` (`--edition 2021`, `opt-level=z`/`3`, `lto=fat`, `codegen-units=1`, `strip=symbols`) into a zero-dependency static binary targeting `<= 1.5 MB` (no external crates required for core engine).
  - **Track B (Formal Verification Kernel)**: `kernel/` isolates pure, deterministic, panic-free mathematical invariants with explicit Rattle/AnTT proof contracts (`requires` / `ensures` / `invariant` annotations + `*_proved` verification targets) ready for Linux Rattle (`anthropics/rattle`) formal verification in CI/VPS.
- **Zero Heavy Dependencies**: Pure deterministic computation, zero runtime FFI, zero Python/Node/KiCad runtime dependencies, zero network calls in the core binary. Cold start `< 5 ms`, full board compile + DRC/ERC + Gerber + SVG/PNG render `< 20 ms`.

## 2. Declarative Ultra-Low-Token Circuit DSL (`veriboard` / `.vb`)
- **Lexer & Parser**: Deterministic LL(1) recursive-descent parser with zero-copy slicing, precise byte/line/column `Span` diagnostics, and immutable AST lowering into a **Semantic Netlist Graph (SNG)**.
- **Token Economy**: Express a complete 2-layer or 4-layer manufacturable board (e.g., USB-C PD sink, ESP32-S3 minimal system, dual H-bridge motor driver) in `< 1,000 tokens`.
- **Composable Module System (The Open-Source "场" Atom)**:
  - First-class `block` / `import` syntax for **Verified Circuit Blocks** (e.g., `@blocks/usb_c_pd_sink`, `@blocks/esp32_s3_core`, `@blocks/ldo_3v3_low_noise`, `@blocks/tmc2209_driver`, `@blocks/i2c_sensor_hub`).
  - Explicit typed port interfaces (`power(5V, max_current=3000mA)`, `gnd`, `diff_pair(90ohm)`, `gpio`, `i2c`) with parametric footprint bindings and fab house design rule profiles (`jlcpcb_2l`, `jlcpcb_4l`, `pcbway_2l`, `oshpark_2l`).
  - Deterministic **Proof Certificate** JSON manifest (`veriboard.cert.json`) hashing the normalized SNG, geometry, fab profile, and satisfied theorems.

## 3. Formal Geometry & Verification Kernel (`kernel/`)
- **Exact Integer Micrometer Grid (IMG)**: All physical coordinates, pad dimensions, trace widths, drill diameters, and clearances are represented in exact `i64` nanometers (`1 nm` resolution) to eliminate IEEE-754 floating-point rounding drift and topological degeneracy.
- **Four Machine-Checked Core Theorems**:
  1. **Theorem 1 — Electrical Zero-Short & Clearance (DRC)**: Using a deterministic **Sweep-Line Planar Spatial Index** (`O(N log N)`) over exact capsule/segment-to-segment and polygon-to-polygon squared-distance predicates, prove that for every pair of copper primitives `(a, b)` on the same layer with `net(a) != net(b)`, `dist_sq(a, b) >= d_min_sq(fab_profile)`.
  2. **Theorem 2 — Physical-to-Logical Equivalence (LVS / ERC)**: Model copper pads, traces, pours, and plated through-hole vias as a multi-layer connectivity graph; prove via Disjoint-Set Union (Union-Find) / BFS that every logical net in the SNG maps bijectively to a single connected physical copper component, with zero floating pins, zero unrouted airwires, and zero unintended net merges.
  3. **Theorem 3 — Power Domain Isolation & IPC-2221 Ampacity**: Prove that distinct voltage rails (e.g., `VBUS_20V`, `5V`, `3V3`, `GND`) never short across net boundaries, and that every power trace segment satisfies the **IPC-2221** external/internal layer current-carrying width lower bound for the declared `max_current_ma` and `delta_t_c`.
  4. **Theorem 4 — Manufacturing Envelope Compliance (DFM)**: Prove that all Gerber apertures, trace segments, silkscreen, and Excellon drill hits lie strictly within the board outline (`Edge.Cuts`) minus edge clearance, with valid annular rings (`pad_dia - drill_dia >= 2 * min_annular_ring`), minimum drill diameter, and zero degenerate/zero-width flashes.

## 4. Machine-Readable Self-Healing Loop, Native MCP & Batch Variants
- **Self-Healing Diagnostic Schema (`--json`)**: Every parse, ERC, DRC, LVS, or DFM failure emits strict structured JSON containing:
  - `code` (e.g., `DRC_CLEARANCE`, `ERC_FLOATING_PIN`, `LVS_OPEN_NET`, `DFM_ANNULAR_RING`, `IPC2221_AMPACITY`)
  - Exact geometric counterexample (`layer`, `net_a`, `net_b`, `at_um`, `actual_um`, `required_um`, `span`)
  - Deterministic, actionable `fix_suggestion` (e.g., exact trace shift vector, width increase, or via relocation) so an LLM agent can iterate autonomously until `PROVED: 0 violations`.
- **Native MCP Server (`veriboard mcp`)**: Zero-dependency JSON-RPC 2.0 over `stdio` exposing tools: `validate_board`, `compile_board`, `render_preview`, `explore_variants`, `inspect_block`, `list_fab_profiles`.
- **Batch Variant Exploration (`veriboard variants`)**: Given a parameterized `.vb` board, generate and evaluate `N` (e.g., 10–20) placement/routing variants in parallel/batch, ranking them on a **Pareto Frontier** of board area (`mm²`), total trace length, via count, thermal/ampacity margin, and DRC clearance margin.
- **Built-in Agent Skill (`veriboard spec` & `SKILL.md`)**: Emit the complete DSL grammar, built-in footprint catalog, and verified block index in `< 1,200 tokens`.

## 5. Standard Industry Bridge Outputs & High-Impact Built-in Renderer
- **Manufacturing & CAD Bridge (Bridge, Not Replacement)**:
  - **Gerber RS-274X** (Ucamco compliant): `F.Cu`, `B.Cu`, `F.Mask`, `B.Mask`, `F.SilkS`, `B.SilkS`, `Edge.Cuts`.
  - **Excellon 2 Drill** (`.drl`): Plated (PTH) and non-plated (NPTH) tool tables and hits.
  - **Assembly Outputs**: `BOM.csv` (LCSC/JLCPCB-friendly) and `CPL.csv` (pick-and-place centroid + rotation).
  - **KiCad Bridge**: Valid **KiCad S-Expression** (`.kicad_pcb`) so engineers can open, inspect, or hand-tune any VeriBoard design directly in KiCad.
- **Built-in Zero-Dependency Photorealistic Renderer**:
  - **Vector SVG** + **Deterministic Software-Rasterized PNG** (pure built-in encoder, zero external image libs) rendering top and bottom board views with realistic soldermask themes (JLCPCB Green, Matte Black, White, Royal Blue), ENIG gold pads, copper pour sheen, drill holes, silkscreen typography, and component courtyard outlines.

## 6. Reference Benchmark Suite & Acceptance Criteria (Milestone 1 — v0.1)
Build and verify **5 real, manufacturable reference boards** under `examples/` + **5 reusable Verified Circuit Blocks** under `blocks/`:
1. `examples/01_usbc_pd_trigger.vb` — USB-C PD 20V trigger board (CC1/CC2 5.1k/PD controller, VBUS high-current trace verified by IPC-2221).
2. `examples/02_esp32_s3_mini.vb` — ESP32-S3 minimal dev board (USB-C + 3.3V LDO + reset/boot buttons + decouplers + pin headers).
3. `examples/03_dual_motor_driver.vb` — Dual H-bridge stepper/DC motor driver with isolated power/logic domains and thermal vias.
4. `examples/04_i2c_sensor_hub.vb` — 4-port Qwiic/STEMMA QT I2C sensor hub with pull-ups and ESD protection.
5. `examples/05_low_noise_ldo.vb` — 5V-to-3.3V ultra-low-noise LDO regulator breakout with star-ground copper pour.

**Hard Engineering Acceptance Gates**:
- All 5 reference boards compile, pass all 4 formal verification theorems (`0 DRC / 0 ERC / 0 LVS / 0 DFM violations`), and export valid Gerber RS-274X, Excellon, BOM, CPL, `.kicad_pcb`, SVG, and PNG.
- Adversarial negative test suite (`tests/adversarial/`): intentionally inject short circuits, 0.05 mm clearance violations, floating pins, open nets, insufficient power trace width, and out-of-bounds drills — verify 100% detection with exact geometric counterexamples and structured self-healing JSON.
- Release binary size `<= 1.5 MB`, end-to-end compile+verify+render time `< 20 ms` per board, `100%` passing unit + integration tests, and clean `README.md` (bilingual EN/ZH) + `CONTRIBUTING.md` explaining how anyone can contribute a new Verified Circuit Block to the Commons.

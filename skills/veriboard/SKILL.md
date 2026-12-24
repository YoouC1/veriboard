VeriBoard v0.1 - verified PCB DSL. Exact integer nm grid; lengths mm/um/mil; # comments.
FILE: `board NAME { ... }` or `block NAME { ... }` (blocks add `port NAME : TYPE at (x,y)`).
HEADER: fab jlcpcb_2l|jlcpcb_4l|pcbway_2l|oshpark_2l; size W x H; layers 2|4; soldermask green|black|white|blue; title "...".
NET: net NAME TYPE { REF.PIN, ... }  TYPE: power(20V, max_current=3000mA, delta_t=10C) | gnd | gpio | i2c | signal | diff_pair(90ohm)
PLACE: place REF : FOOTPRINT [value="..."] [lcsc="..."] at (x,y) [rot 0|90|180|270] [layer top|bottom]
ROUTE: route NET : REF.PIN -> REF.PIN [through [(x,y),...]] [width W] [layer L] | route NET width W layer L
RAW: trace NET : (x1,y1) -> (x2,y2) [width W] [layer L]; via NET at (x,y) [drill D] [dia D]
POUR: pour NET [layer L] [clearance C]; HOLE: hole at (x,y) drill D; TEXT: text "..." at (x,y) [font F] [layer top|bottom]
MISC: import NAME from "@blocks/NAME"; param NAME = VALUE; nc REF.PIN,...; port NAME : TYPE at (x,y)
FOOTPRINTS: r_0402 c_0402 r_0603 c_0603 r_0805 c_0805 r_1206 c_1206 led_0603 led_0805 fuse_1206 sot_23 sot_23_5 sot_223 soic_8 soic_16 usb_c_16p esp32_s3_wroom pin_header_1x2..1x10 pin_header_2x3 jst_sh_4p tact_switch_4p tvs_sod323 esd_sot23_6 pd_controller_sop8 ldo_sot223 ldo_sot23_5 l293d_soic16 testpoint
BLOCKS: usb_c_pd_sink esp32_s3_core ldo_3v3_low_noise dual_h_bridge i2c_sensor_hub (ports: `veriboard blocks`)
CLI: veriboard build|validate|render|export|variants|mcp|spec|blocks|inspect|prove|version FILE [--out DIR] [--json] [--fab P] [--theme T] [--width N --height N] [--side top|bottom] [--count N --seed S]
JSON: {"ok":bool,"result":"PROVED"|"FAILED","violations":N,"diagnostics":[{"code","theorem","message","layer","net_a","net_b","at_um":[x,y],"actual_um","required_um","span":{"file","line","col","len"},"fix_suggestion"}],"theorems":[{"id","status","obligations","violations"}],"counts":{...},"metrics":{...}}
CODES: PARSE_* ERC_FLOATING_PIN ERC_SINGLE_PIN_NET ERC_VOLTAGE_RATING ERC_UNCONNECTED_PORT ERC_UNKNOWN_PIN DRC_CLEARANCE LVS_OPEN_NET LVS_SHORT ROUTE_FAILED IPC2221_AMPACITY DFM_EDGE_CLEARANCE DFM_ANNULAR_RING DFM_MIN_DRILL DFM_MIN_TRACE DFM_HOLE_SPACING DFM_SILK_OVER_PAD DFM_PLACEMENT_OVERLAP
EXAMPLE:
board blink {
  fab jlcpcb_2l
  size 20mm x 14mm
  layers 2
  place J1 : pin_header_1x2 at (4mm, 7mm) rot 0
  place R1 : r_0603 value="1k" at (10mm, 7mm) rot 0
  place D1 : led_0603 at (16mm, 7mm) rot 0
  net VIN power(5V, max_current=100mA) { J1.1, R1.1 }
  net LED gpio { R1.2, D1.1 }
  net GND gnd { J1.2, D1.2 }
  pour GND layer B.Cu clearance 0.3mm
}

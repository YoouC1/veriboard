# Adversarial 05: High-current power net with trace too narrow for IPC-2221
board adv_ampacity_thin {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place J1 : pin_header_1x2 value="PWR" at (5mm, 9mm) rot 0
  place R1 : r_0603 value="1k" at (16mm, 8mm) rot 0

  net VBUS power(20V, max_current=3000mA) { J1.1, R1.1 }
  net GND gnd { J1.2, R1.2 }

  # 3000mA @ 10C rise on 1oz external layer requires > 1.3mm, 0.20mm violates IPC-2221!
  trace VBUS : (10mm, 13mm) -> (18mm, 13mm) width 0.20mm layer F.Cu
}

# Adversarial 01: Direct short circuit between 5V power rail and GND
board adv_short_circuit {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place J1 : pin_header_1x2 value="PWR" at (5mm, 9mm) rot 0
  place R1 : r_0603 value="1k" at (14mm, 8mm) rot 0

  net V5V power(5V, max_current=500mA) { J1.1, R1.1 }
  net GND gnd { J1.2, R1.2 }

  # Deliberately cross and touch V5V and GND on F.Cu at (18mm, 12mm)
  trace V5V : (16mm, 12mm) -> (20mm, 12mm) width 0.5mm layer F.Cu
  trace GND : (18mm, 10mm) -> (18mm, 14mm) width 0.5mm layer F.Cu
}

# VeriBoard Example 05: 5V-to-3.3V ultra-low-noise LDO regulator breakout
# Composes the verified ldo_3v3_low_noise block with 5V input and 3.3V output
# headers, extra bulk capacitors, a power LED and a star-ground copper pour.
board low_noise_ldo {
  fab jlcpcb_2l
  size 40mm x 24mm
  layers 2
  title "Ultra-low-noise 3.3V LDO breakout"

  import ldo_3v3_low_noise from "@blocks/ldo_3v3_low_noise"

  port VIN : power(5V, max_current=500mA) at (2mm, 22mm)
  port VOUT : power(3.3V, max_current=500mA) at (38mm, 22mm)

  place U1 : ldo_3v3_low_noise at (4mm, 4mm) rot 0
  place J1 : pin_header_1x2 value="5V IN" at (2mm, 8mm) rot 0
  place J2 : pin_header_1x2 value="3V3 OUT" at (38mm, 11mm) rot 0
  place C1 : c_0805 value="10uF" at (2mm, 14mm) rot 0
  place C2 : c_0805 value="10uF" at (30mm, 11mm) rot 0
  place R3 : r_0603 value="1k" at (30mm, 4mm) rot 0
  place D2 : led_0603 value="3V3" at (34mm, 4mm) rot 0

  net VIN power(5V, max_current=500mA) { J1.1, U1.VIN, U1.EN, C1.1 }
  net VOUT power(3.3V, max_current=500mA) { U1.VOUT, J2.1, C2.1, R3.1 }
  net GND gnd { J1.2, J2.2, U1.GND, C1.2, C2.2, D2.2 }
  net LED_A gpio { R3.2, D2.1 }
}

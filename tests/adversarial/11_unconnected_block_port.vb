# Adversarial 11: Invalid Verified Circuit Block contract (declared port never wired)
block adv_broken_block {
  fab jlcpcb_2l
  size 20mm x 14mm
  layers 2

  port VIN : power(5V, max_current=500mA) at (2mm, 7mm)
  port GND : gnd at (2mm, 10mm)
  port VOUT : power(3.3V, max_current=500mA) at (18mm, 7mm)

  place R1 : r_0603 value="1k" at (10mm, 7mm) rot 0

  net VIN power(5V, max_current=500mA) { VIN, R1.1 }
  net GND gnd { GND, R1.2 }
  # VOUT port is declared in the block contract but never wired!
}

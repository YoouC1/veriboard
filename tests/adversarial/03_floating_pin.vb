# Adversarial 03: Floating unconnected pin (not marked nc)
board adv_floating_pin {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place R1 : r_0603 value="1k" at (8mm, 8mm) rot 0
  place R2 : r_0603 value="1k" at (16mm, 8mm) rot 0

  net SIG_A gpio { R1.1, R2.1 }
  # R1.2 and R2.2 are left floating!
}

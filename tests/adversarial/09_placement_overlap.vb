# Adversarial 09: Component courtyard collision
board adv_placement_overlap {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place R1 : r_0603 value="1k" at (12mm, 8mm) rot 0
  place R2 : r_0603 value="1k" at (12.5mm, 8mm) rot 0

  net SIG_A gpio { R1.1, R2.1 }
  net SIG_B gpio { R1.2, R2.2 }
}

# Adversarial 07: Via violating both min_drill (0.30mm) and min_annular_ring (0.13mm)
board adv_annular_min_drill {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place R1 : r_0603 value="1k" at (8mm, 8mm) rot 0
  place R2 : r_0603 value="1k" at (16mm, 8mm) rot 0

  net SIG_A gpio { R1.1, R2.1 }
  net SIG_B gpio { R1.2, R2.2 }

  via SIG_A at (12mm, 13mm) drill 0.15mm dia 0.25mm
}

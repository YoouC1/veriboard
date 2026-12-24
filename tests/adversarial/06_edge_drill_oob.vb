# Adversarial 06: Mounting hole violating board edge clearance (0.30 mm min)
board adv_edge_drill_oob {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place R1 : r_0603 value="1k" at (8mm, 8mm) rot 0
  place R2 : r_0603 value="1k" at (16mm, 8mm) rot 0

  net SIG_A gpio { R1.1, R2.1 }
  net SIG_B gpio { R1.2, R2.2 }

  # Drill radius 1.0mm at x=0.5mm extends outside the board edge!
  hole at (0.5mm, 8mm) drill 2.0mm
}

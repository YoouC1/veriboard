# Adversarial 08: Non-overlapping drills violating min_hole_to_hole (0.50mm)
board adv_hole_spacing {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place R1 : r_0603 value="1k" at (8mm, 6mm) rot 0
  place R2 : r_0603 value="1k" at (16mm, 6mm) rot 0

  net SIG_A gpio { R1.1, R2.1 }
  net SIG_B gpio { R1.2, R2.2 }

  # Two 1.0mm drills at x=10.0mm and x=11.1mm -> edge-to-edge gap = 0.10mm (< 0.50mm)
  hole at (10.0mm, 13mm) drill 1.0mm
  hole at (11.1mm, 13mm) drill 1.0mm
}

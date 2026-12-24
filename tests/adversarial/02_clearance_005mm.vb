# Adversarial 02: Non-overlapping 0.05 mm clearance violation (jlcpcb_2l min = 0.127 mm)
board adv_clearance_005mm {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place R1 : r_0603 value="1k" at (6mm, 6mm) rot 0
  place R2 : r_0603 value="1k" at (6mm, 11mm) rot 0

  net SIG_A gpio { R1.1, R2.1 }
  net SIG_B gpio { R1.2, R2.2 }

  # Two parallel horizontal traces of width 0.20mm (radius 0.10mm) at y=13.00mm and y=13.25mm:
  # center distance = 0.25mm, edge-to-edge clearance = 0.05mm (< 0.127mm), AABBs do NOT overlap!
  trace SIG_A : (14mm, 13.00mm) -> (20mm, 13.00mm) width 0.20mm layer F.Cu
  trace SIG_B : (14mm, 13.25mm) -> (20mm, 13.25mm) width 0.20mm layer F.Cu
}

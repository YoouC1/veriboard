# Adversarial 12: Physically unroutable / open net (trapped pad surrounded by another net)
board adv_open_net {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place R1 : r_0603 value="1k" at (5mm, 8mm) rot 0
  place R2 : r_0603 value="1k" at (19mm, 8mm) rot 0

  net SIG_A gpio { R1.1, R2.1 }
  net SIG_B gpio { R1.2, R2.2 }

  # Complete wall of SIG_B across both F.Cu and B.Cu blocking SIG_A from reaching R2.1
  trace SIG_B : (12mm, 0.5mm) -> (12mm, 15.5mm) width 1.0mm layer F.Cu
  trace SIG_B : (12mm, 0.5mm) -> (12mm, 15.5mm) width 1.0mm layer B.Cu
}

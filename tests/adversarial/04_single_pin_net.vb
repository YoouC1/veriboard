# Adversarial 04: Single-pin net
board adv_single_pin_net {
  fab jlcpcb_2l
  size 24mm x 16mm
  layers 2

  place R1 : r_0603 value="1k" at (12mm, 8mm) rot 0

  net LONELY gpio { R1.1 }
  nc R1.2
}

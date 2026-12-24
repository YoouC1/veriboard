# VeriBoard Example 01: USB-C PD 20V trigger board
# Composes the verified usb_c_pd_sink block with an output header, a VBUS
# power LED and a Power-Good test point.
board usbc_pd_trigger {
  fab jlcpcb_2l
  size 36mm x 24mm
  layers 2
  title "USB-C PD 20V trigger board"

  import usb_c_pd_sink from "@blocks/usb_c_pd_sink"

  port VOUT : power(20V, max_current=3000mA) at (34mm, 14mm)
  port GND : gnd at (34mm, 11mm)

  place U1 : usb_c_pd_sink at (2mm, 4mm) rot 0
  place J2 : pin_header_1x2 value="VBUS/GND" at (30mm, 14mm) rot 0
  place R3 : r_0603 value="4.7k" at (27mm, 5mm) rot 0
  place D2 : led_0603 value="PWR" at (27mm, 8.2mm) rot 0
  place TP1 : testpoint value="PG" at (27mm, 20mm) rot 0

  net VBUS power(20V, max_current=3000mA) { U1.VBUS, J2.1, R3.1 }
  net GND gnd { U1.GND, J2.2, D2.2 }
  net LED_A gpio { R3.2, D2.1 }
  net PG gpio { U1.PG, TP1.1 }
}

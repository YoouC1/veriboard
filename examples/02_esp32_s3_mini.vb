# VeriBoard Example 02: ESP32-S3 minimal development board
# Composes the verified esp32_s3_core block with a USB-C power input, a
# resettable fuse, a 6-pin GPIO header and a 3V3 power LED.
board esp32_s3_mini {
  fab jlcpcb_2l
  size 56mm x 36mm
  layers 2
  title "ESP32-S3 minimal dev board"

  import esp32_s3_core from "@blocks/esp32_s3_core"

  port USB_5V : power(5V, max_current=500mA) at (54mm, 4mm)
  port GND : gnd at (54mm, 6mm)

  place U1 : esp32_s3_core at (2mm, 2mm) rot 0
  place J1 : usb_c_16p value="USB-C" at (47mm, 9mm) rot 0
  place F1 : fuse_1206 value="500mA" at (44.5mm, 2.5mm) rot 0
  place J2 : pin_header_1x6 value="GPIO" at (53.5mm, 22mm) rot 0
  place R1 : r_0603 value="5.1k" at (44.5mm, 14.5mm) rot 0
  place R2 : r_0603 value="5.1k" at (44.5mm, 17.5mm) rot 0
  place R3 : r_0603 value="1k" at (45mm, 27mm) rot 0
  place D2 : led_0603 value="3V3" at (48.5mm, 27mm) rot 0

  net VBUS power(5V, max_current=500mA) { J1.VBUS, F1.1 }
  net VIN_5V power(5V, max_current=500mA) { F1.2, U1.VIN }
  net GND gnd { J1.GND, J1.SHIELD, U1.GND, D2.2, R1.2, R2.2 }
  net CC1 gpio { J1.CC1, R1.1 }
  net CC2 gpio { J1.CC2, R2.1 }
  net V3V3 power(3.3V, max_current=300mA) { U1.V3V3, R3.1 }
  net LED_A gpio { R3.2, D2.1 }
  net TX gpio { U1.TX, J2.1 }
  net RX gpio { U1.RX, J2.2 }
  net IO4 gpio { U1.IO4, J2.3 }
  net IO5 gpio { U1.IO5, J2.4 }
  net IO6 gpio { U1.IO6, J2.5 }
  net IO7 gpio { U1.IO7, J2.6 }

  route VBUS width 0.3mm
}

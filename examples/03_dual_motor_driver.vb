# VeriBoard Example 03: Dual H-bridge motor driver board
# Composes the verified esp32_s3_core and dual_h_bridge blocks with a 12V
# motor supply input, bulk capacitor and two 2-pin motor output headers.
board dual_motor_driver {
  fab jlcpcb_2l
  size 86mm x 44mm
  layers 2
  title "Dual H-bridge motor driver"

  import esp32_s3_core from "@blocks/esp32_s3_core"
  import dual_h_bridge from "@blocks/dual_h_bridge"

  port VM_IN : power(12V, max_current=1200mA) at (2mm, 42mm)
  port GND : gnd at (4mm, 42mm)

  place U1 : esp32_s3_core at (84mm, 32mm) rot 180
  place U2 : dual_h_bridge at (2mm, 10mm) rot 0
  place J1 : pin_header_1x2 value="12V IN" at (6mm, 38mm) rot 0
  place C1 : c_1206 value="100uF/25V" at (12mm, 38mm) rot 0
  place J3 : pin_header_1x2 value="OUT1/2" at (17mm, 5.5mm) rot 0
  place J4 : pin_header_1x2 value="OUT3/4" at (17mm, 38mm) rot 0

  net VM power(12V, max_current=1200mA) { J1.1, C1.1, U2.VM }
  net VCC_5V power(5V, max_current=500mA) { U1.VIN, U2.VCC }
  net GND gnd { J1.2, C1.2, U1.GND, U2.GND }
  net EN gpio { U2.EN1, U2.EN2 }
  net IN1 gpio { U1.IO4, U2.IN1 }
  net IN2 gpio { U1.IO5, U2.IN2 }
  net IN3 gpio { U1.IO6, U2.IN3 }
  net IN4 gpio { U1.IO7, U2.IN4 }
  net OUT1 power(12V, max_current=600mA) { U2.OUT1, J3.1 }
  net OUT2 power(12V, max_current=600mA) { U2.OUT2, J3.2 }
  net OUT3 power(12V, max_current=600mA) { U2.OUT3, J4.1 }
  net OUT4 power(12V, max_current=600mA) { U2.OUT4, J4.2 }

  # approach IN2/IN3/IN4 from above so the VM pour corridor at the block edge stays open
  route IN2 : U1.IO5 -> U2.IN2 through [(30mm, 18mm)]
  route IN3 : U1.IO6 -> U2.IN3 through [(36mm, 21mm), (32mm, 21mm)]
  route IN4 : U1.IO7 -> U2.IN4 through [(36mm, 24mm), (32mm, 24mm)]
}

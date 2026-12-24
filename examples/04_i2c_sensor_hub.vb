# VeriBoard Example 04: 4-port Qwiic/STEMMA QT I2C sensor hub
# Composes the verified i2c_sensor_hub block with an esp32_s3_core host,
# an external 4-pin I2C header and a 3V3 power LED.
board i2c_sensor_hub_board {
  fab jlcpcb_2l
  size 84mm x 36mm
  layers 2
  title "4-port I2C sensor hub"

  import i2c_sensor_hub from "@blocks/i2c_sensor_hub"
  import esp32_s3_core from "@blocks/esp32_s3_core"

  port VCC : power(3.3V, max_current=300mA) at (2mm, 34mm)
  port GND : gnd at (4mm, 34mm)

  place U1 : i2c_sensor_hub at (2mm, 2mm) rot 0
  place U2 : esp32_s3_core at (42mm, 2mm) rot 0
  place J1 : pin_header_1x4 value="I2C" at (6mm, 32mm) rot 0
  place R3 : r_0603 value="1k" at (14mm, 32mm) rot 0
  place D2 : led_0603 value="3V3" at (18mm, 32mm) rot 0

  net V3V3 power(3.3V, max_current=300mA) { U1.VCC, U2.V3V3, J1.1, R3.1 }
  net GND gnd { U1.GND, U2.GND, J1.2, D2.2 }
  net SDA gpio { U1.SDA, U2.IO4, J1.3 }
  net SCL gpio { U1.SCL, U2.IO5, J1.4 }
  net LED_A gpio { R3.2, D2.1 }
}

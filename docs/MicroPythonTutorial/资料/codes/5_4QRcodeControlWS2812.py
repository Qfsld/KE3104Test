from machine import I2C, Pin
from Sengo1 import *
import time
from neopixel import NeoPixel

 # 等待 Sengo1 初始化 (重要!)
time.sleep(3)

port = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)

sengo1 = Sengo1(0x60)
err = sengo1.begin(port)
print("sengo1.begin: 0x%x" % err)

err = sengo1.VisionBegin(sengo1_vision_e.kVisionQrCode)
print("sengo1.VisionBegin(sengo1_vision_e.kVisionQrCode):0x%x" % err)

NUM_LEDS = 4
NEOPIXEL_PIN = 14

class myNeopixel(NeoPixel):
    def __init__(self, num_leds, pin, brightness=255):
        super().__init__(Pin(pin), num_leds)
        self._brightness = brightness

    def brightness(self, val):
        self._brightness = val

    def fill(self, r, g, b):
        r = int(r * self._brightness / 255)
        g = int(g * self._brightness / 255)
        b = int(b * self._brightness / 255)
        super().fill((r, g, b))

    def show(self):
        self.write()

np = myNeopixel(NUM_LEDS, NEOPIXEL_PIN)
np.brightness(150)

lastDetectionTime = 0

while True:
    obj_num = sengo1.GetValue(sengo1_vision_e.kVisionQrCode, sentry_obj_info_e.kStatus)
    currentMillis = time.ticks_ms()

    if obj_num:
        lastDetectionTime = currentMillis
        QRcodeStr = sengo1.GetQrCodeString()
        if QRcodeStr == "Red":
            np.fill(255, 0, 0)
            np.show()
        elif QRcodeStr == "Green":
            np.fill(0, 255, 0)
            np.show()
        elif QRcodeStr == "Blue":
            np.fill(0, 0, 255)
            np.show()
        elif QRcodeStr == "Black":
            np.fill(0, 0, 0)
            np.show()
        elif QRcodeStr == "White":
            np.fill(255, 255, 255)
            np.show()

    # turn off LEDs if no QR code detected for 5 seconds
    if time.ticks_diff(currentMillis, lastDetectionTime) >= 5000:
        lastDetectionTime = currentMillis
        np.fill(0, 0, 0)
        np.show()

    time.sleep(0.1)  # small delay to avoid busy loop

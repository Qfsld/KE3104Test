from machine import I2C, Pin, PWM
from Sengo1 import *
import time

# 等待 Sengo1 初始化（不可省略）
time.sleep(3)

# 通讯接口：I2C（可根据需要换为 UART，相关引脚请自行修改）
port = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)

sengo1 = Sengo1(0x60)
err = sengo1.begin(port)
print("sengo1.begin: 0x%x" % err)

# 开启卡片识别算法
err = sengo1.VisionBegin(sengo1_vision_e.kVisionCard)
print("sengo1.VisionBegin(sengo1_vision_e.kVisionCard):0x%x" % err)

# 电机驱动引脚定义（ESP32 任意输出引脚均可）
pin1 = Pin(32, Pin.OUT)     # 右轮方向
pin2 = PWM(Pin(25), freq=50)  # 右轮速度
pin3 = Pin(33, Pin.OUT)     # 左轮方向
pin4 = PWM(Pin(26), freq=50)  # 左轮速度

# 速度基准（占空比 0~65535）
right_speed = 30000
left_speed = 30000

def car_forward():
    pin1.value(0)
    pin2.duty_u16(right_speed)
    pin3.value(0)
    pin4.duty_u16(left_speed)

def car_back():
    pin1.value(1)
    pin2.duty_u16(50000 - right_speed)
    pin3.value(1)
    pin4.duty_u16(50000 - left_speed)

def car_left():
    pin1.value(0)
    pin2.duty_u16(25000)
    pin3.value(1)
    pin4.duty_u16(25000)

def car_right():
    pin1.value(1)
    pin2.duty_u16(25000)
    pin3.value(0)
    pin4.duty_u16(25000)

def car_stop():
    pin1.value(0)
    pin2.duty_u16(0)
    pin3.value(0)
    pin4.duty_u16(0)

while True:
    obj_num = sengo1.GetValue(sengo1_vision_e.kVisionCard, sentry_obj_info_e.kStatus)
    if obj_num == 1:
        for i in range(1, obj_num + 1):
            Tags = sengo1.GetValue(sengo1_vision_e.kVisionCard, sentry_obj_info_e.kLabel, i)
            if Tags == 1:
                car_forward()
            elif Tags == 2:
                car_left()
            elif Tags == 3:
                car_right()
            elif Tags == 4:
                car_back()
            elif Tags == 5:
                car_stop()
    else:
        car_stop()
    time.sleep(0.2)

from machine import I2C, Pin, PWM
from Sengo1 import *               # 请确保 Sengo1.py 已保存在 ESP32 中
import time

# ---------- 硬件引脚定义（ESP32 可自由映射） ----------
# 注意：GPIO3 在 ESP32 上是 UART0 的 RX，烧录/调试时可能受影响，
#       实际接线时可改为其他可用引脚（如 GPIO4）。
servo = PWM(Pin(23), freq=50)       # 舵机，50Hz
servo.duty_u16(0)                 # 也建议关闭以避免舵机上电抖动
# GPIO12 在 ESP32 启动时是 MTDI 引脚，最好外接下拉保证启动，或改为其他引脚
buzzer = PWM(Pin(2), freq=800)   # 可先给定一个默认频率
buzzer.duty_u16(0)                # 立即关闭

# ---------- 等待 Sengo1 初始化 ----------
time.sleep(3)                      # 不可省略

# ---------- I2C 通信（Sengo1 默认 I2C 模式） ----------
# ESP32 硬件 I2C0，可任意指定 SCL/SDA
port = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)

sengo1 = Sengo1(0x60)
err = sengo1.begin(port)
print("sengo1.begin: 0x%x" % err)

# 开启人体检测算法
err = sengo1.VisionBegin(sengo1_vision_e.kVisionBody)
print("sengo1.VisionBegin(sengo1_vision_e.kVisionBody):0x%x" % err)


# ---------- 蜂鸣器发声函数 ----------
def tone(pwm_pin, frequency, duration):
    """发出指定频率的声音，持续 duration 毫秒"""
    if frequency > 0:
        pwm_pin.freq(frequency)
        pwm_pin.duty_u16(32768)      # 50% 占空比
    time.sleep_ms(duration)
    pwm_pin.duty_u16(0)             # 停止发声

def no_tone(pwm_pin):
    pwm_pin.duty_u16(0)


# ---------- 倒计时提示音 ----------
def countdown(seconds):
    for i in range(seconds, 0, -1):
        tone(buzzer, 800, 100)      # 滴声
        time.sleep_ms(200)
        no_tone(buzzer)
        time.sleep_ms(500)          # 间隔


# ---------- 舵机角度控制（0 ~ 270 度） ----------
def set_servo_angle(angle):
    if angle < 0:
        angle = 0
    elif angle > 270:
        angle = 270

    # 270 度舵机：0.5ms ~ 2.5ms 对应 0 ~ 270 度
    min_duty = 1638                  # (0.5 / 20) * 65535
    max_duty = 8192                  # (2.5 / 20) * 65535
    duty = int(min_duty + (max_duty - min_duty) * angle / 270)
    servo.duty_u16(duty)


# ---------- 主循环：人体检测 → 倒计时 → 投放 ----------
while True:
    # 获取检测到的人体数量
    obj_num = sengo1.GetValue(sengo1_vision_e.kVisionBody, sentry_obj_info_e.kStatus)

    if obj_num:
        # 倒计时三声
        countdown(3)

        # 投放动作：舵机转到 90 度
        set_servo_angle(90)
        time.sleep(1)

        # 缓慢回落至 0 度
        for angle in range(90, 0, -1):
            set_servo_angle(angle)
            time.sleep(0.01)

    time.sleep(0.1)                 # 循环间隔，降低 CPU 占用

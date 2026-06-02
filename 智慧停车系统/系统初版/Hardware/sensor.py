# sensor.py - 安全版 HC-SR04 驱动
from machine import Pin, time_pulse_us
import time

class HCSR04:
    def __init__(self, trig_pin, echo_pin):
        self.trig = Pin(trig_pin, Pin.OUT)
        self.echo = Pin(echo_pin, Pin.IN)
        self.trig.off()

    def measure(self, timeout_us=30000):
        # 发送 10 us 触发信号
        self.trig.on()
        time.sleep_us(10)
        self.trig.off()
        # 读取回响高电平时长，超时返回 -1
        duration = time_pulse_us(self.echo, 1, timeout_us)
        if duration < 0:
            return -1
        return duration * 0.0343 / 2

    def median_filter(self, samples=5):
        values = []
        for _ in range(samples):
            d = self.measure()
            if d >= 0:
                values.append(d)
            time.sleep_ms(10)  # 避免触发太频繁
        if not values:
            return -1
        values.sort()
        return values[len(values)//2]

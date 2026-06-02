# wifi_helper.py - WiFi management for ESP32 MicroPython
import network
import time


class WiFiManager:
    def __init__(self, ssid, password):
        self.ssid = ssid
        self.password = password
        self.sta = network.WLAN(network.STA_IF)
        self.sta.active(True)

    def connect(self):
        if self.sta.isconnected():
            return True
        print(f"[WiFi] Connecting to {self.ssid}...")
        self.sta.connect(self.ssid, self.password)
        timeout = 15
        while not self.sta.isconnected() and timeout > 0:
            time.sleep(1)
            timeout -= 1
        if self.sta.isconnected():
            print(f"[WiFi] Connected. IP: {self.sta.ifconfig()[0]}")
            return True
        print("[WiFi] Connection timeout")
        return False

    def auto_reconnect(self):
        if not self.sta.isconnected():
            print("[WiFi] Disconnected, reconnecting...")
            self.connect()

    def get_rssi(self):
        try:
            if self.sta.isconnected():
                return self.sta.status("rssi")
        except Exception:
            pass
        return None

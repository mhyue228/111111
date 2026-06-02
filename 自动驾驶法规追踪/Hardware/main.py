# main.py - Smart Parking Monitor (ESP32 + ThingsBoard)
# Built-in pure-socket MQTT client, no external .py files required

from machine import WDT, deepsleep, reset_cause, DEEPSLEEP_RESET
from sensor import HCSR04
from wifi_helper import WiFiManager
import config
import socket, ssl, json, time

MAX_CONSECUTIVE_FAILURES = 10
COOLDOWN_SECONDS = 30

# ============ Built-in MQTTManager (pure socket implementation) ============
class MQTTManager:
    def __init__(self, token, broker="thingsboard.cloud", port=8883, keepalive=60):
        self.token = token
        self.broker = broker
        self.port = port
        self.sock = None
        self.connected = False
        self._keepalive = keepalive
        self._last_activity = 0

    @staticmethod
    def _encode_str(s):
        b = s.encode()
        return len(b).to_bytes(2, "big") + b

    @staticmethod
    def _encode_remaining_length(length):
        enc = bytearray()
        while True:
            digit = length % 128
            length //= 128
            if length > 0:
                digit |= 0x80
            enc.append(digit)
            if length == 0:
                break
        return bytes(enc)

    def _connect(self):
        try:
            addr = socket.getaddrinfo(self.broker, self.port)[0][-1]
            raw = socket.socket()
            raw.settimeout(10)
            raw.connect(addr)
            if self.port == 8883:
                self.sock = ssl.wrap_socket(raw)
            else:
                self.sock = raw

            connect_flags = 0x82
            protocol_name = b"\x00\x04MQTT"
            protocol_level = b"\x04"
            client_id = "esp32_parking"
            payload = self._encode_str(client_id) + self._encode_str(self.token)
            remaining = 10 + len(payload)
            packet = b"\x10" + self._encode_remaining_length(remaining)
            packet += protocol_name + protocol_level + bytes([connect_flags]) + self._keepalive.to_bytes(2, "big")
            packet += payload

            self.sock.write(packet)
            resp = self.sock.read(4)
            if len(resp) == 4 and resp[0] == 0x20 and resp[3] == 0x00:
                self.connected = True
                self._last_activity = time.time()
                print("[MQTT] Connected to ThingsBoard")
                return True
            else:
                print("[MQTT] Connection refused")
                self.sock.close()
                self.connected = False
                return False
        except Exception as e:
            print("[MQTT] Connection failed:", e)
            self.connected = False
            return False

    def _ping(self):
        if not self.connected:
            return
        try:
            self.sock.write(b"\xc0\x00")
            self._last_activity = time.time()
        except Exception as e:
            print("[MQTT] Ping error:", e)
            self.connected = False
            try:
                self.sock.close()
            except Exception:
                pass

    def _check_keepalive(self):
        if self.connected and time.time() - self._last_activity > self._keepalive * 0.75:
            self._ping()

    def publish_telemetry(self, distance, occupied, rssi):
        self._check_keepalive()
        if not self.connected:
            if not self._connect():
                return False

        topic = "v1/devices/me/telemetry"
        payload = json.dumps({"distance_cm": distance, "spot1_occupied": occupied, "rssi": rssi or 0})
        packet = b"\x30"
        remaining = 2 + len(topic) + len(payload)
        packet += self._encode_remaining_length(remaining)
        packet += self._encode_str(topic)
        packet += payload.encode()

        try:
            self.sock.write(packet)
            self._last_activity = time.time()
            print("[MQTT] Published:", payload)
            return True
        except Exception as e:
            print("[MQTT] Publish error:", e)
            self.connected = False
            try:
                self.sock.close()
            except Exception:
                pass
            return False
# =====================================================================


def http_post(data):
    try:
        addr = socket.getaddrinfo(config.PROXY_IP, config.PROXY_PORT)[0][-1]
        s = socket.socket()
        s.settimeout(3)
        s.connect(addr)
        body = json.dumps(data)
        req = "POST /api/update HTTP/1.0\r\nHost: " + config.PROXY_IP + "\r\nContent-Type: application/json\r\nContent-Length: " + str(len(body)) + "\r\n\r\n" + body
        s.write(req.encode())
        s.close()
        print("[HTTP] Sent to proxy")
    except Exception as e:
        print("[HTTP] Send error:", e)


wifi = WiFiManager(config.WIFI_SSID, config.WIFI_PASSWORD)
mqtt = MQTTManager(config.THINGSBOARD_TOKEN)
sensor = HCSR04(config.TRIG_PIN, config.ECHO_PIN)
wdt = WDT(timeout=config.WATCHDOG_TIMEOUT_MS)


def setup():
    print("=" * 40)
    print("  Smart Parking Monitor - ESP32 (built-in MQTT)")
    print(f"  Threshold: {config.DISTANCE_THRESHOLD_CM} cm")
    print("=" * 40)
    if reset_cause() == DEEPSLEEP_RESET:
        print("[Boot] Woke from deep sleep")
    if not wifi.connect():
        print("[FATAL] WiFi connection failed. Will retry in loop.")


def loop():
    last_publish = 0
    consecutive_failures = 0
    cooldown_until = 0

    while True:
        try:
            wdt.feed()
            wifi.auto_reconnect()
            mqtt._check_keepalive()

            now = time.time()
            if now < cooldown_until:
                time.sleep(1)
                continue

            distance = sensor.median_filter(samples=5)
            if distance < 0:
                consecutive_failures += 1
                print(f"[Sensor] Read failure ({consecutive_failures}/{MAX_CONSECUTIVE_FAILURES})")
                if consecutive_failures >= MAX_CONSECUTIVE_FAILURES:
                    print(f"[Sensor] Too many failures, entering cooldown for {COOLDOWN_SECONDS}s")
                    cooldown_until = now + COOLDOWN_SECONDS
                    consecutive_failures = 0
                occupied = None
            else:
                consecutive_failures = 0
                occupied = distance < config.DISTANCE_THRESHOLD_CM
                status_str = "OCCUPIED" if occupied else "FREE"
                print(f"[Sensor] Distance: {distance:.1f} cm | Status: {status_str}")

            rssi = wifi.get_rssi()
            if rssi is not None:
                print(f"[WiFi] RSSI: {rssi} dBm")

            if distance >= 0 and time.time() - last_publish >= config.PUBLISH_INTERVAL_SEC:
                ok = mqtt.publish_telemetry(distance, occupied, rssi)
                if ok:
                    print(f"[MQTT] Published -> dist={distance:.1f}, occ={occupied}, rssi={rssi}")
                http_post({"distance_cm": distance, "spot1_occupied": occupied, "rssi": rssi or 0})
                last_publish = time.time()

            if config.ENABLE_DEEP_SLEEP:
                print(f"[Sleep] Deep sleep for {config.SLEEP_DURATION_MS}ms...")
                time.sleep(1)
                deepsleep(config.SLEEP_DURATION_MS)

            time.sleep(1)

        except Exception as e:
            print(f"[ERROR] {e}")
            time.sleep(5)


if __name__ == "__main__":
    setup()
    loop()

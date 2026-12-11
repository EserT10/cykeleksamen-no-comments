import network
import urequests
import ujson
from time import sleep
import time
from machine import Pin
import dht

# WiFi
SSID = "EK-PUBLIC"
PASSWORD = "-"

# ThingsBoard
THINGSBOARD_HOST = "eu.thingsboard.cloud"  # eller din egen server
ACCESS_TOKEN = "tlPPEMKZTOmvkKAtk5KA"

# DHT11 pÃ¥ GPIO4
dht_sensor = dht.DHT11(Pin(19))

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    if not wlan.isconnected():
        print("Forbinder til WiFi...")
        wlan.connect(SSID, PASSWORD)

        while not wlan.isconnected():
            time.sleep(1)

    print("Forbundet!")
    print(wlan.ifconfig())

connect_wifi()

event_delay = 10000

next_time = 0

while True:
    try:
        if 	time.ticks_diff(time.ticks_ms(), next_time) >= 0:
            next_time = time.ticks_ms() + event_delay
            dht_sensor.measure()

            temperature = dht_sensor.temperature()
            humidity = dht_sensor.humidity()

            print("Temperatur:", temperature)
            print("Fugtighed:", humidity)

            payload = {
                "temperature": temperature,
                "humidity": humidity
            }

            url = f"http://{THINGSBOARD_HOST}/api/v1/{ACCESS_TOKEN}/telemetry"

            response = urequests.post(
                url,
                headers={"Content-Type": "application/json"},
                data=ujson.dumps(payload)
            )

            print("Data sendt:", response.status_code)
            response.close()

    except Exception as e:
            print("Fejl:", e)
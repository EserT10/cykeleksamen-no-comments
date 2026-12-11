import network
import time
from machine import Pin
import dht
from umqtt.simple import MQTTClient

# WIFI
SSID = "Gruppe5A"
PASSWORD = "DivineOrb"

# MQTT 
MQTT_BROKER = "192.168.3.10"
MQTT_USER = "gruppe5a"
MQTT_PASSWORD = "DivineOrb"


client = MQTTClient(
    "gruppe5a",
    MQTT_BROKER,
    user=MQTT_USER,
    password=MQTT_PASSWORD
)

sensor = dht.DHT11(Pin(19))

# WiFi
wlan = network.WLAN(network.STA_IF)
wlan.active(True)

if not wlan.isconnected():
    print("Forbinder WiFi...")
    wlan.connect(SSID, PASSWORD)

    while not wlan.isconnected():
        time.sleep(1)

print("WiFi OK")
print(wlan.ifconfig())

# MQTT
print("Forbinder til MQTT...")
client.connect()
print("MQTT OK")

while True:
    try:
        sensor.measure()

        temp = sensor.temperature()
        hum = sensor.humidity()
        
        print(temp, hum)
        print("Sender temperatur")
        client.publish(
            b"esp32/temperature",
            str(temp).encode()
            #print("temperatur er indkodet")
        )
        
        print("Sender fugtighed")
        client.publish(
            b"esp32/humidity",
            str(hum).encode()
            #print("fugtighed er indkodet")
        )

    except Exception as e:
        print(e)

    time.sleep(30)
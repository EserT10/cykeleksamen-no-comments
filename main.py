# -*- coding: utf-8 -*-
#
# Copyright 2024 Kevin Lindemark
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, see <http://www.gnu.org/licenses/>.

from uthingsboard.client import TBDeviceMqttClient
import time
from machine import reset, UART, Pin, PWM
import dht
import gc
import secrets
from gps_simple import GPS_SIMPLE

gps_port = 2                               # ESP32 UART port, Educaboard ESP32 default UART port
gps_speed = 9600                           # UART speed, defauls u-blox speed
uart = UART(gps_port, gps_speed)           # UART object creation
gps = GPS_SIMPLE(uart)                     # GPS object creation

# DHT11
dht11_pin = 19
event_delay = 1000
next_time = time.ticks_ms()
dht11 = dht.DHT11(Pin(dht11_pin))

telemetry_interval = 1000
next_telemetry_time = time.ticks_ms()

# LED lys
RED_PIN = 26
YELLOW_PIN = 12
GREEN_PIN = 13

led1 = Pin(RED_PIN, Pin.OUT)
led1.value(0)

led2 = Pin(YELLOW_PIN, Pin.OUT)
led2.value(1)

led3 = Pin(GREEN_PIN, Pin.OUT)
led3.value(0)

# Buzzer
BUZZER_PIN = 14
buzzer_pin = Pin(BUZZER_PIN, Pin.OUT)
buzzer_pwm = PWM(buzzer_pin, duty=0)

# PB1 - manuel test
BUTTON_PIN = 4
button = Pin(BUTTON_PIN, Pin.IN)

# Buzzerens non-blocking timer
current_frequency = 440
frequency_interval = 500
last_switch = time.ticks_ms()

def get_lat_lon():
    lat = lon = None                       # create lat and lon variable with None as default value
    if gps.receive_nmea_data():            # check if data is recieved
                                           # check if the data is valid
        if gps.get_latitude() != -999.0 and gps.get_longitude() != -999.0 and gps.get_validity() == "A":
            lat = str(gps.get_latitude())  # store latitude in lat variable
            lon = str(gps.get_longitude()) # stor longitude in lon variable
            return lat, lon                # multiple return values, needs unpacking or it will be tuple format
        else:                              # if latitude and longitude are invalid
            print(f"GPS data to server not valid:\nlatitude: {lat}\nlongtitude: {lon}")
            return False
    else:
        return False
                                           # Make client object to connect to thingsboard
client = TBDeviceMqttClient(secrets.SERVER_IP_ADDRESS, access_token = secrets.ACCESS_TOKEN)
client.connect()                           # Connecting to ThingsBoard
print("connected to thingsboard, starting to send and receive data")

while True:
    try:
        # Kontrol af ledig hukommelse
        if gc.mem_free() < 2000:
            print("Garbage collected!")
            gc.collect()

        # Manuel test af buzzer og LED
        if button.value() == 0:
            led1.on()
            led2.value(0)
            led3.value(1)

            if time.ticks_diff(time.ticks_ms(), last_switch) >= frequency_interval:

                if current_frequency == 440:
                    current_frequency = 220
                else:
                    current_frequency = 440

                last_switch = time.ticks_ms()

            buzzer_pwm.freq(current_frequency)
            buzzer_pwm.duty(512)

        else:
            led1.off()
            led2.value(1)
            led3.value(0)
            buzzer_pwm.duty(0)
            current_frequency = 440
            last_switch = time.ticks_ms()

        # DHT11 temperaturmåling
        if time.ticks_diff(time.ticks_ms(), next_time) >= 0:
            next_time = time.ticks_add(time.ticks_ms(), event_delay)
            dht11.measure()
            temp = dht11.temperature()
            print('Temperatur: %3d *C' % temp)

        # GPS-aflæsning
        lat_lon = get_lat_lon()

        # ThingsBoard telemetry
        if time.ticks_diff(time.ticks_ms(), next_telemetry_time) >= 0 and lat_lon:
            next_telemetry_time = time.ticks_add(
                time.ticks_ms(), telemetry_interval
            )

            print(f"free memory: {gc.mem_free()}")

            if lat_lon:
                telemetry = {
                    'latitude': lat_lon[0],
                    'longitude': lat_lon[1],
                    'speed': gps.get_speed(),
                    'course': gps.get_course(),
                    'temperature': temp
                }

                print(telemetry)
                client.send_telemetry(telemetry)

    except KeyboardInterrupt:
        led1.off()
        buzzer_pwm.duty(0)
        print("Disconnected!")
        client.disconnect()
        reset()

        

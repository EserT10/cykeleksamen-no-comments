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
from machine import reset, UART, Pin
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
        
        if gc.mem_free() < 2000:          # free memory if below 2000 bytes left
            print("Garbage collected!")
            gc.collect()                  # free memory 
        
        
        if time.ticks_diff(time.ticks_ms(), next_time) >= 0:
            next_time = time.ticks_add(time.ticks_ms(), event_delay)
            dht11.measure()
            temp = dht11.temperature()
            print('Temperatur: %3d *C' % temp)
            

            
        lat_lon = get_lat_lon()           # multiple returns in tuple format
        
        if time.ticks_diff(time.ticks_ms(), next_telemetry_time) >= 0 and lat_lon:
            next_telemetry_time = time.ticks_add(time.ticks_ms(), telemetry_interval)
            print(f"free memory: {gc.mem_free()}") # monitor memory left

#           print(lat_lon) #printer kun lattitude og longtitude
            if lat_lon:
                # store telemetry in dictionary      
                telemetry = {'latitude': lat_lon[0], 'longitude': lat_lon[1], 'speed': gps.get_speed(), 'course': gps.get_course(), 'temperature': temp}
                print(telemetry)
                
                client.send_telemetry(telemetry) #Sending telemetry                           # send telemetry once every second
   
    except KeyboardInterrupt:
        print("Disconnected!")
        client.disconnect()               # Disconnecting from ThingsBoard
        reset()                           # reset ESP32

        

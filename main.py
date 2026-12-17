from uthingsboard.client import TBDeviceMqttClient
import time
from machine import reset, UART, Pin, PWM
import dht
import gc
import secrets
from gps_simple import GPS_SIMPLE

gps_port = 2                               
gps_speed = 9600                           
uart = UART(gps_port, gps_speed)           
gps = GPS_SIMPLE(uart)                     


dht11_pin = 19
event_delay = 1000
next_time = time.ticks_ms()
dht11 = dht.DHT11(Pin(dht11_pin))

telemetry_interval = 1000
next_telemetry_time = time.ticks_ms()


RED_PIN = 26
YELLOW_PIN = 12
GREEN_PIN = 13

led1 = Pin(RED_PIN, Pin.OUT)
led1.value(0)

led2 = Pin(YELLOW_PIN, Pin.OUT)
led2.value(1)

led3 = Pin(GREEN_PIN, Pin.OUT)
led3.value(0)


BUZZER_PIN = 14
buzzer_pin = Pin(BUZZER_PIN, Pin.OUT)
buzzer_pwm = PWM(buzzer_pin, duty=0)


BUTTON_PIN = 4
button = Pin(BUTTON_PIN, Pin.IN)


current_frequency = 440
frequency_interval = 500
last_switch = time.ticks_ms()

def get_lat_lon():
    lat = lon = None                       
    if gps.receive_nmea_data():            
                                           
        if gps.get_latitude() != -999.0 and gps.get_longitude() != -999.0 and gps.get_validity() == "A":
            lat = str(gps.get_latitude())  
            lon = str(gps.get_longitude()) 
            return lat, lon                
        else:                              
            print(f"GPS data to server not valid:\nlatitude: {lat}\nlongtitude: {lon}")
            return False
    else:
        return False
                                           
client = TBDeviceMqttClient(secrets.SERVER_IP_ADDRESS, access_token = secrets.ACCESS_TOKEN)
client.connect()                           
print("connected to thingsboard, starting to send and receive data")

while True:
    try:
        
        if gc.mem_free() < 2000:
            print("Garbage collected!")
            gc.collect()

        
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

        
        if time.ticks_diff(time.ticks_ms(), next_time) >= 0:
            next_time = time.ticks_add(time.ticks_ms(), event_delay)
            dht11.measure()
            temp = dht11.temperature()
            print('Temperatur: %3d *C' % temp)

        
        lat_lon = get_lat_lon()

        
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

        

from machine import Pin, PWM
from time import sleep, ticks_ms, ticks_diff

# LED lys
RED_PIN = 26
YELLOW_PIN = 12
GREEN_PIN = 13

# Buzzeren
BUZZER_PIN = 14
buzzer_pin = Pin(BUZZER_PIN, Pin.OUT)
buzzer_pwm = PWM(buzzer_pin, duty=0)

# Knap 1 - PB1
BUTTON_PIN = 4
button = Pin(BUTTON_PIN, Pin.IN)

# Rød LED
led1 = Pin(RED_PIN, Pin.OUT)
led1.off()  # Start slukket
led1.value(0)

# Gul LED
led2 = Pin(YELLOW_PIN, Pin.OUT)
led2.on()  # Aktiv lav, start slukket
led2.value(1)

# Grøn LED
led3 = Pin(GREEN_PIN, Pin.OUT)
led3.off()  # Start slukket
led3.value(0)

# Trafiklysets intervaller
led1Interval = 5000
led2Interval = 2000
led3Interval = 5000

traffic_state = 0
last_traffic_switch = ticks_ms()

# Buzzerens frekvens og tidsstyring
current_frequency = 440
frequency_interval = 500
last_switch = ticks_ms()

print('Trafik Lyset Startes!')

while True:
    displayed_state = traffic_state

    if traffic_state == 0:
        led1.on()
        led2.value(1)
        led3.off()

        if ticks_diff(ticks_ms(), last_traffic_switch) >= led1Interval:
            traffic_state = 1
            last_traffic_switch = ticks_ms()
            print(traffic_state)

    elif traffic_state == 1:
        led1.on()
        led2.value(0)
        led3.off()

        if ticks_diff(ticks_ms(), last_traffic_switch) >= led2Interval:
            traffic_state = 2
            last_traffic_switch = ticks_ms()
            print(traffic_state)

    elif traffic_state == 2:
        led1.off()
        led2.value(1)
        led3.on()

        if ticks_diff(ticks_ms(), last_traffic_switch) >= led3Interval:
            traffic_state = 3
            last_traffic_switch = ticks_ms()
            print(traffic_state)

    elif traffic_state == 3:
        led1.off()
        led2.value(0)
        led3.off()

        if ticks_diff(ticks_ms(), last_traffic_switch) >= led2Interval:
            traffic_state = 0
            last_traffic_switch = ticks_ms()
            print(traffic_state)

    # Alarm ved rødt lys
    if button.value() == 0 and (displayed_state == 0 or displayed_state == 1):

        if ticks_diff(ticks_ms(), last_switch) >= frequency_interval:

            if current_frequency == 440:
                current_frequency = 220
            else:
                current_frequency = 440

            last_switch = ticks_ms()

        buzzer_pwm.freq(current_frequency)
        buzzer_pwm.duty(512)
        print("Advarsel! Rødt Lys")

    else:
        buzzer_pwm.duty(0)
        current_frequency = 440
        last_switch = ticks_ms()

    sleep(0.1)
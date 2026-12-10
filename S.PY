import RPi.GPIO as GPIO
import time
import serial

GPIO.setmode(GPIO.BCM)

# Pins
torch_btn = 17
sos_btn = 27
torch_led = 22
motor = 23
elec_sensor = 24
elec_led = 5
buzzer = 6

# Setup
GPIO.setup(torch_btn, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(sos_btn, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(torch_led, GPIO.OUT)
GPIO.setup(motor, GPIO.OUT)
GPIO.setup(elec_led, GPIO.OUT)
GPIO.setup(buzzer, GPIO.OUT)
GPIO.setup(elec_sensor, GPIO.IN)

# GPS
try:
    gps = serial.Serial("/dev/serial0", 9600, timeout=1)
except:
    gps = None
    print("GPS not connected")

# GSM (change port if needed)
try:
    gsm = serial.Serial("/dev/ttyUSB0", 9600, timeout=1)
    time.sleep(2)
except:
    gsm = None
    print("GSM not connected")

#  Get GPS Coordinates
def get_location():
    if gps is None:
        return None, None
    
    for _ in range(20):
        line = gps.readline().decode(errors='ignore')
        
        if "$GPGGA" in line:
            data = line.split(",")
            
            if data[2] and data[4]:
                lat = float(data[2])
                lon = float(data[4])
                
                lat = int(lat/100) + (lat % 100)/60
                lon = int(lon/100) + (lon % 100)/60
                
                return lat, lon
    return None, None

#  Send SMS
def send_sms(message):
    if gsm is None:
        print("GSM not working")
        return
    
    gsm.write(b'AT\r')
    time.sleep(1)
    
    gsm.write(b'AT+CMGF=1\r')   # Text mode
    time.sleep(1)
    
    gsm.write(b'AT+CMGS="+91XXXXXXXXXX"\r')  # Replace with your number
    time.sleep(1)
    
    gsm.write(message.encode())
    gsm.write(b"\x1A")  # CTRL+Z
    time.sleep(3)
    
    print("SMS Sent!")

try:
    while True:

        #  Torch
        if GPIO.input(torch_btn) == 0:
            GPIO.output(torch_led, 1)
        else:
            GPIO.output(torch_led, 0)

        # SOS Button
        if GPIO.input(sos_btn) == 0:
            print("SOS Pressed!")

            #  Vibration
            for i in range(3):
                GPIO.output(motor, 1)
                time.sleep(5)
                GPIO.output(motor, 0)
                time.sleep(1)

            #  Get Location
            lat, lon = get_location()

            if lat and lon:
                maps_link = f"https://maps.google.com/?q={lat},{lon}"
                message = f"EMERGENCY! I need help.\nLocation:\n{maps_link}"
            else:
                message = "EMERGENCY! Location not found."

            print(message)

            # 📩 Send SMS
            send_sms(message)

        # ⚡ Electric Sensor
        if GPIO.input(elec_sensor) == 1:
            GPIO.output(elec_led, 1)
            GPIO.output(buzzer, 1)
        else:
            GPIO.output(elec_led, 0)
            GPIO.output(buzzer, 0)

        time.sleep(0.2)

except KeyboardInterrupt:
    GPIO.cle


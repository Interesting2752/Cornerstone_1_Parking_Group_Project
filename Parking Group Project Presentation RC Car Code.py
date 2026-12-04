"""
This code is designed to move an RC car in all 4 directions through a joystick
whilst also doing so gradually and proportional to the movement on the joystick
so that someone could try to park the car using the parking system sensor.
Hope you enjoy!

Made by Kaitai Chen using code modified from Mostafa El-Zayat
November 24, 2026

Note: Maximum x is 65535, minimum is roughly 300, neutral is roughly 32200-32300
Minimum y is roughly 300, maximum is 65535, neutral is roughly 33000-33100
"""

### Imported modules

from machine import Pin, PWM, ADC
from time import sleep
import sys

### Pins for car parts and joystick

PWM_A = PWM(Pin(16)) # Pin for the power to the right motor
PWM_A.freq(1000) # Amount of power to the right motor
PWM_B = PWM(Pin(15)) # Pin for the power to the left motor
PWM_B.freq(1000) # Amount of power to the left motor

AIN_1 = Pin(18, Pin.OUT) # Pin for the forward component of the right motor
AIN_2 = Pin(17, Pin.OUT) # Pin for the backward component of the right motor
BIN_1 = Pin(13, Pin.OUT) # Pin for the forward component of the left motor
BIN_2 = Pin(14, Pin.OUT) # Pin for the backward component of the left motor

VRX = ADC(Pin(26)) # Pin for the x-component of the joystick
VRY = ADC(Pin(27)) # Pin for the y-component of the joystick
SW = Pin(3, Pin.IN, Pin.PULL_UP) # Switch pin

### Settings

speed = 0 # Empty speed variable to call for later
Speed_Factor = 0.80 # Factor of speed, decrease in case the car is too fast
Turning_Factor = 2 # Increase this in case car turns too slow
TRIM_A = 1.00 # Decrease this if the car drifts towards the left
TRIM_B = 1.00 # Decrease this if the car drifts towards the right
FLIP_A = False # Flip if right motor spins backwards
FLIP_B = False # Flip if left motor spins backwards

### Functions

def YSpeed(Joystick_Y, speed_factor):
    # This function is meant to calculate the speed that goes forwards and backwards
    # based on joystick position in the y-axis
    if Joystick_Y <= 33500 and Joystick_Y >= 32500: # In case joystick is at a neutral position, the speed is set to zero
        speed = 0
    else:
        speed = -(Joystick_Y - 33000)/330 * speed_factor # Calculate speed by the joystick's y-position, converting into a percentage from -100% to 100% and multiplying by a speed factor
    return speed # Return speed as a variable
    
def XSpeed(Joystick_X, speed, turning_factor):
    # This function is meant to calculate the direction of the car to the left or right
    # based on joystick position in the x-axis and the speed of the car
    x = (Joystick_X - 33000)/330000 * turning_factor # Convert joystick's x-position into a small 0.1 value multiplied by the turning factor
    speedL = max(min(speed * (1+x), 100), -100) # Multiply speed with the x-drift to find the left motor's speed without it exceeding 100% on both sides
    speedR = max(min(speed * (1-x), 100), -100) # Multiply speed with the x-drift to find the right motor's speed without it exceeding 100% on both sides
    return (speedL, speedR) # Return the speed of the left and right motors as variables

def motor(IN_1, IN_2, PWM, speed, FLIP, TRIM):
    # This function provides power to the motors of the car based on previously established speeds, trims, and the flip of the motor
    if FLIP: # In case flip of the motor is needed
        speed = -speed # The motor's direction is flipped
    IN_1.value(1 if speed > 0 else 0) # Motor moves forward in case speed is positive
    IN_2.value(1 if speed < 0 else 0) # Motor moves backwards in case speed is negative
    PWM.duty_u16(int(min(abs(speed) * TRIM, 100) / 100 * 65535)) # Function to actually calculate amount of power provided to the motor and create the speed from there

def drive(speedL, speedR):
    # This function calls the motor function for both motors in order to move the car
    motor(AIN_1, AIN_2, PWM_A, speedR, FLIP_A, TRIM_A) # Motor function called for right motor
    motor(BIN_1, BIN_2, PWM_B, speedL, FLIP_B, TRIM_B) # Motor function called for left motor
    
# Main Code
    
while True: # This is the code that runs to power the car
    Y_Axis = VRY.read_u16() # Reads the joystick's y-position
    print("The Y value is: " + str(Y_Axis)) # Y-value is printed for purposes of debugging
    X_Axis = VRX.read_u16() # Reads the joystick's x-position
    print("The X_value is: " + str(X_Axis)) # X-value is printed for purposes of debugging
    speed = YSpeed(Y_Axis, Speed_Factor) # Speed is calculated
    print("The speed is: " + str(speed) + "%") # Speed if printed for purposes of debugging
    Switch = SW.value() # Switch valued is read, 1 is unpressed while 0 is pressed
    print(Switch) # Switch value is printed for purposes of debugging
    speedL, speedR = XSpeed(X_Axis, speed, Turning_Factor) # Speeds for the left and right motors are calculated
    print(speedL, speedR) # Speed of both motors is printed for debugging
    sleep(0.1) # Short rest to ensure code isn't overloading
    drive(speedL, speedR) # Drive function is finally called
    if Switch == 0: # The switch will be pressed down to turn off the car and end the code
        drive(0, 0) # Motors turn off
        sys.exit(0) # Code is exited
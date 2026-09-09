from machine import *
import time
adc_f = ADC(2)
adc_hv = ADC(3)

disable_f = Pin(6, Pin.OUT, value=1)
disable_hv = Pin(9, Pin.OUT, value=1)
mosfet = Pin(8, Pin.OUT, value = 0)
#blue = int(input(), 2)
#green = int(input(), 2)
#red = int(input(), 2)
#g = int(input(), 2)
blue = 4
green = 2
red = 1
g = 15




def get(color, bit):
    return (color >> (bit - 1)) & 1


spi = SPI(
    1,
    baudrate=100_000,
    polarity=0,
    phase=0,
    sck=Pin(19),
    mosi=Pin(18),
    firstbit=SPI.LSB
)

# also known as "strobe"
latch = Pin(21, Pin.OUT, value=0)
blanking = Pin(20, Pin.OUT, value=0)

def write_shift_register(value):
    if len(value) != 5:
        print("gowno dales")
    spi.write(bytes(value))
    latch.on()
    time.sleep_ms(1)
    latch.off()
    print("Wrote", value)

write_shift_register([0xAA]*5)

def print_voltages():
    print("HV: ", adc_hv.read_uv()*101.0/1000000)
    print("F: ", adc_f.read_uv()*101.0/1000000)

def bits_to_bytes():
    bitlist = [get(blue, 3), get(green, 3), get(red, 3), 0, get(blue, 4), 
     get(green, 4), get(red, 4), 0, get(blue, 5), get(green, 5), 
     get(red, 5), 0, get(blue, 6), get(green, 6), get(red, 6), 
     0, get(blue, 7), get(green, 7), get(red, 7), 0, 
     get(blue, 1), get(green, 1), get(red, 1), 0, get(blue, 2), 
     get(green, 2), get(red, 2), 0, 0, 0, 
     0, get(g, 1), get(g, 2), get(g, 3), get(g, 4), 
     get(g, 5), 0, 0, 0, 0]
    return bitlist

print_voltages()
time.sleep(1)
disable_f.value(0)
time.sleep(1)
print_voltages()
mosfet.on()
print("f_pwm on")
time.sleep(3)
disable_hv.value(0)
print("hv on")
time.sleep(5)


for i in range(3):
    time.sleep(1)
    write_shift_register([i%256]*5)
    print_voltages()

out = 0
bitlist = bits_to_bytes()
for bit in bitlist:
    out = (out << 1) | bit
print(out)

write_shift_register(out.to_bytes(5, byteorder='little'))


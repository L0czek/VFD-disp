from machine import *
import time
adc_f = ADC(2)
adc_hv = ADC(3)

disable_f = Pin(6, Pin.OUT, value=1)
disable_hv = Pin(9, Pin.OUT, value=1)
pwm = PWM(8, freq = 1000, duty_u16 = 0)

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

def turn_on_PWM():
    for duty in range(128, 65535/2, 128):
        pwm.duty_u16(duty)
        time.sleep_ms(10)
    #tbc

def write_shift_register(value):
    if len(value) != 5:
        print("gowno dales")
    spi.write(bytes(value))
    latch.on()
    time.sleep_ms(1)
    latch.off()
    print("Wrote", value)

#iwrite_shift_register([0xAA]*5)

def print_voltages():
    print("HV: ", adc_hv.read_uv()*101.0/1000000)
    print("F: ", adc_f.read_uv()*101.0/1000000)

def get(colour, bit):
    return (colour >> (bit - 1)) & 1

def display(blue, green, red, g):
    bitlist = [get(blue, 3), get(green, 3), get(red, 3), 0, get(blue, 4), 
    get(green, 4), get(red, 4), 0, get(blue, 5), get(green, 5), 
    get(red, 5), 0, get(blue, 6), get(green, 6), get(red, 6), 0, get(blue, 7), get(green, 7), get(red, 7), 0, 
    get(blue, 1), get(green, 1), get(red, 1), 0, get(blue, 2), 
    get(green, 2), get(red, 2), 0, 0, 0, 
    0, get(g, 1), get(g, 2), get(g, 3), get(g, 4), 
    get(g, 5), 0, 0, 0, 0]
    out = 0
    print ("dlugosc bitlisty")
    print (len(bitlist))
    for bit in bitlist:
        out = (out << 1) | bit
    write_shift_register(out.to_bytes(5, byteorder = 'little'))
    print("on")

def display_adv(rows): #representing on bits in rows
    if len(rows) != 5:
        print("podaj wszystkie rzedy")
    for reps in range(1, 100000): 
        for row_ind in range(1, 5):
            blue = 0
            green = 0
            red = 0
            for bit in range(0, 20):
                if ((rows[row_ind - 1] >> bit) & 1) == 1:
                    if bit % 3 == 0:
                        blue += (1 << (bit//3))
                    elif bit % 3 == 1:
                        red += (1 << (bit//3))
                    else:
                        green += (1 << (bit//3))
            display(blue, green, red, (1 << (row_ind - 1)))
            print("row ", row_ind, blue, red, green) 
            time.sleep(0.002)
                
print_voltages()
time.sleep(1)
disable_f.value(0)
time.sleep(1)
print_voltages()
turn_on_PWM()
print("f_pwm on")
time.sleep(3)
disable_hv.value(0)
print("hv on")
time.sleep(5)


#for i in range(3):
#    time.sleep(1)
#    write_shift_register([i%256]*5)
#    print_voltages()

#display(127, 127, 127, 31)
#time.sleep_ms(10000)
#display(0, 0, 0, 0)
display_adv([924, 3171, 3075, 924, 96])

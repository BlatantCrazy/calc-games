# Key tester for Casio fx-CG100
# Shows the code of the held key.
# Expected: up 14, left 23, OK 24,
# right 25, down 34, EXE 95
# AC: quit
from casioplot import *

old = -1
while True:
  k = getkey()
  if k != old:
    clear_screen()
    draw_string(10, 10, "Hold a key. AC: quit")
    draw_string(10, 50, "Code: " + str(k), (220, 0, 0), "large")
    show_screen()
    old = k

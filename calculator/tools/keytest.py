# KEYTEST (fx-CG100): shows the code of each key you press, and lists the last ones, so the calculator app's keys can be
# checked against the real calculator. Run it, press keys one at a time, and read the codes. AC stops it.
from casioplot import *
seen, last = [], 0
while True:
    k = getkey()
    if k and k != last:
        seen = (seen + [k])[-12:]
        clear_screen()
        draw_string(10, 10, "Press a key (AC stops)", (0, 0, 0), "medium")
        draw_string(10, 50, "Code: " + str(k), (0, 0, 0), "large")
        draw_string(10, 110, "Last: " + " ".join([str(c) for c in seen]), (90, 90, 90), "small")
        show_screen()
    last = k

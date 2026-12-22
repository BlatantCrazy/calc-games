# HOMEKEY (fx-CG100): copy it next to home.py and the games. While the home screen runs, go is its function that the
# games call when HOME is pressed: the game pauses and the home screen shows, until that game is picked again.
go = None
FONTS = None  # (FM, AW, TL): the font measures home.py made, so each game (and home.py run again) skips making its own
AC = 0  # 1: an app caught AC itself (Calc Chat), so the home screen stops too
SH = 0  # SHIFT was pressed lately (a count of key reads since): AC just after it is SHIFT+AC, OFF

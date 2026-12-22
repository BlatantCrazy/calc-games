# Calc Games

13 games and an offline chat helper for the **Casio fx-CG100** calculator, written in Python. You can also play them on a computer.

![The home screen, with an icon for each game](docs/screenshots/home.png)

**[Play on a computer](#play-on-a-computer)** · **[Put them on your calculator](#put-them-on-your-calculator)** · **[Controls](#controls)** · **[Problems](#problems)**

## The games

| | | |
|:---:|:---:|:---:|
| ![Block Pack](docs/screenshots/pack.png)<br>**Block Pack**<br>Fit blocks to fill rows and columns | ![Boom Valley](docs/screenshots/boom.png)<br>**Boom Valley**<br>Tank battle with wind, 1 or 2 players | ![Brick Smash](docs/screenshots/bricks.png)<br>**Brick Smash**<br>Break the bricks, catch the power-ups |
| ![Chess](docs/screenshots/chess.png)<br>**Chess**<br>Play the computer or a friend, with hints and undo | ![Mine Finder](docs/screenshots/mines.png)<br>**Mine Finder**<br>Clear the field without hitting a mine | ![Moon Drop](docs/screenshots/lander.png)<br>**Moon Drop**<br>Land gently on a flat pad |
| ![Number Slide](docs/screenshots/slide.png)<br>**Number Slide**<br>Join equal tiles to reach 2048 | ![Paddle Ball](docs/screenshots/paddle.png)<br>**Paddle Ball**<br>Bat and ball, 1 or 2 players | ![Snake](docs/screenshots/snake.png)<br>**Snake**<br>Four board sizes, with walls, wrap or rocks |
| ![Block Fall](docs/screenshots/fall.png)<br>**Block Fall**<br>Stack falling blocks and clear rows | ![Road Hop](docs/screenshots/hop.png)<br>**Road Hop**<br>Dodge the cars, ride the logs | ![Tower Guard](docs/screenshots/guard.png)<br>**Tower Guard**<br>Build towers to stop the waves |
| ![Nine Grid](docs/screenshots/nine.png)<br>**Nine Grid**<br>Number puzzles at three levels | | |

**Calc Chat** is on the home screen too. It works offline and can do maths and algebra, explain GCSE topics, and translate between English and Spanish. Type `help` in it to see everything.

Every game has nine colour themes and a CONTROLS screen in its menu.

## Play on a computer

You need Python 3 with tkinter. Nothing else has to be installed.

1. On this page, choose **Code > Download ZIP**, then unzip it.
2. Open a terminal in the unzipped folder.
3. Run:

   ```bash
   python3 pc/play.py
   ```

   On Windows, use `py pc\play.py`.

To go straight to one game, add its name:

```bash
python3 pc/play.py snake
```

The names are `pack` `boom` `bricks` `chat` `chess` `mines` `lander` `slide` `paddle` `snake` `fall` `hop` `guard` `nine`.

The window is the same size as the calculator's screen, 384 x 192. Scores and settings are saved when you close it.

## Put them on your calculator

You don't need Python on your computer for this.

1. Choose **Code > Download ZIP** on this page, then unzip it.
2. Connect the calculator with a USB data cable. On the calculator, pick **USB Flash** and press **OK**. It appears on your computer as a USB drive.
3. Copy all the files **inside** `copy-to-calculator` to the top level of that drive, not into a folder. The games need to be side by side.
4. Eject the drive on your computer. Wait for **Complete!** on the calculator, press **OK**, then unplug it.
5. Open the **Python** app, open `home.py` and run it. If the Editor won't open it, type `import home` in the Shell instead.

**Never format the calculator's drive**, even if your computer suggests it: that wipes the calculator.

**To keep your scores:** leaving the Python app clears them. Before you leave, press **SETTINGS** on the home screen and follow the steps it shows.

**If you only want some games**, copy those files plus `gamekit.py` and `gameui.py`, and run the game's own file. Chess also needs `chesslib.py`, and Tower Guard needs `guarddat.py`.

## Controls

| Calculator | Computer | What it does |
|---|---|---|
| Arrows | Arrows or WASD | Move |
| OK | Space | Pick |
| EXE | Enter | Pick, fire or drop |
| DEL | Esc or Backspace | Pause, or go back |
| HOME | H or Home | Home screen (your round is kept) |
| 0 to 9 | 0 to 9 | Used in some games |
| SHIFT | Shift | Hint, hold or undo in some games |
| `\|<` and `>\|` | Q and E | Next piece, flag or drive |
| x | X | Black screen; press again to come back |
| SETTINGS | F1 | Save code (home screen) |
| | F2 and F3 | Slower and faster |

**Two-player Paddle Ball:** on the calculator, left is SHIFT and 0, right is TOOLS and EXE. On a computer, left is W and S, right is I and K.

**Calc Chat on a computer:** just type and press Enter. Esc goes back to the home screen.

## Problems

| What you see | What to do |
|---|---|
| "The games need tkinter" | The message lists the command for your system |
| `python3` isn't found (Windows) | Install Python from [python.org](https://www.python.org/downloads/), then use `py` |
| The games run too fast or too slowly on a computer | Press F2 or F3. The normal speed is an estimate of the calculator's |
| "Out of memory" on the calculator | Leave the home screen and run `home.py` again |
| A game says a module is missing on the calculator | Copy everything in `copy-to-calculator` again, at the top level of the drive |

## Changing the games

| Folder | What's in it |
|---|---|
| `calculator/games` | The games |
| `calculator/shared` | The home screen, and the code every game uses |
| `calculator/chat` | Calc Chat, its GCSE dictionaries and its Spanish words |
| `calculator/tools` | Key testers |
| `pc` | The computer window. It runs the same files as the calculator |
| `copy-to-calculator` | Everything in `calculator`, together in one folder |

Edit the files in `calculator`, not the copies. Try your change with `pc/play.py`, then update the copies with:

```bash
python3 pc/collect.py
```

### Finding bugs

The computer version is only a layer under the calculator's own files, so a bug you see there is a bug in the game. `pc/casioplot.py` stands in for the calculator's screen and keys, and `pc/window.py` shows them. If a game asks for something the calculator can't do, the terminal prints `BUG:` with the file and line.

A robot can also play the games for you, very fast and with no window, and report crashes, screens that come back wrong and scores that don't save:

```
python3 pc/test.py
python3 pc/test.py snake chess -n 20
```

It plays two games at a time so your computer stays usable. Add `-j 6` for more.

The calculator needs plain English letters (ASCII) in the files, and shortens file names longer than 8 characters.

## Licence

[MIT](LICENSE): you can use, change and share this, as long as you keep the licence notice with it.

The letters in the computer window (`pc/pcfont.py`) are drawn from the [DejaVu Sans](https://dejavu-fonts.github.io/License.html) font, which has its own free licence.

---

This is a fan project. It isn't made or approved by Casio.

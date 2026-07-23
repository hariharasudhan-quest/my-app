# Snake Game

A small, dependency-free Snake game written in Python with Tkinter.

## Run it

Prerequisite: Python 3 with Tkinter and a graphical display (Tkinter is
included with most standard Python installations).

```sh
python3 snake_game.py
```

Use the arrow keys or `W`, `A`, `S`, and `D` to move. Eating red food increases
your score and snake length. Hitting a wall or the snake ends the game; press
`R` to restart, or `Q`/`Esc` to quit.

## Test the game rules

```sh
python3 -m unittest -v
```

"""A small, dependency-free Snake game built with Tkinter."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import random
try:
    import tkinter as tk
except ModuleNotFoundError:  # Allows rules-only tests on minimal Python installs.
    tk = None


CELL_SIZE = 20
BOARD_WIDTH = 30
BOARD_HEIGHT = 20
TICK_MS = 115


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def opposite(self) -> "Direction":
        return {Direction.UP: Direction.DOWN, Direction.DOWN: Direction.UP,
                Direction.LEFT: Direction.RIGHT, Direction.RIGHT: Direction.LEFT}[self]


Position = tuple[int, int]


@dataclass
class GameState:
    """Rules and state independent of the UI, making game behavior testable."""

    width: int = BOARD_WIDTH
    height: int = BOARD_HEIGHT
    randomizer: random.Random = field(default_factory=random.Random)
    snake: list[Position] = field(init=False)
    direction: Direction = field(init=False, default=Direction.RIGHT)
    pending_direction: Direction = field(init=False, default=Direction.RIGHT)
    food: Position = field(init=False)
    score: int = field(init=False, default=0)
    game_over: bool = field(init=False, default=False)

    def __post_init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        center_x, center_y = self.width // 2, self.height // 2
        self.snake = [(center_x, center_y), (center_x - 1, center_y), (center_x - 2, center_y)]
        self.direction = self.pending_direction = Direction.RIGHT
        self.score = 0
        self.game_over = False
        self.food = self._place_food()

    def set_direction(self, direction: Direction) -> None:
        if not self.game_over and direction is not self.direction.opposite:
            self.pending_direction = direction

    def step(self) -> None:
        """Advance one tick, handling food, walls, and self collisions."""
        if self.game_over:
            return
        self.direction = self.pending_direction
        dx, dy = self.direction.value
        head_x, head_y = self.snake[0]
        new_head = (head_x + dx, head_y + dy)
        ate_food = new_head == self.food
        body_to_check = self.snake if ate_food else self.snake[:-1]
        if (not (0 <= new_head[0] < self.width and 0 <= new_head[1] < self.height)
                or new_head in body_to_check):
            self.game_over = True
            return
        self.snake.insert(0, new_head)
        if ate_food:
            self.score += 1
            self.food = self._place_food()
        else:
            self.snake.pop()

    def _place_food(self) -> Position:
        available = [(x, y) for y in range(self.height) for x in range(self.width)
                     if (x, y) not in self.snake]
        return self.randomizer.choice(available) if available else (-1, -1)


class SnakeApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Snake")
        self.root.resizable(False, False)
        self.state = GameState()
        self.score_label = tk.Label(root, font=("Arial", 14, "bold"), padx=10, pady=8)
        self.score_label.pack(fill="x")
        self.canvas = tk.Canvas(root, width=BOARD_WIDTH * CELL_SIZE,
                                height=BOARD_HEIGHT * CELL_SIZE, bg="#101820", highlightthickness=0)
        self.canvas.pack()
        self.root.bind("<KeyPress>", self.on_key)
        self.draw()
        self.tick()

    def on_key(self, event: tk.Event) -> None:
        keys = {"Up": Direction.UP, "w": Direction.UP, "W": Direction.UP,
                "Down": Direction.DOWN, "s": Direction.DOWN, "S": Direction.DOWN,
                "Left": Direction.LEFT, "a": Direction.LEFT, "A": Direction.LEFT,
                "Right": Direction.RIGHT, "d": Direction.RIGHT, "D": Direction.RIGHT}
        if event.keysym in ("r", "R") and self.state.game_over:
            self.state.reset()
            self.tick()
        elif event.keysym in ("Escape", "q", "Q"):
            self.root.destroy()
        elif event.keysym in keys:
            self.state.set_direction(keys[event.keysym])

    def tick(self) -> None:
        self.state.step()
        self.draw()
        if not self.state.game_over:
            self.root.after(TICK_MS, self.tick)

    def draw(self) -> None:
        self.canvas.delete("all")
        for index, (x, y) in enumerate(self.state.snake):
            self._cell(x, y, "#66d17a" if index == 0 else "#3fa65a")
        self._cell(*self.state.food, "#ef5350")
        self.score_label.config(text=f"Score: {self.state.score}    Arrow keys / WASD to move")
        if self.state.game_over:
            self.canvas.create_rectangle(85, 155, 515, 245, fill="#17232d", outline="")
            self.canvas.create_text(300, 185, text="Game over", fill="white", font=("Arial", 24, "bold"))
            self.canvas.create_text(300, 215, text="Press R to restart or Q / Esc to quit",
                                    fill="white", font=("Arial", 12))

    def _cell(self, x: int, y: int, color: str) -> None:
        padding = 2
        self.canvas.create_rectangle(x * CELL_SIZE + padding, y * CELL_SIZE + padding,
                                     (x + 1) * CELL_SIZE - padding, (y + 1) * CELL_SIZE - padding,
                                     fill=color, outline="")


def main() -> None:
    if tk is None:
        raise SystemExit("Tkinter is required to run the graphical Snake game.")
    root = tk.Tk()
    SnakeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

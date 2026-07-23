import random
import unittest

from snake_game import Direction, GameState


class GameStateTests(unittest.TestCase):
    def new_state(self) -> GameState:
        return GameState(width=8, height=8, randomizer=random.Random(1))

    def test_food_grows_snake_and_increases_score(self) -> None:
        state = self.new_state()
        state.food = (state.snake[0][0] + 1, state.snake[0][1])
        state.step()
        self.assertEqual(state.score, 1)
        self.assertEqual(len(state.snake), 4)
        self.assertNotIn(state.food, state.snake)

    def test_reverse_direction_is_ignored(self) -> None:
        state = self.new_state()
        start = state.snake[0]
        state.set_direction(Direction.LEFT)
        state.step()
        self.assertEqual(state.snake[0], (start[0] + 1, start[1]))

    def test_wall_collision_ends_game(self) -> None:
        state = self.new_state()
        state.snake = [(7, 2), (6, 2), (5, 2)]
        state.direction = state.pending_direction = Direction.RIGHT
        state.step()
        self.assertTrue(state.game_over)

    def test_self_collision_ends_game(self) -> None:
        state = self.new_state()
        state.snake = [(3, 3), (3, 4), (2, 4), (2, 3)]
        state.direction = state.pending_direction = Direction.DOWN
        state.step()
        self.assertTrue(state.game_over)

    def test_moving_into_departing_tail_is_allowed(self) -> None:
        state = self.new_state()
        state.snake = [(3, 3), (3, 4), (2, 4), (2, 3)]
        state.direction = state.pending_direction = Direction.LEFT
        state.food = (7, 7)
        state.step()
        self.assertFalse(state.game_over)
        self.assertEqual(state.snake[0], (2, 3))


if __name__ == "__main__":
    unittest.main()

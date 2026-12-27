import random
import tempfile
import unittest
from pathlib import Path
from logic import SnakeGame
from storage import Repository

class LogicTests(unittest.TestCase):
    def game(self):
        game = SnakeGame(rng=random.Random(1))
        game.start()
        return game
    def test_initial(self):
        g = SnakeGame()
        self.assertEqual((len(g.snake),g.score,g.state),(3,0,'ready'))
        self.assertNotIn(g.food,g.snake)
    def test_move(self):
        g=self.game(); g.food=(0,0); g.step()
        self.assertEqual(g.snake[0],(11,10)); self.assertEqual(len(g.snake),3)
    def test_eat(self):
        g=self.game(); g.food=(11,10); g.step()
        self.assertEqual((g.score,len(g.snake)),(10,4)); self.assertNotIn(g.food,g.snake)
    def test_reverse(self):
        g=self.game(); self.assertFalse(g.turn('Left')); g.step(); self.assertEqual(g.direction,(1,0))
    def test_one_turn_per_tick(self):
        g=self.game(); self.assertTrue(g.turn('Up')); self.assertFalse(g.turn('Left'))
        g.step(); self.assertEqual(g.direction,(0,-1))
    def test_pause(self):
        g=self.game(); g.pause(); before=g.snake[:]; g.step(); self.assertEqual(g.snake,before)
        g.pause(); self.assertEqual(g.state,'running')
    def test_wall_and_terminal(self):
        g=self.game(); g.snake=[(19,10),(18,10),(17,10)]
        self.assertEqual(g.step(),'lost'); before=g.snake[:]; g.step(); self.assertEqual(g.snake,before)
    def test_body(self):
        g=self.game(); g.snake=[(2,2),(3,2),(3,3),(2,3),(1,3)]; g.food=(0,0)
        self.assertEqual(g.step(),'lost')
    def test_vacated_tail(self):
        g=self.game(); g.snake=[(2,2),(2,3),(3,3),(3,2)]; g.food=(0,0)
        self.assertEqual(g.step(),'running'); self.assertEqual(g.snake[0],(3,2))
    def test_win(self):
        g=SnakeGame(4,4); g.start()
        g.snake=[(2,0),(1,0),(0,0),(0,1),(1,1),(2,1),(3,1),(3,2),(2,2),(1,2),(0,2),(0,3),(1,3),(2,3),(3,3)]
        g.food=(3,0); self.assertEqual(g.step(),'won'); self.assertIsNone(g.food)
    def test_reset(self):
        g=self.game(); g.score=50; g.reset(); self.assertEqual((g.state,g.score,len(g.snake)),('ready',0,3))
    def test_storage(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'test.db'; repo=Repository(path); repo.save(20,5,'Средняя','Поражение')
            self.assertEqual(Repository(path).best(),20); self.assertEqual(len(repo.history()),1)
    def test_invalid_size(self):
        with self.assertRaises(ValueError): SnakeGame(2,2)

if __name__=='__main__': unittest.main(verbosity=2)

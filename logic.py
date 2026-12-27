"""Независимая от интерфейса модель игры «Змейка»."""
import random

DIRECTIONS = {'Up': (0, -1), 'Down': (0, 1), 'Left': (-1, 0), 'Right': (1, 0)}

class SnakeGame:
    def __init__(self, width=20, height=20, rng=None):
        if width < 4 or height < 4:
            raise ValueError('Минимальный размер поля 4×4')
        self.width, self.height = width, height
        self.rng = rng or random.Random()
        self.reset()

    def reset(self):
        x, y = self.width // 2, self.height // 2
        self.snake = [(x, y), (x-1, y), (x-2, y)]
        self.direction = self.pending = (1, 0)
        self.turn_queued = False
        self.score = 0
        self.state = 'ready'
        self.food = self.spawn_food()

    def spawn_food(self):
        occupied = set(self.snake)
        free = [(x, y) for y in range(self.height) for x in range(self.width)
                if (x, y) not in occupied]
        return self.rng.choice(free) if free else None

    def start(self):
        if self.state == 'ready':
            self.state = 'running'

    def turn(self, key):
        direction = DIRECTIONS.get(key)
        if self.state != 'running' or direction is None or self.turn_queued:
            return False
        if direction == self.direction or direction == (-self.direction[0], -self.direction[1]):
            return False
        self.pending = direction
        self.turn_queued = True
        return True

    def pause(self):
        if self.state == 'running':
            self.state = 'paused'
        elif self.state == 'paused':
            self.state = 'running'

    def step(self):
        if self.state != 'running':
            return self.state
        self.direction = self.pending
        self.turn_queued = False
        x, y = self.snake[0]
        dx, dy = self.direction
        head = (x + dx, y + dy)
        eating = head == self.food
        body = self.snake if eating else self.snake[:-1]
        if not (0 <= head[0] < self.width and 0 <= head[1] < self.height) or head in body:
            self.state = 'lost'
            return self.state
        self.snake.insert(0, head)
        if eating:
            self.score += 10
            self.food = self.spawn_food()
            if self.food is None:
                self.state = 'won'
        else:
            self.snake.pop()
        return self.state

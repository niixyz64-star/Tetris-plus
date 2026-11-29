"""Board geometry, tetrominoes and single-game rules."""

from random import choice

WIDTH = 10
HEIGHT = 20
INITIAL_DROP_MS = 500
DROP_STEP_MS = 50
MIN_DROP_MS = 100
LINES_PER_LEVEL = 10

SHAPES = {
    "I": ("..../####/..../....", (1.5, 1.5)),
    "O": ("##/##", (0.5, 0.5)),
    "T": ("###/.#./...", (1, 0)),
    "S": (".##/##./...", (1, 1)),
    "Z": ("##./.##/...", (1, 1)),
    "J": ("#../###/...", (1, 1)),
    "L": ("..#/###/...", (1, 1)),
}


class Piece:
    def __init__(self, kind="T"):
        self.kind = kind
        pattern, (x, y) = SHAPES[kind]
        rows = pattern.split("/")
        left = (WIDTH - len(rows[0])) // 2
        self.cells = tuple(
            (left + col, row)
            for row, line in enumerate(rows)
            for col, cell in enumerate(line)
            if cell == "#"
        )
        self.center = (left + x, y)

    def fits(self, occupied):
        return self._fits(self.cells, occupied)

    @staticmethod
    def _fits(cells, occupied):
        return all(
            0 <= x < WIDTH and 0 <= y < HEIGHT and (x, y) not in occupied
            for x, y in cells
        )

    def _place(self, cells, center, occupied):
        if not self._fits(cells, occupied):
            return False
        self.cells = cells
        self.center = center
        return True

    def move(self, dx, dy, occupied=()):
        x, y = self.center
        return self._place(
            tuple((col + dx, row + dy) for col, row in self.cells),
            (x + dx, y + dy),
            occupied,
        )

    def rotate(self, occupied=()):
        x, y = self.center
        return self._place(
            tuple((int(x - (row - y)), int(y + (col - x))) for col, row in self.cells),
            self.center,
            occupied,
        )


class Game:
    def __init__(self, choose_piece=None):
        self.fixed = set()
        self.score = 0
        self.clear_streak = 0
        self.lines_cleared = 0
        self.choose_piece = choose_piece or (lambda: choice(tuple(SHAPES)))
        self.next_piece = Piece(self.choose_piece())
        self._spawn()

    def _spawn(self):
        candidate = self.next_piece
        if candidate.fits(self.fixed):
            self.piece = candidate
            self.next_piece = Piece(self.choose_piece())
        else:
            self.piece = None
            self.next_piece = None

    @property
    def over(self):
        return self.piece is None

    @property
    def level(self):
        return 1 + self.lines_cleared // LINES_PER_LEVEL

    @property
    def drop_interval(self):
        interval_ms = INITIAL_DROP_MS - DROP_STEP_MS * (self.level - 1)
        return max(MIN_DROP_MS, interval_ms) / 1000

    def move(self, dx):
        if not self.over:
            self.piece.move(dx, 0, self.fixed)

    def rotate(self):
        if not self.over:
            self.piece.rotate(self.fixed)

    def drop(self):
        if self.over or self.piece.move(0, 1, self.fixed):
            return
        self.fixed.update(self.piece.cells)
        self._clear_lines()
        self._spawn()

    def _clear_lines(self):
        full = [
            row for row in range(HEIGHT)
            if all((col, row) in self.fixed for col in range(WIDTH))
        ]
        if full:
            self.fixed = {
                (col, row + sum(cleared > row for cleared in full))
                for col, row in self.fixed if row not in full
            }
            self.clear_streak += 1
            self.lines_cleared += len(full)
            multiplier = 2 if self.clear_streak % 2 == 0 else 1
            self.score += 100 * len(full) * multiplier
        else:
            self.clear_streak = 0

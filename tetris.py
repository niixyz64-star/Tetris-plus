"""Run the Tetris game in a Windows terminal."""

import os
import sys
from dataclasses import dataclass
from time import monotonic, sleep

from game_logic import HEIGHT, WIDTH, Game

MIN_COLUMNS = 40
BOARD_GAP = "   "
DUAL_MIN_COLUMNS = MIN_COLUMNS * 2 + len(BOARD_GAP) + 1
MIN_ROWS = 28
HOME = "\x1b[H"
CLEAR = "\x1b[2J"
PLAYER_KEYS = ("adws", ("left", "right", "up", "down"))
ARROW_KEYS = {"K": "left", "M": "right", "H": "up", "P": "down"}
PLAYER_MODE_PROMPT = "1 Single-player  2 Two-player  Q quit"


@dataclass
class Player:
    game: Game
    deadline: float
    elapsed: float = 0.0

    @classmethod
    def start(cls, now):
        game = Game()
        return cls(game, now + game.drop_interval)

    def update(self, key, keys, now):
        if self.game.over:
            return

        left, right, rotate, down = keys
        if key == left:
            self.game.move(-1)
        elif key == right:
            self.game.move(1)
        elif key == rotate:
            self.game.rotate()

        auto_drop = now >= self.deadline
        if auto_drop or key == down:
            interval = self.game.drop_interval
            self.game.drop()
            next_interval = self.game.drop_interval
            if auto_drop or next_interval != interval:
                self.deadline = now + next_interval


def frame(game, elapsed=0):
    occupied = game.fixed if game.over else game.fixed.union(game.piece.cells)
    edge = "+" + "-" * (WIDTH * 2) + "+"
    rows = [
        "|" + "".join("[]" if (x, y) in occupied else "  " for x in range(WIDTH)) + "|"
        for y in range(HEIGHT)
    ]
    hours, remaining = divmod(int(elapsed), 3600)
    minutes, seconds = divmod(remaining, 60)
    rows[0] += "  Next:"
    if game.next_piece is None:
        rows[1] += "  -"
    else:
        cells = set(game.next_piece.cells)
        left = min(x for x, _ in cells)
        right = max(x for x, _ in cells)
        top = min(y for _, y in cells)
        bottom = max(y for _, y in cells)
        for index, y in enumerate(range(top, bottom + 1), start=1):
            blocks = "".join("[]" if (x, y) in cells else "  " for x in range(left, right + 1))
            rows[index] += "  " + blocks.rstrip()
    rows[5] += f"  Time: {hours:02d}:{minutes:02d}:{seconds:02d}"
    rows[6] += f"  Level: {game.level}"
    rows[7] += f"  Lines: {game.lines_cleared}"
    state = "State: Game Over" if game.over else "State: Playing"
    controls = "R restart  Q quit" if game.over else "A/D move  S down  W rotate  Q quit"
    return "\n".join([edge, *rows, edge, f"Score: {game.score}", state, controls])


def session_frame(players, round_over, paused):
    boards = [frame(player.game, player.elapsed).splitlines() for player in players]
    if len(boards) == 1:
        lines = boards[0]
    else:
        left, right = boards
        left = ["Player 1", *left[:-1], "A/D move  S down  W rotate"]
        right = ["Player 2", *right[:-1], "Left/Right move  Down drop  Up rotate"]
        lines = [
            f"{first:<{MIN_COLUMNS}}{BOARD_GAP}{second}".rstrip()
            for first, second in zip(left, right)
        ]
        lines.append("R restart  Q quit" if round_over else "Q quit")

    if round_over:
        lines.append(PLAYER_MODE_PROMPT)
    else:
        lines.append("Paused. P resume" if paused else "P pause")
    return "\n".join(lines)


def redraw(current_frame):
    # Clear the remainder of each line so a shorter preview leaves no old cells.
    lines = "\x1b[K\n".join(current_frame.splitlines())
    print(HOME + lines + "\x1b[J", end="", flush=True)


def read_key(console):
    if not console.kbhit():
        return ""
    key = console.getwch()
    if key in ("\x00", "\xe0"):
        return ARROW_KEYS.get(console.getwch(), "")
    return key.lower()


def run(console):
    players = []
    previous_tick = None
    last_frame = None
    paused = False
    was_small = False
    while True:
        columns, rows = os.get_terminal_size()
        key = read_key(console)
        if key == "q" or key == "\x03":
            return
        now = monotonic()

        for player in players:
            if player.game.over:
                continue
            if paused or was_small:
                player.deadline += now - previous_tick
            else:
                player.elapsed += now - previous_tick

        round_over = bool(players) and all(player.game.over for player in players)
        player_count = 0
        if not players or round_over:
            if key in ("1", "2"):
                player_count = int(key)
            elif round_over and key == "r":
                player_count = len(players)
        if player_count:
            players = [Player.start(now) for _ in range(player_count)]
            round_over = False
            paused = False

        toggled_pause = key == "p" and bool(players) and not round_over
        if toggled_pause:
            paused = not paused

        min_columns = DUAL_MIN_COLUMNS if len(players) == 2 else MIN_COLUMNS
        small = columns < min_columns or rows < MIN_ROWS
        if small:
            hint = f"Resize to {min_columns} x {MIN_ROWS}. Q quits."
            if not players or round_over:
                hint += "\n" + PLAYER_MODE_PROMPT
            elif paused:
                hint += "\nPaused. P resume"
            current_frame = "\n".join(line[:max(0, columns - 1)] for line in hint.splitlines()[:rows])
        elif not players:
            current_frame = PLAYER_MODE_PROMPT
        else:
            if not (paused or toggled_pause or was_small or player_count):
                for player, keys in zip(players, PLAYER_KEYS):
                    player.update(key, keys, now)
            round_over = all(player.game.over for player in players)
            current_frame = session_frame(players, round_over, paused)

        if current_frame != last_frame:
            redraw(current_frame)
            last_frame = current_frame
        previous_tick = now
        was_small = small
        sleep(0.01)


def main():
    if sys.platform != "win32" or not sys.stdin.isatty() or not sys.stdout.isatty():
        print("Run this game in an interactive Windows terminal.", file=sys.stderr)
        return 1

    import ctypes
    import msvcrt
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetStdHandle.restype = wintypes.HANDLE
    kernel.GetConsoleMode.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
    kernel.SetConsoleMode.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    output = kernel.GetStdHandle(-11)
    mode = wintypes.DWORD()
    if not kernel.GetConsoleMode(output, ctypes.byref(mode)) or not kernel.SetConsoleMode(
        output, mode.value | 0x0004
    ):
        print("This terminal could not enable ANSI display.", file=sys.stderr)
        return 1

    try:
        print(CLEAR + HOME + "\x1b[?25l", end="", flush=True)
        run(msvcrt)
    except KeyboardInterrupt:
        pass
    finally:
        print(CLEAR + HOME + "\x1b[?25h", end="", flush=True)
        kernel.SetConsoleMode(output, mode.value)
    return 0


if __name__ == "__main__":
    sys.exit(main())

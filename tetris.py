"""Run the Tetris game in a Windows terminal."""

import os
import sys
from time import monotonic, sleep

from game_logic import HEIGHT, WIDTH, Game

DROP_INTERVAL = 0.5
MIN_COLUMNS = 40
MIN_ROWS = 28
HOME = "\x1b[H"
CLEAR = "\x1b[2J"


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
    state = "State: Game Over" if game.over else "State: Playing"
    controls = "R restart  Q quit" if game.over else "A/D move  S down  W rotate  Q quit"
    return "\n".join([edge, *rows, edge, f"Score: {game.score}", state, controls])


def redraw(current_frame):
    # Clear the remainder of each line so a shorter preview leaves no old cells.
    lines = "\x1b[K\n".join(current_frame.splitlines())
    print(HOME + lines + "\x1b[J", end="", flush=True)


def read_key(console):
    if not console.kbhit():
        return ""
    key = console.getwch()
    if key in ("\x00", "\xe0"):
        console.getwch()
        return ""
    return key.lower()


def run(console):
    game = None
    deadline = None
    previous_tick = None
    elapsed = 0.0
    last_frame = None
    paused = False
    was_small = False
    while True:
        columns, rows = os.get_terminal_size()
        small = columns < MIN_COLUMNS or rows < MIN_ROWS
        key = read_key(console)
        if key == "q" or key == "\x03":
            return
        now = monotonic()
        playing = game is not None and not game.over
        if playing:
            if paused or was_small:
                deadline += now - previous_tick
            else:
                elapsed += now - previous_tick
        toggled_pause = playing and key == "p"
        if toggled_pause:
            paused = not paused
        if small:
            hint = "Resize to 40 x 28. Q quits."
            if paused and rows >= 2:
                hint += "\nPaused. P resume"
            current_frame = "\n".join(line[:max(0, columns - 1)] for line in hint.splitlines())
        else:
            if game is None or (game.over and key == "r"):
                game = Game()
                elapsed = 0.0
                deadline = now + DROP_INTERVAL
            elif playing and not (paused or toggled_pause or was_small):
                if key == "a":
                    game.move(-1)
                elif key == "d":
                    game.move(1)
                elif key == "w":
                    game.rotate()
                if key == "s" or now >= deadline:
                    game.drop()
                    if now >= deadline:
                        deadline = now + DROP_INTERVAL
            current_frame = frame(game, elapsed)
            if not game.over:
                current_frame += "\nPaused. P resume" if paused else "\nP pause"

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

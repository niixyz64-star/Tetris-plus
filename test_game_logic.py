"""Tests for the first playable terminal prototype."""

import unittest

from game_logic import HEIGHT, WIDTH, Game, Piece


class PieceTests(unittest.TestCase):
    def test_rotation_above_top_preserves_piece(self):
        piece = Piece()
        before = piece.cells
        self.assertFalse(piece.rotate())
        self.assertEqual(piece.cells, before)

    def test_left_and_right_boundaries(self):
        piece = Piece()
        for _ in range(3):
            self.assertTrue(piece.move(-1, 0))
        for dx, expected in [(-1, False)] + [(1, True)] * 7 + [(1, False)]:
            before = piece.cells
            self.assertEqual(piece.move(dx, 0), expected)
            if not expected:
                self.assertEqual(piece.cells, before)

    def test_drop_one_row_and_stop_at_floor(self):
        piece = Piece()
        before = piece.cells
        self.assertTrue(piece.move(0, 1))
        self.assertEqual(piece.cells, tuple((x, y + 1) for x, y in before))
        while piece.move(0, 1):
            pass
        self.assertEqual(max(y for _, y in piece.cells), 19)
        before = piece.cells
        self.assertFalse(piece.move(0, 1))
        self.assertEqual(piece.cells, before)

    def test_clockwise_rotation_points_left(self):
        piece = Piece()
        piece.move(0, 1)
        self.assertTrue(piece.rotate())
        self.assertEqual(set(piece.cells), {(4, 0), (4, 1), (4, 2), (3, 1)})


class GameTests(unittest.TestCase):
    def test_consecutive_clears_double_every_second_event_until_a_miss(self):
        game = Game(lambda: "O")
        other_player = Game(lambda: "O")

        for rows, total in [(1, 100), (2, 500), (1, 600), (1, 800), (0, 800), (1, 900)]:
            with self.subTest(rows=rows, total=total):
                game.fixed = {
                    (col, row)
                    for row in range(HEIGHT - rows, HEIGHT)
                    for col in range(WIDTH)
                    if col not in (4, 5)
                }
                self.assertTrue(game.piece.move(0, HEIGHT - 2, game.fixed))
                game.drop()
                self.assertEqual(game.score, total)

        self.assertEqual(other_player.clear_streak, 0)
        self.assertEqual(other_player.score, 0)

    def test_all_spawn_patterns(self):
        expected = {
            "I": {(3, 1), (4, 1), (5, 1), (6, 1)},
            "O": {(4, 0), (5, 0), (4, 1), (5, 1)},
            "T": {(3, 0), (4, 0), (5, 0), (4, 1)},
            "S": {(4, 0), (5, 0), (3, 1), (4, 1)},
            "Z": {(3, 0), (4, 0), (4, 1), (5, 1)},
            "J": {(3, 0), (3, 1), (4, 1), (5, 1)},
            "L": {(5, 0), (3, 1), (4, 1), (5, 1)},
        }
        for kind, cells in expected.items():
            with self.subTest(kind=kind):
                self.assertEqual(set(Game(lambda: kind).piece.cells), cells)

    def test_stack_blocks_move_and_rotation(self):
        game = Game(lambda: "T")
        game.drop()
        game.fixed.update({(2, 1), (4, 0)})
        before = game.piece.cells
        game.move(-1)
        self.assertEqual(game.piece.cells, before)
        game.rotate()
        self.assertEqual(game.piece.cells, before)

    def test_floor_blocks_i_rotation(self):
        piece = Piece("I")
        self.assertTrue(piece.move(0, 18))
        before = piece.cells
        self.assertFalse(piece.rotate())
        self.assertEqual(piece.cells, before)

    def test_single_line_clears_and_scores(self):
        game = Game(lambda: "I")
        game.fixed.update((col, 19) for col in (0, 1, 2, 7, 8, 9))
        for _ in range(19):
            game.drop()
        self.assertEqual(game.fixed, set())
        self.assertEqual(game.score, 100)
        self.assertEqual(game.piece.cells, Piece("I").cells)

    def test_play_clears_two_lines_and_ends_at_blocked_spawn(self):
        game = Game(lambda: "O")
        for offset in (0, -2, 2, 4, -4):
            landed = game.piece
            for _ in range(abs(offset)):
                game.move(1 if offset > 0 else -1)
            while game.piece is landed:
                game.drop()
        self.assertEqual(game.fixed, set())
        self.assertEqual(game.score, 200)
        for _ in range(250):
            if game.over:
                break
            game.drop()
        self.assertTrue(game.over)
        self.assertEqual(game.score, 200)
        before = set(game.fixed)
        game.drop()
        self.assertEqual(game.fixed, before)

    def test_two_lines_move_surviving_cells_down(self):
        game = Game(lambda: "O")
        game.fixed = {(col, row) for row in (18, 19) for col in range(10)}
        game.fixed.add((0, 17))
        game._clear_lines()
        self.assertEqual(game.fixed, {(0, 19)})
        self.assertEqual(game.score, 200)

class DisplayTests(unittest.TestCase):
    def test_speedup_reschedules_only_the_player_who_crosses_ten_lines(self):
        from tetris import PLAYER_KEYS, Player, frame

        game = Game(lambda: "O")
        other = Game(lambda: "T")
        game.lines_cleared = 9
        game.fixed = {
            (col, row)
            for row in (HEIGHT - 2, HEIGHT - 1)
            for col in range(WIDTH)
            if col not in (4, 5)
        }
        self.assertTrue(game.piece.move(0, HEIGHT - 2, game.fixed))
        player = Player(game, 0.5)
        second = Player(other, 0.5)
        self.assertEqual((game.level, game.drop_interval), (1, 0.5))

        player.update("s", PLAYER_KEYS[0], 0.25)
        second.update("s", PLAYER_KEYS[1], 0.25)
        self.assertEqual((game.lines_cleared, game.level, game.drop_interval), (11, 2, 0.45))
        self.assertAlmostEqual(player.deadline, 0.70)
        self.assertEqual((other.level, other.drop_interval, second.deadline), (1, 0.5, 0.5))
        self.assertIn("Level: 2", frame(game))
        self.assertIn("Lines: 11", frame(game))

    def test_drop_interval_at_later_levels_and_at_floor(self):
        game = Game(lambda: "O")
        for lines, level, interval in [(0, 1, 0.5), (19, 2, 0.45), (20, 3, 0.4),
                                        (79, 8, 0.15), (80, 9, 0.1), (120, 13, 0.1)]:
            with self.subTest(lines=lines):
                game.lines_cleared = lines
                self.assertEqual((game.level, game.drop_interval), (level, interval))
    def test_combo_and_speedup_survive_pause_in_the_game_loop(self):
        from unittest.mock import patch

        import tetris

        game = Game(lambda: "O")
        game.lines_cleared = 9
        game.clear_streak = 1
        game.fixed = {
            (col, row)
            for row in (HEIGHT - 2, HEIGHT - 1)
            for col in range(WIDTH)
            if col not in (4, 5)
        }
        self.assertTrue(game.piece.move(0, HEIGHT - 2, game.fixed))
        queued_cells = game.next_piece.cells
        keys = iter(("1", "s", "p", "s", "p", "", "", "q"))
        snapshots = []

        def next_key(_):
            snapshots.append(game.piece.cells)
            return next(keys)

        with patch.object(tetris, "Game", return_value=game), patch.object(
            tetris.os, "get_terminal_size", return_value=(40, 28)
        ), patch.object(tetris, "monotonic", side_effect=[0, 0.25, 0.375, 2, 5.375, 5.69, 5.71]), patch.object(
            tetris, "read_key", side_effect=next_key
        ), patch.object(tetris, "sleep"), patch.object(tetris, "redraw"):
            tetris.run(None)

        self.assertEqual((game.score, game.lines_cleared, game.level), (400, 11, 2))
        self.assertEqual(snapshots[2:7], [queued_cells] * 5)
        self.assertEqual(snapshots[-1], tuple((x, y + 1) for x, y in queued_cells))

    def test_pause_preserves_both_drop_deadlines_across_resize(self):
        from unittest.mock import patch

        import tetris

        games = [Game(lambda: "O"), Game(lambda: "T")]
        start = [game.piece.cells for game in games]
        wide = (tetris.DUAL_MIN_COLUMNS, tetris.MIN_ROWS)
        sizes = [wide, wide, (40, 28), wide, wide, wide, wide, wide, wide]
        keys = ["2", "p", "s", "down", "left", "p", "", "", "q"]
        times = [0, 0.25, 1, 2, 3, 5.25, 5.375, 5.5]
        snapshots = []

        def next_key(_):
            snapshots.append([game.piece.cells for game in games])
            return keys[len(snapshots) - 1]

        with patch.object(tetris, "Game", side_effect=games), patch.object(
            tetris.os, "get_terminal_size", side_effect=sizes
        ), patch.object(tetris, "monotonic", side_effect=times), patch.object(
            tetris, "read_key", side_effect=next_key
        ), patch.object(tetris, "sleep"), patch.object(tetris, "redraw") as redraw:
            tetris.run(None)

        self.assertTrue(all(cells == start for cells in snapshots[:-1]))
        self.assertEqual(snapshots[-1], [tuple((x, y + 1) for x, y in cells) for cells in start])
        self.assertIn("Paused. P resume", redraw.call_args_list[3].args[0])
        self.assertIn("Time: 00:00:00", redraw.call_args.args[0])

    def test_pause_preserves_drop_deadline_across_resize(self):
        from unittest.mock import patch

        import tetris

        game = Game(lambda: "O")
        start = game.piece.cells
        keys = ["1", "p", "s", "a", "w", "p", "", "", "q"]
        times = [0, 0.25, 1, 2, 3, 5.25, 5.375, 5.5]
        sizes = [(40, 28)] * len(keys)
        sizes[2] = (39, 28)
        snapshots = []

        def next_key(_):
            snapshots.append(game.piece.cells)
            return keys[len(snapshots) - 1]

        with patch.object(tetris, "Game", return_value=game), patch.object(
            tetris.os, "get_terminal_size", side_effect=sizes
        ), patch.object(tetris, "monotonic", side_effect=times), patch.object(
            tetris, "read_key", side_effect=next_key
        ), patch.object(tetris, "sleep"), patch.object(tetris, "redraw") as redraw:
            tetris.run(None)

        self.assertTrue(all(cells == start for cells in snapshots[:-1]))
        self.assertEqual(snapshots[-1], tuple((x, y + 1) for x, y in start))
        self.assertIn("Paused. P resume", redraw.call_args_list[3].args[0])
        self.assertIn("Time: 00:00:00", redraw.call_args.args[0])

    def test_next_piece_preview_matches_next_spawn(self):
        from tetris import frame

        game = Game(iter(("T", "I", "O")).__next__)
        self.assertEqual(game.piece.kind, "T")
        rows = frame(game).splitlines()
        self.assertEqual(rows[1][24:], "Next:")
        self.assertEqual(rows[2][24:], "[][][][]")
        for _ in range(19):
            game.drop()
        self.assertEqual(game.piece.kind, "I")
        display = frame(game, 3661)
        self.assertEqual([line[24:] for line in display.splitlines()[2:4]], ["[][]", "[][]"])
        self.assertIn("Time: 01:01:01", display)
        self.assertLessEqual(max(map(len, display.splitlines())), 40)
        self.assertLessEqual(len(display.splitlines()), 28)

    def test_timer_excludes_small_window_and_freezes_at_game_over(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch

        import tetris

        game = Game(lambda: "O")
        game.fixed.add((4, 2))
        real_frame = tetris.frame
        frames = []

        def capture_frame(game, elapsed):
            result = real_frame(game, elapsed)
            frames.append(result)
            return result

        sizes = [(40, 28), (39, 28), (39, 28)] + [(40, 28)] * 4
        with patch.object(tetris, "Game", return_value=game), patch.object(
            tetris.os, "get_terminal_size", side_effect=sizes
        ), patch.object(tetris, "monotonic", side_effect=[0, 2, 4, 5, 6, 10]), patch.object(
            tetris, "read_key", side_effect=["1", "", "s", "", "s", "", "q"]
        ), patch.object(tetris, "sleep"), patch.object(
            tetris, "frame", side_effect=capture_frame
        ), redirect_stdout(StringIO()):
            tetris.run(None)

        self.assertIn("Time: 00:00:00", frames[0])
        self.assertIn("Time: 00:00:02", frames[1])
        self.assertIn("Time: 00:00:03", frames[2])
        self.assertIn("State: Game Over", frames[2])
        self.assertEqual(frames[2].splitlines()[2][24:], "-")
        self.assertEqual(frames[2], frames[3])

    def test_each_preview_becomes_the_same_piece(self):
        from tetris import frame

        for kind in "IOTSZJL":
            with self.subTest(kind=kind):
                game = Game(iter(("T", kind, "O")).__next__)
                queued = game.next_piece
                lines = frame(game).splitlines()[2:4]
                actual = {
                    (x, y) for y, line in enumerate(lines)
                    for x in range(4) if line[24 + 2*x:26 + 2*x] == "[]"
                }
                left = min(x for x, _ in queued.cells)
                top = min(y for _, y in queued.cells)
                self.assertEqual(actual, {(x-left, y-top) for x, y in queued.cells})
                for _ in range(19):
                    game.drop()
                self.assertIs(game.piece, queued)

    def test_redraw_clears_old_preview_cells_on_each_row(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from tetris import redraw

        output = StringIO()
        with redirect_stdout(output):
            redraw("board  [][]\nboard\nboard  Time")
        self.assertEqual(output.getvalue(), "\x1b[Hboard  [][]\x1b[K\nboard\x1b[K\nboard  Time\x1b[J")

    def test_restart_only_after_game_over_resets_session(self):
        from unittest.mock import patch

        import tetris

        old_game = Game(lambda: "O")
        old_game.fixed.add((4, 2))
        old_game.score = 300
        new_game = Game(lambda: "I")

        with patch.object(tetris, "Game", side_effect=[old_game, new_game]) as factory, patch.object(
            tetris.os, "get_terminal_size", return_value=(40, 28)
        ), patch.object(tetris, "monotonic", side_effect=[0, 0.1, 2, 3, 3.4]), patch.object(
            tetris, "read_key", side_effect=["1", "r", "s", "r", "", "q"]
        ), patch.object(tetris, "sleep"), patch.object(tetris, "redraw") as redraw:
            tetris.run(None)

        self.assertEqual(factory.call_count, 2)
        self.assertIn("R restart", redraw.call_args_list[1].args[0])
        restarted = redraw.call_args_list[2].args[0]
        self.assertIn("State: Playing", restarted)
        self.assertIn("Score: 0", restarted)
        self.assertIn("Time: 00:00:00", restarted)
        self.assertEqual(new_game.fixed, set())
        self.assertEqual(new_game.piece.cells, Piece("I").cells)

    def test_mode_selection_and_independent_game_over(self):
        from unittest.mock import patch

        import tetris

        first_single, first, second, last_single = [Game(lambda: "O") for _ in range(4)]
        for game in (first_single, first, second):
            game.fixed.add((4, 2))
        keys = ["", "1", "s", "2", "s", "right", "left", "up", "1", "down", "1", "q"]
        with patch.object(tetris, "Game", side_effect=[first_single, first, second, last_single]), patch.object(
            tetris.os, "get_terminal_size", return_value=(tetris.DUAL_MIN_COLUMNS, 28)
        ), patch.object(tetris, "monotonic", side_effect=[i / 10 for i in range(len(keys) - 1)]), patch.object(
            tetris, "read_key", side_effect=keys
        ), patch.object(tetris, "sleep"), patch.object(
            tetris, "redraw"
        ) as redraw, patch.object(second, "move", wraps=second.move) as move, patch.object(
            second, "rotate", wraps=second.rotate
        ) as rotate:
            tetris.run(None)

        displayed = [call.args[0] for call in redraw.call_args_list]
        self.assertEqual(displayed[0], tetris.PLAYER_MODE_PROMPT)
        dual = next(screen for screen in displayed if "Player 2" in screen)
        self.assertIn("Player 1", dual)
        self.assertIn("Left/Right move  Down drop  Up rotate", dual)
        self.assertLess(max(map(len, dual.splitlines())), tetris.DUAL_MIN_COLUMNS)
        self.assertLessEqual(len(dual.splitlines()), tetris.MIN_ROWS)
        self.assertTrue(any("State: Game Over   " in screen and "State: Playing" in screen
                            for screen in displayed if "Player 2" in screen))
        self.assertTrue(any(screen.count("State: Game Over") == 2 and tetris.PLAYER_MODE_PROMPT in screen
                            for screen in displayed))
        self.assertEqual([call.args for call in move.call_args_list], [(1,), (-1,)])
        rotate.assert_called_once_with()
        self.assertTrue(first.over)
        self.assertTrue(second.over)
        self.assertIn("State: Playing", displayed[-1])
        self.assertNotIn("Player 2", displayed[-1])

    def test_windows_arrow_keys_decode_without_consuming_following_keys(self):
        from unittest.mock import Mock

        from tetris import read_key

        console = Mock()
        console.kbhit.return_value = True
        console.getwch.side_effect = ["\xe0", "K", "\xe0", "M", "\xe0", "H", "\xe0", "P",
                                     "\x00", "K", "\x00", ";", "A", "K"]
        self.assertEqual(
            [read_key(console) for _ in range(8)],
            ["left", "right", "up", "down", "left", "", "a", "k"],
        )

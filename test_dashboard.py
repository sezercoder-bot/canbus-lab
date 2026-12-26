from contextlib import redirect_stdout
from io import StringIO
import struct
import subprocess
import sys
import unittest

from dashboard import decode, discontinuities, render


class FrameTests(unittest.TestCase):
    def test_layout_and_rollover(self):
        rows = list(decode(StringIO("ms,id,data\n0,321,84033011480000ff\n100,321,000020032a000000\n")))
        self.assertEqual(rows[0], (0, 90, 4400, 72, 255))
        self.assertEqual(discontinuities(rows), [])

    def test_min_max_boundaries_and_reserved_bytes(self):
        csv_text = (
            "ms,id,data\n"
            "0,321,0000000000abcd00\n"
            "50,321,ffffffffffffff01\n"
        )
        rows = list(decode(StringIO(csv_text)))
        self.assertEqual(rows[0], (0, 0.0, 0, 0, 0))
        self.assertEqual(rows[1], (50, 6553.5, 65535, 255, 1))
        self.assertEqual(discontinuities(rows), [])

    def test_discontinuity_marks_time_of_next_frame(self):
        rows = [(i * 100, 0, 0, 0, x) for i, x in enumerate([0, 1, 3, 3, 4])]
        self.assertEqual(discontinuities(rows), [200, 300])

    def test_discontinuity_edge_cases(self):
        self.assertEqual(discontinuities([]), [])
        self.assertEqual(discontinuities([(0, 0.0, 0, 0, 255)]), [])
        continuous_wrap = [(i * 10, 0.0, 0, 0, c) for i, c in enumerate([254, 255, 0, 1])]
        self.assertEqual(discontinuities(continuous_wrap), [])
        missed_on_wrap = [(0, 0.0, 0, 0, 255), (100, 0.0, 0, 0, 1)]
        self.assertEqual(discontinuities(missed_on_wrap), [100])
        backward_jump = [(0, 0.0, 0, 0, 10), (100, 0.0, 0, 0, 9), (200, 0.0, 0, 0, 9)]
        self.assertEqual(discontinuities(backward_jump), [100, 200])

    def test_duplicate_time_is_invalid(self):
        with self.assertRaises(ValueError):
            list(decode(StringIO("ms,id,data\n1,321,0000000000000000\n" +
                                 "1,321,0000000000000001\n")))

    def test_rejects_malformed_timestamps_ids_and_columns(self):
        bad_inputs = [
            "ms,id,data\n-1,321,0000000000000000\n",
            "ms,id,data\n200,321,0000000000000000\n100,321,0000000000000001\n",
            "ms,id,data\n0,322,0000000000000000\n",
            "ms,id,data\n0,0x321,0000000000000000\n",
            "ms,id,data\n0,,0000000000000000\n",
            "ms,id,data\n0,321,0000000000000000,extra\n",
            "ms,id,data\nabc,321,0000000000000000\n",
            "ms,id,data\n0,321,zzzzzzzzzzzzzzzz\n",
        ]
        for text in bad_inputs:
            with self.subTest(text=text), self.assertRaises(ValueError):
                list(decode(StringIO(text)))

    def test_rejects_wrong_payload_length_and_missing_fields(self):
        with self.assertRaises(struct.error):
            list(decode(StringIO("ms,id,data\n0,321,00112233445566\n")))
        with self.assertRaises(struct.error):
            list(decode(StringIO("ms,id,data\n0,321,001122334455667788\n")))
        with self.assertRaises((TypeError, ValueError)):
            list(decode(StringIO("ms,id,data\n0,321\n")))
        with self.assertRaises(KeyError):
            list(decode(StringIO("time,id,data\n0,321,0000000000000000\n")))

    def test_render_requires_at_least_two_frames(self):
        with self.assertRaises(ValueError):
            render([])
        with self.assertRaises(ValueError):
            render([(0, 0.0, 0, 0, 0)])

    def test_render_handles_zero_signals_and_gap_summary(self):
        zero_rows = [(0, 0.0, 0, 0, 0), (1000, 0.0, 0, 0, 1)]
        buf = StringIO()
        with redirect_stdout(buf):
            render(zero_rows)
        html = buf.getvalue()
        self.assertIn("2 kare / frames · 1 s", html)
        self.assertIn("Counter discontinuities · 0</p>", html)
        self.assertIn("Max 0 km/h", html)

        gap_rows = [(0, 10.0, 1200, 45, 0), (500, 20.0, 1500, 46, 2)]
        buf = StringIO()
        with redirect_stdout(buf):
            render(gap_rows)
        gap_html = buf.getvalue()
        self.assertIn("Counter discontinuities · 1 · İlk / First 500 ms", gap_html)

    def test_cli_valid_and_invalid_streams(self):
        valid = "ms,id,data\n0,321,000020032a000000\n100,321,640040062b000001\n"
        ok = subprocess.run(
            [sys.executable, "dashboard.py"],
            input=valid,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(ok.returncode, 0)
        self.assertIn("<!doctype html>", ok.stdout)
        self.assertIn("</svg></body></html>", ok.stdout)

        for bad in [
            "ms,id,data\n",
            "ms,id,data\n0,321,0000000000000000\n",
            "ms,id,data\n0,999,0000000000000000\n100,999,0000000000000001\n",
            "ms,id,data\n0,321,deadbeef\n100,321,deadbeef\n",
        ]:
            with self.subTest(bad=bad):
                res = subprocess.run(
                    [sys.executable, "dashboard.py"],
                    input=bad,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertNotEqual(res.returncode, 0)
                self.assertIn("Invalid lab CSV:", res.stderr)


if __name__ == "__main__":
    unittest.main()

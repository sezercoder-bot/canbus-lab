from io import StringIO
import unittest

from dashboard import decode, discontinuities


class FrameTests(unittest.TestCase):
    def test_layout_and_rollover(self):
        rows = list(decode(StringIO("ms,id,data\n0,321,84033011480000ff\n100,321,000020032a000000\n")))
        self.assertEqual(rows[0], (0, 90, 4400, 72, 255))
        self.assertEqual(discontinuities(rows), [])

    def test_discontinuity_marks_time_of_next_frame(self):
        rows = [(i * 100, 0, 0, 0, x) for i, x in enumerate([0, 1, 3, 3, 4])]
        self.assertEqual(discontinuities(rows), [200, 300])

    def test_duplicate_time_is_invalid(self):
        with self.assertRaises(ValueError):
            list(decode(StringIO("ms,id,data\n1,321,0000000000000000\n" +
                                 "1,321,0000000000000001\n")))

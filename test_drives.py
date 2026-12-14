from pathlib import Path
import subprocess
import unittest

from dashboard import decode, discontinuities


def frames(mode):
    data = subprocess.check_output(["./simulate", mode], text=True)
    return list(decode(data.splitlines()))


@unittest.skipUnless(Path("simulate").is_file(), "Build simulate first")
class Scenarios(unittest.TestCase):
    def test_gaps(self):
        rows = frames("gaps")
        self.assertEqual(discontinuities(rows), [13000, 44000])
        self.assertEqual(len(rows), 561)

    def test_cruise(self):
        rows = frames("cruise")
        self.assertEqual(discontinuities(rows), [])
        self.assertEqual(rows[256][-1], 0)
        self.assertTrue(all(79 <= r[1] <= 87 for r in rows[80:521]))

    def test_city(self):
        rows = frames("city")
        self.assertEqual(max(r[1] for r in rows), 48)
        self.assertTrue(all(rows[i][1] == 0 for i in range(120, 150)))
        self.assertEqual(len(frames("classic")), 121)

from pathlib import Path
import subprocess
import unittest

from dashboard import decode, discontinuities


def frames(mode=None):
    cmd = ["./simulate"] if mode is None else ["./simulate", mode]
    data = subprocess.check_output(cmd, text=True)
    return list(decode(data.splitlines()))


@unittest.skipUnless(Path("simulate").is_file(), "Build simulate first")
class Scenarios(unittest.TestCase):
    def test_default_matches_classic(self):
        default_csv = subprocess.check_output(["./simulate"], text=True)
        classic_csv = subprocess.check_output(["./simulate", "classic"], text=True)
        self.assertEqual(default_csv, classic_csv)
        rows = list(decode(default_csv.splitlines()))
        self.assertEqual(len(rows), 121)
        self.assertEqual(rows[0][0], 0)
        self.assertEqual(rows[-1][0], 12000)
        self.assertEqual(discontinuities(rows), [])

    def test_cli_rejects_unknown_mode_and_extra_args(self):
        for args in [["./simulate", "unknown"], ["./simulate", "classic", "extra"]]:
            with self.subTest(args=args):
                res = subprocess.run(args, text=True, capture_output=True, check=False)
                self.assertEqual(res.returncode, 2)
                self.assertIn("Usage: simulate", res.stderr)

    def test_gaps(self):
        rows = frames("gaps")
        self.assertEqual(discontinuities(rows), [13000, 44000])
        self.assertEqual(len(rows), 561)
        self.assertEqual(rows[0][0], 0)
        self.assertEqual(rows[-1][0], 60000)
        wrap_indices = [i for i in range(1, len(rows)) if rows[i - 1][4] == 255 and rows[i][4] == 0]
        self.assertEqual(len(wrap_indices), 2)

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


if __name__ == "__main__":
    unittest.main()

import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "assets", "gen"))
import animpose as ap


class AnimPoseTest(unittest.TestCase):
    def test_validate(self):
        self.assertEqual(ap.validate(["a", "b"], [(0, 0, 0)] * 6, 3, 30.0, [], [], []), 0)
        self.assertEqual(ap.validate(["a", "b"], [(0, 0, 0)] * 5, 3, 30.0, [], [], []), 1)
        self.assertEqual(ap.validate(["a"], [(0, 0, 0)], 1, 0.0, [], [], []), 0)       # a still pose needs no rate
        self.assertEqual(ap.validate(["a"], [(0, 0, 0)] * 2, 2, 0.0, [], [], []), 2)
        n = ap.MAX_FRAMES(30.0) + 1
        self.assertEqual(ap.validate(["a"], [(0, 0, 0)] * n, n, 30.0, [], [], []), 3)
        self.assertEqual(ap.validate(["a"], [(0, 0, 0)] * 3, 3, 30.0, [(0, 0, 0)] * 2, [], []), 4)
        self.assertEqual(ap.validate(["a"], [(0, 0, 0)] * 3, 3, 30.0, [(0, 0, 0)] * 3, [1.0] * 3, [(0, 0, 0)] * 3), 0)

    def test_frame_pos_loop(self):
        self.assertEqual(ap.frame_pos(0.0, 4, 2.0, True), (0, 1, 0.0))
        i, j, a = ap.frame_pos(1.75, 4, 2.0, True)        # p = 3.5: between the last and the first frame
        self.assertEqual((i, j), (3, 0)); self.assertAlmostEqual(a, 0.5)
        i, j, a = ap.frame_pos(2.25, 4, 2.0, True)        # p = 4.5 -> 0.5
        self.assertEqual((i, j), (0, 1)); self.assertAlmostEqual(a, 0.5)

    def test_frame_pos_once(self):
        self.assertEqual(ap.frame_pos(10.0, 4, 2.0, False), (3, 3, 0.0))

    def test_columns(self):
        self.assertEqual(ap.columns(["pelvis", "spine_01", "head"], ["HEAD", "pelvis", "tail"]), [1, -1, 0])

    def test_sample_shortest_path(self):
        rot = [(0, 170, 0), (0, -170, 0)]                 # one bone, two frames
        p, y, r = ap.sample(rot, 1, 0, 0, 1, 0.5)
        self.assertAlmostEqual(abs(y), 180.0)             # through 180, not through 0


if __name__ == "__main__":
    unittest.main()

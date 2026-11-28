import unittest
import tempfile
from pathlib import Path
import honeycomb as h

class FoundationTests(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(h.passport("DRONE")["agent_id"], "demo-drone")
    def test_escape(self):
        with self.assertRaises(ValueError):
            h.inside("DRONE", "../README.md")
    def test_probe(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertTrue(h.probe(d)["readback"])
            self.assertEqual(list(Path(d).iterdir()), [])
    def test_digest(self):
        state = {"step":1}
        r = {"state":state,"sha256":h.checkpoint_digest(state)}
        self.assertTrue(h.verify_checkpoint(r))
        state["step"]=2
        self.assertFalse(h.verify_checkpoint(r))
    def test_search(self):
        self.assertEqual(h.search("DRONE","nonexistent"),[])
    def test_query(self):
        with self.assertRaises(ValueError):
            h.search("DRONE","")

if __name__ == "__main__":
    unittest.main()

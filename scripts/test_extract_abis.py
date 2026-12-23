"""Test the build artifact extractor with disposable synthetic fixtures."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("extract_abis.py")


class ExtractTests(unittest.TestCase):
    def test_missing_artifact_cannot_publish_partial_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "scripts").mkdir()
            script = root / "scripts" / SCRIPT.name
            shutil.copyfile(SCRIPT, script)
            out = root / "packages/sdk/src/abi"
            out.mkdir(parents=True)
            old = out / "index.ts"
            old.write_text("prior outputs")
            for name in ("LancechainEscrow", "LancechainReputation"):
                p = root / "packages/contracts/out" / (name + ".sol") / (name + ".json")
                p.parent.mkdir(parents=True)
                p.write_text(json.dumps({"abi": [], "bytecode": {"object": "0x00"}, "deployedBytecode": {"object": "0x00"}}))
            result = subprocess.run([sys.executable, script], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertEqual(old.read_text(), "prior outputs")
            self.assertEqual(sorted(x.name for x in out.iterdir()), ["index.ts"])
            name = "MockERC20"
            p = root / "packages/contracts/out" / (name + ".sol") / (name + ".json")
            p.parent.mkdir(parents=True)
            p.write_text(json.dumps({"abi": [], "bytecode": {"object": "0x00"}, "deployedBytecode": {"object": "0x00"}}))
            result = subprocess.run([sys.executable, script], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(list(out.glob("*Abi.ts"))), 3)
            self.assertIn("MockERC20Abi.js", old.read_text())


if __name__ == "__main__":
    unittest.main()

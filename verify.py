"""Verify the compact surface maps and optionally the complete generated JSON."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
INPUT_HASH = "da31d64dd5bcf857a5419fc85089cd7b71573c78710134399dc841876cdd5faa"
OUTPUT_HASH = "26ff3652b8b2c2198d967cdb5f9a230c68560514e9531a3e05ff5061c7b68b25"


def run(*args):
    subprocess.run([sys.executable, "-B", *args], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true",
                        help="also generate and verify all explicit frames (several GB of RAM)")
    options = parser.parse_args()
    if sha256((ROOT / "six_words.json").read_bytes()).hexdigest() != INPUT_HASH:
        raise ValueError("Unexpected six_words.json checksum")
    run("compact_check.py")
    if options.full:
        from check import verify
        with TemporaryDirectory() as work:
            out = Path(work) / "surface.json"
            run("make_six.py", str(out))
            if sha256(out.read_bytes()).hexdigest() != OUTPUT_HASH:
                raise ValueError("Unexpected expanded certificate checksum")
            report = verify(json.loads(out.read_bytes()), 6)
            if report != dict(cells=364498, edges_joined=603532, boxes=6, partial=False):
                raise ValueError("Unexpected surface counts")
            print("Independent 3D face check:", report)
    print("PASS: one disk, six distinct cuboids, 2,186,988 unit-square placements.")


if __name__ == "__main__":
    main()

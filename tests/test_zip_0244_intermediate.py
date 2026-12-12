"""Recombine ZIP 244 nodes and compare with the published v5 answers."""

from hashlib import blake2b
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
VECTORS = ROOT / "test-vectors" / "json"
MODES = {
    "shielded": "shielded", "0x01": "all", "0x02": "none", "0x03": "single",
    "0x81": "all_anyone", "0x82": "none_anyone", "0x83": "single_anyone",
}


def digest(person, *parts):
    return blake2b(b"".join(parts), person=person, digest_size=32).digest()


class Zip244IntermediateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The curve modules need assertions even when unittest runs under -O.
        cls.generated = json.loads(subprocess.check_output(
            [sys.executable, "-m", "zcash_test_vectors.zip_0244_intermediate", "-t", "json"],
            cwd=ROOT,
        ))
        cls.nodes = {}
        for txid, name, value in cls.generated[2:]:
            cls.nodes.setdefault(txid, {})[name] = bytes.fromhex(value)
        original = json.loads((VECTORS / "zip_0244.json").read_text())
        cls.examples = [dict(zip(original[1][0].split(", "), row)) for row in original[2:]]

    def test_generated_nodes(self):
        self.assertEqual(self.generated, json.loads((VECTORS / "zip_0244_intermediate.json").read_text()))
        self.assertEqual(set(self.nodes), {row["txid"] for row in self.examples})
        self.assertEqual(sum(map(len, self.nodes.values())), len(self.generated) - 2)

    def test_transaction_and_authorization(self):
        for row in self.examples:
            n = self.nodes[row["txid"]]
            header = bytes.fromhex(row["tx"])[:20]
            branch = header[8:12]
            self.assertEqual(n["T.1"], digest(b"ZTxIdHeadersHash", header))
            for parent, personal, children in [
                ("T.2", b"ZTxIdTranspaHash", ["T.2a", "T.2b", "T.2c"]),
                ("T.3a", b"ZTxIdSSpendsHash", ["T.3a.i", "T.3a.ii"]),
                ("T.3b", b"ZTxIdSOutputHash", ["T.3b.i", "T.3b.ii", "T.3b.iii"]),
            ]:
                if parent in n:
                    parts = [n[k] for k in children] if children[0] in n else []
                    self.assertEqual(n[parent], digest(personal, *parts))
            txid = digest(b"ZcashTxHash_" + branch, n["T.1"], n["T.2"], n["T.3"], n["T.4"])
            auth = digest(b"ZTxAuthHash_" + branch, n["A.1"], n["A.2"], n["A.3"])
            self.assertEqual(txid.hex(), row["txid"])
            self.assertEqual(auth.hex(), row["auth_digest"])

    def test_signature_modes(self):
        for row in self.examples:
            n = self.nodes[row["txid"]]
            branch = bytes.fromhex(row["tx"])[8:12]
            for mode, suffix in MODES.items():
                expected = row["sighash_" + suffix]
                label = mode + ".S.2"
                if expected is None:
                    self.assertNotIn(label, n)
                    continue
                if row["transparent_input"] is None:
                    self.assertEqual(n[label], n["T.2"])
                    self.assertNotIn(label + "b", n)
                else:
                    flag = 1 if mode == "shielded" else int(mode, 16)
                    children = [n[label + k] for k in "bcdefg"]
                    self.assertEqual(n[label], digest(b"ZTxIdTranspaHash", bytes([flag]), *children))
                sig = digest(b"ZcashTxHash_" + branch, n["T.1"], n[label], n["T.3"], n["T.4"])
                self.assertEqual(sig.hex(), expected)

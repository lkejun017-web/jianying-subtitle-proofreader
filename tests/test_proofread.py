"""Exercise the offline commands against synthetic captions."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import proofread


SRT = ("007\r\n00:00:01,100 --> 00:00:02,500 X1:30 X2:80\r\n"
       "<i>Helo</i>\r\n世界\r\n \t\r\n"
       "012\r\n00:00:02,500 --> 00:00:04,000\r\nGoodbye!\r\n\r\n").encode("utf-8-sig")
FIX = {"row": 1, "before": "<i>Helo</i>\n世界", "after": "<i>Hello</i>\n世界"}


class ProofreadTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.root / "in.srt"
        self.source.write_bytes(SRT)
        self.edits = self.write_json("edits.json", [FIX])
        self.output = self.root / "out.srt"

    def write_json(self, name, data):
        path = self.root / name
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def cli(self, *args, reject=False):
        stdout, stderr = StringIO(), StringIO()
        argv = ["proofread.py", *map(str, args)]
        with patch.object(sys, "argv", argv), redirect_stdout(stdout), redirect_stderr(stderr):
            if reject:
                with self.assertRaises(SystemExit) as error:
                    proofread.main()
                self.assertEqual(error.exception.code, 2)
                self.assertTrue(stderr.getvalue().strip())
                return
            proofread.main()
        return json.loads(stdout.getvalue())

    def test_srt_preserves_every_unedited_byte(self):
        self.cli("apply", self.source, self.edits, self.output)
        self.assertEqual(self.source.read_bytes(), SRT)
        self.assertEqual(self.output.read_bytes(), SRT.replace(b"Helo", b"Hello"))
        result = self.cli("verify", self.source, self.edits, self.output)
        self.assertEqual(result["verified_rows"], 2)
        self.assertEqual(result["timing"], "matched")

    def test_chinese_omission_between_repeated_cues(self):
        source = self.write_json("in.json", ["欢迎", "回来", "欢迎", "回来"])
        reference = self.root / "script.txt"
        reference.write_text("欢迎回来，\n欢迎再回来。", encoding="utf-8")
        diff, = self.cli("review", source, reference)["differences"]
        self.assertEqual(diff["rows"], [3, 4])
        self.assertEqual((diff["caption_span"], diff["manuscript_span"]), ("", "再"))
        edits = self.write_json("fix.json", [{"row": 4, "before": "回来", "after": "再回来"}])
        output = self.root / "out.json"
        self.cli("apply", source, edits, output)
        self.assertEqual(json.loads(output.read_bytes()), ["欢迎", "回来", "欢迎", "再回来"])
        self.assertEqual(self.cli("verify", source, edits, output)["timing"], "not_checked")
        self.assertEqual(self.cli("review", output, reference)["differences"], [])

    def test_rejects_invalid_or_unsafe_edits_before_writing(self):
        invalid = [[dict(FIX, row=row)] for row in (3, True, "1")]
        invalid += [[{"row": 0, "before": "Goodbye!", "after": "Bye!"}],
                    [FIX, dict(FIX, before=FIX["after"])], [dict(FIX, before="stale")], [{}],
                    [dict(FIX, after="Hello\n世界")], [dict(FIX, after="<i>Hello</i> 世界")],
                    [dict(FIX, after="<i>Hello</i>\n-->")], [dict(FIX, after="")]]
        for edits in invalid:
            with self.subTest(edits=edits):
                self.write_json("edits.json", edits)
                self.cli("apply", self.source, self.edits, self.output, reject=True)
                self.assertFalse(self.output.exists())

    def test_verify_rejects_unapplied_edits_or_changed_timing(self):
        self.cli("verify", self.source, self.edits, self.source, reject=True)
        self.output.write_bytes(SRT.replace(b"Helo", b"Hello").replace(b"04,000", b"04,001"))
        self.cli("verify", self.source, self.edits, self.output, reject=True)

    def test_rejects_wrong_formats(self):
        reference = self.root / "reference.txt"
        reference.write_text("hello", encoding="utf-8")
        for name, data in (("in.vtt", SRT), ("bad.srt", SRT.replace(b" --> ", b" -> ")),
                           ("bad.json", b'[{"text": "hello"}]')):
            with self.subTest(name=name):
                path = self.root / name
                path.write_bytes(data)
                self.cli("review", path, reference, reject=True)
        converted = self.root / "out.json"
        self.cli("apply", self.source, self.edits, converted, reject=True)
        self.assertFalse(converted.exists())

    def test_never_overwrites_source_or_existing_output(self):
        self.output.write_bytes(b"keep")
        for path in (self.source, self.output):
            self.cli("apply", self.source, self.edits, path, reject=True)
        self.assertEqual(self.source.read_bytes(), SRT)
        self.assertEqual(self.output.read_bytes(), b"keep")

    def test_final_spaces_with_or_without_newline(self):
        for i, ending in enumerate((b"", b"\r\n", b"\r\n \t\r\n")):
            self.source.write_bytes(SRT.rstrip() + ending)
            self.write_json("edits.json", [{"row": 2, "before": "Goodbye!", "after": "Bye! "}])
            out = self.root / f"out{i}.srt"
            self.cli("apply", self.source, self.edits, out)
            self.assertTrue(out.read_bytes().endswith(b"Bye! " + ending))
            self.cli("verify", self.source, self.edits, out)

    def test_numbers_are_reviewed_not_rewritten(self):
        source = self.write_json("captions.json", ["The rate is 1.5", "per year."])
        ref = self.root / "ref.txt"
        ref.write_text("The rate is 15 per year.", encoding="utf-8")
        diff, = self.cli("review", source, ref)["differences"]
        self.assertEqual(diff["caption_span"], ".")
        self.assertEqual(diff["rows"], [1, 1])

import codecs
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile, ZIP_DEFLATED

from scripts.manuscript import load_manuscript


class ManuscriptTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def docx(self, xml, member="word/document.xml"):
        path = self.folder / "稿件.docx"
        with ZipFile(path, "w", ZIP_DEFLATED) as archive:
            archive.writestr(member, xml)
        return path

    def test_runs_revisions_and_tables(self):
        path = self.docx("""
        <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
          <w:body>
            <w:p><w:r><w:t>片头</w:t></w:r>
              <w:del><w:r><w:delText>old</w:delText><w:tab/><w:t>deleted</w:t></w:r></w:del>
              <w:ins><w:r><w:t>字幕</w:t><w:br/><w:t>Hello </w:t></w:r></w:ins>
              <w:r><w:t>world</w:t></w:r>
            </w:p>
            <w:tbl><w:tr>
              <w:tc><w:p><w:r><w:t>甲</w:t></w:r></w:p></w:tc>
              <w:tc><w:p><w:r><w:t>乙</w:t><w:tab/><w:t>丙</w:t></w:r></w:p></w:tc>
            </w:tr></w:tbl>
            <w:moveFrom><w:p><w:r><w:t>before</w:t></w:r></w:p></w:moveFrom>
            <w:moveTo><w:p><w:r><w:t>after</w:t></w:r></w:p></w:moveTo>
          </w:body>
        </w:document>""")
        self.assertEqual(load_manuscript(path), "片头字幕\nHello world\n甲\n乙\t丙\nafter")

    def test_text_encodings(self):
        for encoding, prefix in (("utf-8", b""), ("utf-8", codecs.BOM_UTF8),
                                 ("utf-16-le", codecs.BOM_UTF16_LE),
                                 ("utf-16-be", codecs.BOM_UTF16_BE)):
            with self.subTest(encoding=encoding, prefix=prefix):
                path = self.folder / "script.MD"
                path.write_bytes(prefix + "# 开场\r\n\r\nHello!\r".encode(encoding))
                self.assertEqual(load_manuscript(str(path)), "# 开场\n\nHello!")

    def test_invalid_files(self):
        for name, data in (("a.txt", b"  \n"), ("a.md", b"\xff"),
                           ("a.txt", b"a\x00b"), ("a.pdf", b"%PDF"),
                           ("a.docx", b"corrupt"), ("a.txt", b"a" * (4194304 + 1))):
            with self.subTest(name=name):
                path = self.folder / name
                path.write_bytes(data)
                with self.assertRaises(ValueError):
                    load_manuscript(path)

    def test_invalid_docx(self):
        for xml in ("<broken>", "<doc/>",
                    '<document xmlns="http://purl.oclc.org/ooxml/wordprocessingml/main">'
                    '<body><p/></body></document>'):
            with self.subTest(xml=xml), self.assertRaises(ValueError):
                load_manuscript(self.docx(xml))
        with self.assertRaisesRegex(ValueError, "word/document.xml"):
            load_manuscript(self.docx("missing", "other.xml"))
        with self.assertRaisesRegex(ValueError, "8 MiB"):
            load_manuscript(self.docx(b" " * (8 * 1024 * 1024 + 1)))

    def test_strict_docx_and_doctype(self):
        xml = ('<document xmlns="http://purl.oclc.org/ooxml/wordprocessingml/main">'
               '<body><p><r><t>终稿</t></r></p></body></document>')
        self.assertEqual(load_manuscript(self.docx(xml)), "终稿")
        with self.assertRaisesRegex(ValueError, "DOCTYPE"):
            load_manuscript(self.docx(("<!DOCTYPE document>" + xml).encode("utf-16")))

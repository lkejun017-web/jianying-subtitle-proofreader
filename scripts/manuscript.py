"""Read local proofreading references without launching Word or extracting a ZIP."""

import codecs
from pathlib import Path
from xml.etree import ElementTree as ET
import zipfile
import zlib


_MAX_TEXT = 4 * 1024 * 1024
_MAX_DOCX = 32 * 1024 * 1024
_MAX_XML = 8 * 1024 * 1024
_WORD_NAMESPACES = (
    "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}",
    "{http://purl.oclc.org/ooxml/wordprocessingml/main}",
)


class _WordTree(ET.TreeBuilder):
    def doctype(self, *args):
        raise ValueError("DOCTYPE declarations are forbidden in DOCX.")


def _read_docx(path):
    try:
        with zipfile.ZipFile(path) as archive:
            if archive.namelist().count("word/document.xml") != 1:
                raise ValueError("Expected exactly one word/document.xml in DOCX.")
            part = archive.getinfo("word/document.xml")
            if part.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                raise ValueError("Unsupported DOCX compression.")
            if part.file_size > _MAX_XML:
                raise ValueError("DOCX document XML exceeds 8 MiB.")
            xml = archive.read(part)
        root = ET.fromstring(xml, parser=ET.XMLParser(target=_WordTree()))
    except (zipfile.BadZipFile, zlib.error, RuntimeError, EOFError,
            ET.ParseError, LookupError, UnicodeError) as exc:
        raise ValueError("Invalid, encrypted or unreadable DOCX.") from exc

    word = next((ns for ns in _WORD_NAMESPACES if root.tag == ns + "document"), None)
    body = root.find(word + "body") if word else None
    if body is None:
        raise ValueError("DOCX has no Word document body.")

    # A single traversal retains table order and avoids repeating nested paragraphs.
    pieces = []
    separators = {word + "p": "\n", word + "br": "\n", word + "cr": "\n", word + "tab": "\t"}
    for node in body.iter():
        if node.tag in (word + "del", word + "moveFrom"):
            node.clear()  # Skip the whole removed subtree, even its tabs and breaks.
        elif node.tag == word + "t" and node.text:
            pieces.append(node.text)
        elif node.tag in separators:
            pieces.append(separators[node.tag])
    return "".join(pieces)


def load_manuscript(path) -> str:
    """Read the main DOCX story or plain TXT/Markdown, preserving internal lines."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in (".docx", ".txt", ".md"):
        raise ValueError("Unsupported manuscript. Use .docx, .txt or .md.")
    size = path.stat().st_size
    if not path.is_file():
        raise ValueError("Manuscript must be a regular file.")
    if suffix == ".docx":
        if size > _MAX_DOCX:
            raise ValueError("DOCX exceeds 32 MiB.")
        text = _read_docx(path)
    else:
        if size > _MAX_TEXT:
            raise ValueError("Text manuscript exceeds 4 MiB.")
        data = path.read_bytes()
        utf16 = data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE))
        try:
            text = data.decode("utf-16" if utf16 else "utf-8-sig")
        except UnicodeError as exc:
            raise ValueError("Use UTF-8 or UTF-16 with a BOM for the manuscript.") from exc
        if "\x00" in text:
            raise ValueError("Unexpected NUL in manuscript. Check its text encoding.")
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        raise ValueError("Manuscript contains no readable text.")
    return text

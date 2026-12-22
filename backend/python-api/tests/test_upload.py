"""Use synthetic documents and check that temporary upload storage is cleaned up."""

import subprocess
import tempfile
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import pytest
from app.services.resume_analysis import MAX_FILE_BYTES, MAX_TEXT_LENGTH, extract_text
from fastapi.testclient import TestClient
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject


def make_docx(xml: bytes) -> bytes:
    data = BytesIO()
    with ZipFile(data, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr(
            "[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Override PartName="/word/document.xml" ContentType="application/'
            'vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            "</Types>",
        )
        archive.writestr("word/document.xml", xml)
    return data.getvalue()


def make_pdf(*, text: bool = False, locked: bool = False, pages: int = 1) -> bytes:
    data = BytesIO()
    writer = PdfWriter()
    for _ in range(pages):
        page = writer.add_blank_page(width=600, height=800)
        if text:
            font = DictionaryObject(
                {
                    NameObject("/Type"): NameObject("/Font"),
                    NameObject("/Subtype"): NameObject("/Type1"),
                    NameObject("/BaseFont"): NameObject("/Helvetica"),
                }
            )
            page[NameObject("/Resources")] = DictionaryObject(
                {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
            )
            stream = DecodedStreamObject()
            stream.set_data(b"BT /F1 14 Tf 50 700 Td (Python and Git) Tj ET")
            page[NameObject("/Contents")] = stream
    if locked:
        writer.encrypt("demo-only")
    writer.write(data)
    return data.getvalue()


def test_txt_accepts_bom_and_exact_character_limit() -> None:
    text = "Æ" * MAX_TEXT_LENGTH
    assert extract_text("resume.TXT", text.encode("utf-8-sig")) == text


def test_docx_combines_runs_and_preserves_word_boundaries() -> None:
    document = make_docx(
        b'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        b"<w:body><w:p><w:r><w:t>Py</w:t></w:r><w:r><w:t>thon</w:t></w:r></w:p>"
        b"<w:p><w:r><w:t>SQL</w:t><w:tab/><w:t>Git</w:t></w:r></w:p></w:body></w:document>"
    )
    assert extract_text("resume.docx", document) == "Python\nSQL\tGit"


def test_pdf_extracts_selectable_text() -> None:
    assert extract_text("resume.PDF", make_pdf(text=True)) == "Python and Git"


@pytest.mark.parametrize(
    ("name", "content", "reason"),
    [
        ("broken.txt", b"\xff", "UTF-8"),
        ("binary.txt", b"\x00abc", "plain text"),
        ("fake.txt", b"%PDF-1.5", "UTF-8"),
        ("empty.txt", b"    ", "No selectable text"),
        ("large.txt", b"x" * (MAX_FILE_BYTES + 1), "2 MiB"),
        ("long.txt", b"x" * (MAX_TEXT_LENGTH + 1), "20,000"),
        ("notes.txt.exe", b"Python", "PDF, DOCX or TXT"),
        ("fake.docx", b"Python", "Unable to read"),
        ("invalid.docx", make_docx(b"<bad"), "Unable to read"),
        (
            "entity.docx",
            make_docx(b'<!DOCTYPE r [<!ENTITY a "X">]><r>&a;</r>'),
            "Unable to read",
        ),
        ("large.docx", make_docx(b"x" * (MAX_FILE_BYTES + 1)), "size limit"),
        ("fake.pdf", b"Python", "valid PDF"),
        ("broken.pdf", b"%PDF-1.4\na private snippet", "Unable to read"),
        ("blank.pdf", make_pdf(), "No selectable text"),
        ("locked.pdf", make_pdf(locked=True), "Password-protected"),
        ("long.pdf", make_pdf(pages=13), "at most 12 pages"),
    ],
    ids=lambda value: "bytes" if isinstance(value, bytes) else None,
)
def test_invalid_files_offer_paste(name: str, content: bytes, reason: str) -> None:
    with pytest.raises(ValueError, match=reason) as error:
        extract_text(name, content)
    assert "paste" in str(error.value)
    assert name not in str(error.value)
    assert "private snippet" not in str(error.value)


def test_pdf_timeout_returns_safe_message(monkeypatch: pytest.MonkeyPatch) -> None:
    def timeout(*args: object, **kwargs: object) -> None:
        raise subprocess.TimeoutExpired("test", 5)

    monkeypatch.setattr(subprocess, "run", timeout)
    with pytest.raises(ValueError, match="too long"):
        extract_text("timeout.pdf", b"%PDF-1.4")


def test_upload_endpoint_and_privacy(
    caplog: pytest.LogCaptureFixture, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.main import app

    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    path = "/api/v1/resumes/extract"
    with TestClient(app) as client:
        ok = client.post(path, files={"file": ("private-title.txt", b"Synthetic-private-text")})
        assert ok.status_code == 200
        assert ok.json() == {"text": "Synthetic-private-text"}
        assert "no-store" in ok.headers["cache-control"]

        invalid = client.post(
            path, files={"file": ("private-title.pdf", b"%PDF-1.4\nSynthetic-private-text")}
        )
        assert invalid.status_code == 422
        assert "paste" in invalid.text
        large = client.post(path, files={"file": ("large.txt", b"a" * (MAX_FILE_BYTES + 1))})
        assert large.status_code == 413
    assert not list(tmp_path.iterdir())
    for private in ("Synthetic-private-text", "private-title"):
        assert private not in invalid.text
        assert private not in caplog.text

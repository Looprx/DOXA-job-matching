"""Turn a bounded upload into editable text without trusting its filename."""

import struct
import subprocess
import sys
import zlib
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZIP_STORED, BadZipFile, ZipFile

from defusedxml.ElementTree import fromstring

MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TEXT_LENGTH = 20_000
_MAX_PAGES = 12
_PASTE = "You can paste your résumé instead."
_TOO_LONG = "Use a shorter résumé (up to 20,000 characters)."
_WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_WORD_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"


class _UploadError(ValueError):
    """A safe, static message that can be forwarded to the user."""


def _docx(content: bytes) -> str:
    # Read only the two XML members we need, never extract the ZIP to disk.
    with ZipFile(BytesIO(content)) as archive:
        names = archive.namelist()
        if len(names) > 256 or len(set(names)) != len(names):
            raise _UploadError(f"This DOCX is too complex or malformed. {_PASTE}")
        for name, limit in (
            ("[Content_Types].xml", 256 * 1024),
            ("word/document.xml", MAX_FILE_BYTES),
        ):
            entry = archive.getinfo(name)
            if entry.compress_type not in {ZIP_STORED, ZIP_DEFLATED} or entry.flag_bits & 1:
                raise _UploadError(f"Use a standard, unencrypted DOCX. {_PASTE}")
            if entry.file_size > limit:
                raise _UploadError(f"This DOCX expands beyond the size limit. {_PASTE}")
        manifest = fromstring(archive.read("[Content_Types].xml"), forbid_dtd=True)
        if not any(
            item.get("PartName") == "/word/document.xml"
            and item.get("ContentType") == _WORD_TYPE
            for item in manifest
        ):
            raise _UploadError(f"Choose a Word DOCX document. {_PASTE}")
        document = fromstring(archive.read("word/document.xml"), forbid_dtd=True)

    body = document.find(_WORD + "body")
    if document.tag != _WORD + "document" or body is None:
        raise _UploadError(f"Unable to read the DOCX body. {_PASTE}")
    # A word split across style runs should remain a single word.
    parts: list[str] = []
    for node in body.iter():
        if node.tag == _WORD + "t":
            parts.append(node.text or "")
        elif node.tag in {_WORD + "p", _WORD + "br", _WORD + "cr"}:
            parts.append("\n")
        elif node.tag == _WORD + "tab":
            parts.append("\t")
    return "".join(parts)


def _pdf_worker() -> int:
    """Read a PDF over stdin. Only successful plain text can reach stdout."""
    if sys.platform.startswith("linux"):
        import resource

        ceiling = 256 * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (ceiling, ceiling))

    from pypdf import PdfReader, overwrite_configuration

    # These limits also apply on Windows, where resource is unavailable.
    overwrite_configuration(
        jbig2dec_binary=None,
        stream_decoding_work_maximum_length=16 * 1024 * 1024,
        zlib_maximum_output_length=8 * 1024 * 1024,
        page_tree_maximum_entries=256,
        xform_maximum_invocations_per_extraction=512,
    )
    reader = PdfReader(BytesIO(sys.stdin.buffer.read(MAX_FILE_BYTES)), strict=True)
    if reader.is_encrypted:
        return 2
    if len(reader.pages) > _MAX_PAGES:
        return 3
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
        if len(text.strip()) > MAX_TEXT_LENGTH:
            return 4
    sys.stdout.buffer.write(text.encode("utf-8"))
    return 0


def _pdf(content: bytes) -> str:
    if not content.startswith(b"%PDF-"):
        raise _UploadError(f"Choose a valid PDF. {_PASTE}")
    # A timeout can terminate this parser without killing the API. Suppress
    # third-party parser diagnostics because they may include document content.
    result = subprocess.run(
        [sys.executable, "-I", "-m", "app.services.resume_analysis"],
        input=content,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        timeout=5,
        check=False,
    )
    if result.returncode:
        message = {
            2: "Password-protected PDFs are unsupported.",
            3: f"Use a PDF with at most {_MAX_PAGES} pages.",
            4: _TOO_LONG,
        }.get(result.returncode, "Unable to read this PDF. Check the format and protection.")
        raise _UploadError(f"{message} {_PASTE}")
    return result.stdout.decode("utf-8")


def extract_text(filename: str, content: bytes) -> str:
    """Extract text from TXT, DOCX or PDF bytes, or raise a safe ValueError."""
    if len(content) > MAX_FILE_BYTES:
        raise _UploadError(f"Choose a file up to 2 MiB. {_PASTE}")
    extension = filename.rpartition(".")[2].casefold() if "." in filename else ""
    try:
        if extension == "txt":
            text = content.decode("utf-8-sig")
            if text.startswith(("%PDF-", "PK\x03\x04")):
                raise _UploadError(f"Choose a plain UTF-8 text file. {_PASTE}")
        elif extension == "docx":
            text = _docx(content)
        elif extension == "pdf":
            text = _pdf(content)
        else:
            raise _UploadError(f"Choose a PDF, DOCX or TXT file. {_PASTE}")
    except _UploadError:
        raise
    except UnicodeDecodeError:
        raise _UploadError(f"Save your text as UTF-8. {_PASTE}") from None
    except subprocess.TimeoutExpired:
        raise _UploadError(f"This PDF took too long to read. {_PASTE}") from None
    except (
        BadZipFile,
        OSError,
        EOFError,
        RuntimeError,
        ValueError,
        LookupError,
        SyntaxError,
        OverflowError,
        struct.error,
        zlib.error,
    ):
        # ZIP and XML libraries can raise several errors containing file data.
        raise _UploadError(f"Unable to read this document. {_PASTE}") from None

    if any(ord(char) < 32 and char not in "\r\n\t" for char in text):
        raise _UploadError(f"Unable to read plain text from this file. {_PASTE}")
    text = text.strip()
    if not text:
        raise _UploadError(f"No selectable text found. Scans need OCR. {_PASTE}")
    if len(text) > MAX_TEXT_LENGTH:
        raise _UploadError(f"{_TOO_LONG} {_PASTE}")
    return text


if __name__ == "__main__":
    sys.exit(_pdf_worker())

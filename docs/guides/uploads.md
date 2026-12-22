# Import a résumé

You can paste plain text directly. To import a file, choose a UTF-8 TXT, a standard Word DOCX, or a PDF with selectable text. Review the resulting text in the form before comparing. Column order, stylized fonts, and tables can affect the result.

Use a synthetic file in a shared environment. For private material, run the API on your own computer. The browser sends the document to whichever DOXA server you are using.

## Try the local endpoint

With the API running on port 8765, run this from the repository root. Substitute the actual port if you changed it.

**Windows PowerShell**

```powershell
curl.exe -sS -F "file=@tests/fixtures/resume.txt" http://127.0.0.1:8765/api/v1/resumes/extract
.\.venv\Scripts\python.exe -m pytest -q backend/python-api/tests/test_upload.py
```

**Linux**

```bash
curl -sS -F "file=@tests/fixtures/resume.txt" http://127.0.0.1:8765/api/v1/resumes/extract
.venv/bin/python -m pytest -q backend/python-api/tests/test_upload.py
```

A successful response contains `{"text":"Python, FastAPI, SQL"}`. Files over 2 MiB return HTTP 413. Unsupported or unreadable files and extracted text over 20,000 characters return HTTP 422 with a `detail` message. Paste a shorter passage if needed.

## What happens to the bytes

1. The [API](../../backend/python-api/app/api/v1/resumes.py) accepts a multipart field named `file`. A request size limit also bounds the entire body. Starlette can spool data larger than 1 MiB to an OS-managed temporary file, which FastAPI closes after the request. The client filename never becomes a path.
2. [The extractor](../../backend/python-api/app/services/resume_analysis.py) checks the extension and parses the bytes. TXT must decode as UTF-8. DOCX is a ZIP archive. Only the content manifest and main document XML are read, with size checks and XML entity processing disabled. Adjacent Word formatting runs such as `Py` and `thon` become `Python`. Headers, comments, footers, and images are skipped.
3. PDF processing runs in a short-lived Python process with a five-second timeout and bounded stream decoding. Linux also caps the worker's address space at 256 MiB. Windows relies on parser limits and the timeout. PDFs over 12 pages, encrypted files, and image-only scans require a different export or pasted text. There is no OCR.
4. The extractor returns text or a fixed error message. It never contacts an external model, stores a résumé record, or includes filenames or extracted content in error logs. The API sets `Cache-Control: no-store`. This local demo does not provide a hardened sandbox for untrusted public uploads.

## Practise

Add a [test](../../backend/python-api/tests/test_upload.py) with a line break inside a Word paragraph. Use `make_docx` with `<w:br/>` between two runs. Check that `extract_text` returns `"SQL\nGit"` and rerun the upload tests.

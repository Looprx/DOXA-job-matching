# Privacy boundaries

Use a local computer and bind to 127.0.0.1 for private input. A hosted preview sends text and files to the preview computer. Use the synthetic sample there. DOXA calls no third-party analysis service. The dictionary, catalog, fonts and API documentation assets are local.

- The UI keeps form values, snippets, corrections, selected retry data and the report in React memory. Clear or reload to discard this state. Navigating to the library leaves it intact. DOXA writes none of it to cookies, browser storage, a server database or telemetry. Browser extensions, history tools, clipboard managers and developer tools are outside that guarantee.
- POST bodies are bounded before parsing. The browser and server validate inputs separately. API responses use no-store. Validation failures return fixed messages without echoing Pydantic input. Server launch examples turn off access logging. Avoid debug dumps, request recording and query strings containing sensitive data.
- Uploads can use a temporary OS-managed file during multipart parsing. The framework closes the upload at request completion. A separate PDF worker has a five-second deadline. See [upload limits](../guides/uploads.md). Never use an untrusted public upload service as a test harness.
- A short quote may include personal details beside a skill. Quotes are for the person inspecting their own report. CLI output omits evidence. Share only synthetic screenshots. Real applicants must choose what to share if recruiting is implemented.
- CORS allows only the two loopback development origins on 5173. Same-origin builds need no extra allowlist. CORS cannot protect private resources from nonbrowser clients. The current demo is for one local user and has no login, production rate limiter, abuse prevention or multi-user isolation.

## Optional account lab

The [account API](../api/accounts.md) is opt-in. It uses expiring bearer sessions and checks ownership and roles. Explicit account operations persist synthetic data until deleted. Default matching and file extraction always stay stateless. The global lab throttle covers password operations only. Keep application records separate from practice notes. Require human decisions and an auditable reason for shortlisting and exceptions. Do not rank applicants by coverage. Use separate database roles and least privilege. Document retention and backups before using real data.

For any future external provider, keep it off by default. Require informed consent for the specific document, recipient and action. A résumé, prompt, code submission or document can contain misleading instructions. Treat every one as data and never execute it on the web server.

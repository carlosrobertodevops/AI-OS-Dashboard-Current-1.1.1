# Security and privacy

This is an editable local dashboard. It includes fictional sample data, local fonts and the supplied code. It contains no creator credentials, owner notes, private service configuration or remote-access account. There is no automation runner, remote shell, upload endpoint or browser button for executing Cleanup.

Use a currently patched Python 3.11+ and an updated browser. Python 3.9 is no longer supported by Python upstream. Check your runtime with `python3 --version` or `py -3 --version` before setup. This package does not silently install or update Python.

The server binds to `127.0.0.1` only. It rejects unexpected Host, Origin and cross-site browser requests. It supplies no CORS permission, rejects writes, blocks framing and restricts script execution to included code. Do not expose it through port forwarding, a public tunnel or an all-interface listener. It has no remote-user authentication and is not designed for public hosting.

Import only a folder you choose. Imported file names, metadata and the chosen path are saved in `data/user/`. Original note content is read locally on request from listed text files inside that folder. Linked paths and files outside the chosen root are refused. After importing, your extracted folder is private: do not share it or re-ZIP it for other members. Share the original clean download instead. Local software running as your user can already access your local files; loopback restrictions are not protection against a compromised laptop or browser extension.

Cleanup is optional and separate from the browser. Both OS variants preview first. Windows requires selected identity tokens plus confirmation; ownership/session/creation are checked again. macOS restricts candidates to the current user, checks identity/ownership and refuses root. A detached automation may still be useful. Stopping one can lose that job's work. No file deletion, sudo/purge, registry editing, policy bypass, Defender/firewall change or scheduled task is included. Windows policies may block unsigned scripts; do not weaken those policies for this tool.

Run `python3 setup.py --check-only` before launch. SHA256SUMS detects changes against the included manifest, but it is not a digital signature: an attacker replacing both archive and manifest could also replace those hashes. Compare the main ZIP's SHA-256 with the value supplied through the trusted download post. Keep the original ZIP. Intentional source edits require a fresh review and do not retain the original security assurance.

Before each release the owner runs the archive privacy/allowlist gate and tests against a fresh extraction. Reviewed sample/static hashes prevent accidental distribution of arbitrary notes or images. The final receipt is bound to that ZIP hash. New versions or any changed bytes need a new check. A passing scan does not prove that all possible vulnerabilities have been found.

Validation covers macOS, Chromium, native Safari and a Windows x64 VM. Windows extraction/setup/import/update/rollback and native PowerShell 5.1/CIM Cleanup were checked under a standard user. Cleanup termination used a disposable test browser only; an ordinary browser and original package files were preserved. Physical touch devices, Windows ARM, every Windows configuration and Linux execution are not certified. Windows download markings or organisation policies may still block unsigned scripts. No claim of absolute security is made.

For setup help use the support route in START-HERE.md. Never post tokens, raw command arguments, private paths or imported notes publicly. A suspected vulnerability can be reported through that support route with a minimal reproduction and no secrets; no dedicated security-response SLA is supplied.

Technical references: [Python supported versions](https://devguide.python.org/versions/), [Windows process identity](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-process), [PowerShell Stop-Process](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/stop-process).

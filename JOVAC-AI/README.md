# JOVAC Studio V3 — AI Code Comment Generator

Automatic language detection, grammar-based source analysis and local AI comment generation.

## Start on Windows
1. Clone or extract this repository into a new folder. Keep the older project as a backup.
2. Stop the older application if desired; the launcher selects a free port from 5001–5010.
3. Open the repository folder and double-click run_app.bat, or run:
   powershell -NoProfile -ExecutionPolicy Bypass -File .\START_PROJECT.ps1
4. First run installs dependencies into .venv (internet required).
5. Ollama must be installed. The launcher checks for qwen2.5-coder:3b.
6. Open the URL printed by the launcher (normally http://127.0.0.1:5001).

## Language detection
Paste or upload Python, Java, C, C++ or JavaScript. There is no manual selector.
Python uses its native AST; other languages use Tree-sitter grammars.
Detection combines parser acceptance and structural/lexical evidence. Ambiguous snippets
may require fuller source; C/C++ shared syntax may be labeled C with an ambiguity note.
Grammar parsing is not compilation or type checking. Submitted code is never executed.

## Validation
Python AST comparison ignores recognized docstrings, which may change __doc__.
Other languages compare grammar-tree structure and non-comment token text.
Rejected model output returns the original source. This is not a formal guarantee of
identical runtime behavior. AI comment accuracy still requires review.

## Test
After the launcher installs dependencies, open another PowerShell in this folder:
    .\.venv\Scripts\python.exe -m unittest discover -s tests -v

## Variable metric
Counts ordinary declared variables in C/C++/Java/JavaScript and distinct assignment
bindings per function/class/module in Python. Parameters are not included as declarations.
Reassignment does not increase the count for ordinary declarations. Python attributes,
advanced scope directives, and advanced declarators are not comprehensively covered.
The variable names are shown in the analysis card.

## Release verification
25 tests discovered: 17 passed, 8 skipped because Flask and Tree-sitter were unavailable
in the packaging environment. Python compilation and JavaScript syntax checks passed.
The exact C++ sample, C/C++ declaration variants, Java and JavaScript regression tests
are included and will run in the Windows launcher after dependency setup.
Live grammar tests, Windows startup, browser rendering and Ollama generation were
not verified in this environment. Do not treat skipped tests as passed.

## VS Code extension
The `vscode-extension/` folder contains the separate JOVAC AI v1.0.1 extension. It communicates directly with local Ollama rather than the Flask backend. See its README for setup, testing, and limitations. To build a VSIX, install Node.js and run `npx @vscode/vsce package` from that directory (requires npm access). Install the resulting VSIX via VS Code.

## Security and scope
This is a local development application, not a hardened public server. The default Flask secret is a development placeholder; configure SECRET_KEY and review CORS before any deployment. No virtual environment, model weights, or Python caches are included.

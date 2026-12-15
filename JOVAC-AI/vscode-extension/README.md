# JOVAC AI – Code Assistant 1.0.1
Standalone local VS Code extension based on the JOVAC project design. No web server required. No source code is sent outside the local Ollama endpoint by this extension.

## Install on Windows
1. Install the VSIX via VS Code Extensions > ... > Install from VSIX.
2. Open Ollama (or run `ollama serve` if it is not running).
3. Run `ollama list`. If missing, run `ollama pull qwen2.5-coder:3b` (internet required for initial download).
4. Python must be available as `python` for Python AST validation. Configure JOVAC: Python Command if needed.
5. Open a source file in a trusted workspace. Click JOVAC in the activity bar or right-click the editor. Select Generate AI Comments or press Ctrl+Alt+J. Review diff, then Apply or Reject. Undo with Ctrl+Z.

Supports Python, Java, C, C++, JavaScript and TypeScript. Non-Python analysis is AI-estimated, not AST-verified; comment insertion is conservative and rejects certain lexical constructs. Always review the diff. Python validation uses the full-file AST, including type comments. Insertion is comment-only, not a source rewrite. No guarantee against changes to line-sensitive behavior. No automatic Ollama startup, comment removal or original backend integration in this release. Existing website is untouched. Tested core insertion and AST checks only; VS Code installation and live model inference require local testing. VSIX assembled manually because npm registry was unavailable.

## Version 1.0.1
Includes generation-lock and preview source-tracking fixes. Repeated generation needs live verification in VS Code. Run core tests with `node test.js`.

# UNU Code Editor

A lightweight Tkinter-based code editor for Windows that provides syntax highlighting, file management, and basic printing support.

## Features
- Python syntax highlighting powered by `idlelib` filters.
- Create new documents, open existing files, and save changes with standard shortcuts.
- Basic print workflow using the default Windows print action (`os.startfile(..., "print")`).
- Undo/redo and clipboard helpers built into the Edit menu.

## Requirements
- Python 3.11+ with Tkinter available on Windows.
- The standard library `idlelib` module (bundled with CPython) for syntax highlighting.

## Running the app
```bash
python app.py
```

> **Note:** Printing uses Windows-specific APIs. On other platforms a friendly message will appear instead of dispatching to a printer.

## Keyboard shortcuts
- **Ctrl + N**: New file
- **Ctrl + O**: Open file
- **Ctrl + S**: Save file
- **Ctrl + Shift + S**: Save As
- **Ctrl + P**: Print
- **Ctrl + Z / Ctrl + Y**: Undo / Redo

## Printing behavior
When printing an unsaved document, the editor writes the current buffer to a temporary file and sends it to the default printer. Temporary files are cleaned up after the print request is issued.

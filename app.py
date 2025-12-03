import os
import tempfile
import tkinter as tk
from tkinter import filedialog, messagebox

try:
    from idlelib.colorizer import ColorDelegator
    from idlelib.percolator import Percolator
except Exception as exc:  # pragma: no cover - import guard
    raise ImportError(
        "idlelib is required for syntax highlighting; ensure Tkinter is installed"
    ) from exc


class CodeEditorApp:
    """A minimal code editor with syntax highlighting and printing support."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Untitled - Code Editor")
        self.root.geometry("900x600")

        self.file_path: str | None = None

        self._create_widgets()
        self._create_menus()
        self._configure_highlighting()

    def _create_widgets(self) -> None:
        self.text = tk.Text(
            self.root,
            wrap=tk.NONE,
            undo=True,
            font=("Consolas", 12),
            padx=10,
            pady=10,
        )
        self.text.pack(fill=tk.BOTH, expand=True)

        y_scroll = tk.Scrollbar(self.text, orient=tk.VERTICAL, command=self.text.yview)
        x_scroll = tk.Scrollbar(self.text, orient=tk.HORIZONTAL, command=self.text.xview)
        self.text.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        x_scroll.pack(side=tk.BOTTOM, fill=tk.X)

    def _create_menus(self) -> None:
        menu_bar = tk.Menu(self.root)

        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open…", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As…", command=self.save_file_as, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Print", command=self.print_file, accelerator="Ctrl+P")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        menu_bar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menu_bar, tearoff=0)
        edit_menu.add_command(label="Undo", command=self.text.edit_undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.text.edit_redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=lambda: self.root.focus_get().event_generate("<<Cut>>"))
        edit_menu.add_command(label="Copy", command=lambda: self.root.focus_get().event_generate("<<Copy>>"))
        edit_menu.add_command(label="Paste", command=lambda: self.root.focus_get().event_generate("<<Paste>>"))
        menu_bar.add_cascade(label="Edit", menu=edit_menu)

        self.root.config(menu=menu_bar)

        self.root.bind("<Control-n>", lambda event: self.new_file())
        self.root.bind("<Control-o>", lambda event: self.open_file())
        self.root.bind("<Control-s>", lambda event: self.save_file())
        self.root.bind("<Control-S>", lambda event: self.save_file_as())
        self.root.bind("<Control-p>", lambda event: self.print_file())

    def _configure_highlighting(self) -> None:
        color_delegate = ColorDelegator()
        color_delegate.prog = self.text
        Percolator(self.text).insertfilter(color_delegate)

    def new_file(self) -> None:
        if self._confirm_discard_changes():
            self.text.delete("1.0", tk.END)
            self.file_path = None
            self._update_title()

    def open_file(self) -> None:
        if not self._confirm_discard_changes():
            return

        path = filedialog.askopenfilename(
            filetypes=[("All Files", "*.*"), ("Python Files", "*.py"), ("Text Files", "*.txt")]
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()
        except OSError as exc:
            messagebox.showerror("Open File", f"Could not open file: {exc}")
            return

        self.text.delete("1.0", tk.END)
        self.text.insert(tk.END, content)
        self.file_path = path
        self.text.edit_modified(False)
        self._update_title()

    def save_file(self) -> bool:
        if self.file_path is None:
            return self.save_file_as()

        return self._write_to_path(self.file_path)

    def save_file_as(self) -> bool:
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("All Files", "*.*"), ("Python Files", "*.py"), ("Text Files", "*.txt")],
        )
        if not path:
            return False

        if self._write_to_path(path):
            self.file_path = path
            self._update_title()
            return True
        return False

    def _write_to_path(self, path: str) -> bool:
        content = self.text.get("1.0", tk.END)
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(content)
        except OSError as exc:
            messagebox.showerror("Save File", f"Could not save file: {exc}")
            return False

        self.text.edit_modified(False)
        return True

    def print_file(self) -> None:
        temp_created = False
        path_to_print = self.file_path

        if not path_to_print:
            fd, path_to_print = tempfile.mkstemp(suffix=".txt")
            temp_created = True
            with os.fdopen(fd, "w", encoding="utf-8") as temp_file:
                temp_file.write(self.text.get("1.0", tk.END))
        elif self.text.edit_modified():
            if not self.save_file():
                return

        if os.name == "nt":
            try:
                os.startfile(path_to_print, "print")
            except OSError as exc:
                messagebox.showerror("Print", f"Printing failed: {exc}")
        else:
            messagebox.showinfo("Print", "Printing is only available on Windows.")

        if temp_created:
            try:
                os.remove(path_to_print)
            except OSError:
                # Temporary file cleanup failure is non-fatal for user experience.
                pass

    def _confirm_discard_changes(self) -> bool:
        if not self.text.edit_modified():
            return True

        response = messagebox.askyesnocancel(
            "Unsaved Changes", "You have unsaved changes. Save before continuing?"
        )
        if response is None:
            return False
        if response:
            return self.save_file()
        return True

    def _update_title(self) -> None:
        name = os.path.basename(self.file_path) if self.file_path else "Untitled"
        self.root.title(f"{name} - Code Editor")


def main() -> None:
    root = tk.Tk()
    app = CodeEditorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

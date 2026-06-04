from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

from merge_text.core import (
    add_text_files,
    build_merged_text,
    read_text_file,
    remove_paths_at_indexes,
    write_merged_text,
)


class MergeTextApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("MergeText")
        self.root.geometry("1150x1045")
        self.root.minsize(900, 650)
        self.selected_files: list[Path] = []
        self.ui_font = ("Consolas", 10)

        self._apply_font()
        self._build_ui()

    def _apply_font(self) -> None:
        for font_name in (
            "TkDefaultFont",
            "TkTextFont",
            "TkFixedFont",
            "TkMenuFont",
            "TkHeadingFont",
        ):
            try:
                default_font = tkfont.nametofont(font_name)
            except tk.TclError:
                continue
            default_font.configure(family="Consolas", size=10)

        self.root.option_add("*Font", self.ui_font)

    def _build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        toolbar = tk.Frame(self.root, padx=10, pady=10)
        toolbar.grid(row=0, column=0, sticky="ew")
        toolbar.columnconfigure(3, weight=1)

        self.add_button = tk.Button(
            toolbar,
            text="Add Files",
            command=self.add_files,
            width=14,
        )
        self.add_button.grid(row=0, column=0, padx=(0, 8))

        self.remove_button = tk.Button(
            toolbar,
            text="Remove Selected",
            command=self.remove_selected_files,
            width=18,
            state=tk.DISABLED,
        )
        self.remove_button.grid(row=0, column=1, padx=(0, 8))

        self.merge_button = tk.Button(
            toolbar,
            text="Merge",
            command=self.merge_files,
            width=10,
            state=tk.DISABLED,
        )
        self.merge_button.grid(row=0, column=2, padx=(0, 8))

        self.status_label = tk.Label(toolbar, text="No files selected", anchor="w")
        self.status_label.grid(row=0, column=3, sticky="ew")

        content = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashrelief=tk.RAISED)
        content.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        file_panel = tk.Frame(content)
        file_panel.rowconfigure(0, weight=1)
        file_panel.columnconfigure(0, weight=1)

        self.file_list = tk.Listbox(file_panel, height=10, selectmode=tk.EXTENDED)
        self.file_list.grid(row=0, column=0, sticky="nsew")
        self.file_list.bind("<<ListboxSelect>>", self.show_selected_file)

        file_scroll = tk.Scrollbar(
            file_panel,
            orient=tk.VERTICAL,
            command=self.file_list.yview,
        )
        file_scroll.grid(row=0, column=1, sticky="ns")
        self.file_list.configure(yscrollcommand=file_scroll.set)

        text_panel = tk.Frame(content)
        text_panel.rowconfigure(0, weight=1)
        text_panel.columnconfigure(0, weight=1)

        self.preview_text = ScrolledText(text_panel, wrap=tk.WORD, undo=True)
        self.preview_text.grid(row=0, column=0, sticky="nsew")

        content.add(file_panel, minsize=230)
        content.add(text_panel, minsize=500)

    def add_files(self) -> None:
        filenames = filedialog.askopenfilenames(
            title="Select text files",
            filetypes=[
                ("Text files", "*.txt *.csv *.log *.md"),
                ("All files", "*.*"),
            ],
        )
        if not filenames:
            return

        selected_paths = [Path(filename) for filename in filenames]
        self.selected_files, skipped_binary, skipped_duplicate = add_text_files(
            self.selected_files,
            selected_paths,
        )
        self.refresh_file_list()

        self.refresh_preview(skipped_binary, skipped_duplicate)

    def remove_selected_files(self) -> None:
        selected_indexes = self.file_list.curselection()
        if not selected_indexes:
            return

        removed_count = len(selected_indexes)
        self.selected_files = remove_paths_at_indexes(self.selected_files, selected_indexes)
        self.refresh_file_list()
        self.refresh_preview()
        self.status_label.configure(
            text=f"{removed_count} file(s) removed, {len(self.selected_files)} text file(s) selected"
        )

    def refresh_file_list(self) -> None:
        self.file_list.delete(0, tk.END)
        for path in self.selected_files:
            self.file_list.insert(tk.END, str(path))
        self.remove_button.configure(
            state=tk.NORMAL if self.selected_files else tk.DISABLED
        )

    def show_selected_file(self, _event: tk.Event) -> None:
        selected_indexes = self.file_list.curselection()
        if not selected_indexes:
            return

        selected_file = self.selected_files[selected_indexes[0]]
        try:
            text = read_text_file(selected_file)
        except Exception as exc:
            self.status_label.configure(text=f"Could not read: {selected_file.name}")
            messagebox.showerror("Read failed", str(exc))
            return

        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", text)
        self.status_label.configure(text=f"Viewing: {selected_file.name}")

    def refresh_preview(
        self,
        skipped_binary: int = 0,
        skipped_duplicate: int = 0,
    ) -> None:
        try:
            merged_text = build_merged_text(self.selected_files)
        except Exception as exc:
            self.merge_button.configure(state=tk.DISABLED)
            self.status_label.configure(text="Could not read selected files")
            messagebox.showerror("Read failed", str(exc))
            return

        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", merged_text)
        self.merge_button.configure(state=tk.NORMAL if self.selected_files else tk.DISABLED)
        status = f"{len(self.selected_files)} text file(s) selected"
        if skipped_binary:
            status += f", {skipped_binary} binary file(s) skipped"
        if skipped_duplicate:
            status += f", {skipped_duplicate} duplicate file(s) skipped"
        self.status_label.configure(text=status)

    def merge_files(self) -> None:
        if not self.selected_files:
            messagebox.showinfo("MergeText", "Select files first.")
            return

        output_path = filedialog.asksaveasfilename(
            title="Save merged text",
            defaultextension=".txt",
            initialfile="merged.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if not output_path:
            return

        try:
            text = build_merged_text(self.selected_files)
            write_merged_text(output_path, text)
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))
            return

        self.status_label.configure(text=f"Saved: {output_path}")
        messagebox.showinfo("MergeText", "Merged text saved.")


def main() -> None:
    root = tk.Tk()
    app = MergeTextApp(root)
    app.root.mainloop()


if __name__ == "__main__":
    main()

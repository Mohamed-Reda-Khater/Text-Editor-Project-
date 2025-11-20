import tkinter as tk
from tkinter import messagebox, filedialog

class KhaterTextEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Khater Text Editor")
        self.root.geometry("900x600")

        self.filepath = None
        self.dark_mode = False

        self.create_widgets()
        self.create_menu()
        self.bind_shortcuts()

    def create_widgets(self):
        self.txt_edit = tk.Text(self.root, wrap="word", undo=True, font=("Consolas", 12))
        self.txt_edit.pack(fill="both", expand=True)

    def create_menu(self):
        menubar = tk.Menu(self.root)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As...", command=self.save_as_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        menubar.add_cascade(label="File", menu=file_menu)

        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Word Count", command=self.word_count)
        edit_menu.add_command(label="Toggle Dark Mode", command=self.toggle_dark_mode)
        menubar.add_cascade(label="Tools", menu=edit_menu)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-q>", lambda e: self.root.quit())

    def new_file(self):
        self.txt_edit.delete(1.0, tk.END)
        self.filepath = None
        self.root.title("Khater Text Editor - New File")

    def open_file(self):
        filepath = filedialog.askopenfilename(
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if not filepath:
            return

        with open(filepath, "r", encoding="utf-8") as file:
            text = file.read()

        self.txt_edit.delete(1.0, tk.END)
        self.txt_edit.insert(tk.END, text)
        self.filepath = filepath
        self.root.title(f"Khater Text Editor - {filepath}")

    def save_file(self):
        if not self.filepath:
            return self.save_as_file()
        text = self.txt_edit.get(1.0, tk.END)
        with open(self.filepath, "w", encoding="utf-8") as file:
            file.write(text)
        messagebox.showinfo("Saved", "File saved successfully!")

    def save_as_file(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if not filepath:
            return
        text = self.txt_edit.get(1.0, tk.END)
        with open(filepath, "w", encoding="utf-8") as file:
            file.write(text)
        self.filepath = filepath
        self.root.title(f"Khater Text Editor - {filepath}")
        messagebox.showinfo("Saved", "File saved successfully!")

    def word_count(self):
        text = self.txt_edit.get(1.0, tk.END)
        words = len(text.split())
        chars = len(text) - 1
        messagebox.showinfo("Word Count", f"Words: {words}\nCharacters: {chars}")

    def toggle_dark_mode(self):
        if self.dark_mode:
            self.txt_edit.config(bg="white", fg="black", insertbackground="black")
            self.dark_mode = False
        else:
            self.txt_edit.config(bg="#1e1e1e", fg="white", insertbackground="white")
            self.dark_mode = True

    def show_about(self):
        messagebox.showinfo("About", "Khater Text Editor\nMade with Python & Tkinter by General")

root = tk.Tk()
app = KhaterTextEditor(root)
root.mainloop()

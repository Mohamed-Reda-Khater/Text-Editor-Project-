import tkinter as tk
from tkinter import messagebox, filedialog, simpledialog, font, colorchooser
import keyword, re, threading, subprocess, os, sys, time
# -------------------------
# إعدادات افتراضية (ألوان/فونت)
# -------------------------
DEFAULT_FONT_FAMILY = "Consolas"
DEFAULT_FONT_SIZE = 12

DARK_BG = "#1e1e1e"
DARK_PANEL = "#2b2b2d"
DARK_FG = "#e6e6e6"
LIGHT_BG = "white"
LIGHT_FG = "#000000"
# -------------------------
# الكلاس الرئيسي
# -------------------------
class KhaterTextEditor:
    def __init__(self, root):
        # ---------- إعداد النافذة والمتغيرات ----------
        self.root = root
        self.root.title("Khater Text Editor ")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)

        self.filepath = None
        self.dark_mode = False
        self.current_font_family = DEFAULT_FONT_FAMILY
        self.current_font_size = DEFAULT_FONT_SIZE
        self.current_font_color = LIGHT_FG

        # تعقب عملية التشغيل
        self.run_process = None
        self.run_thread = None

        # تهيئة خط العرض
        self.text_font = font.Font(family=self.current_font_family, size=self.current_font_size)

        # ---------- إنشاء الواجهات ----------
        self.create_widgets()
        self.create_menu()
        self.bind_shortcuts()
        self.update_status_bar_periodic()
        self.apply_theme()  # تطبيق الثيم الافتراضي

    # ---------- إنشاء المحرر والكونسول وشريط الحالة ----------
    def create_widgets(self):
        # toolbar أعلى
        self.toolbar = tk.Frame(self.root)
        self.toolbar.pack(side="top", fill="x", padx=6, pady=6)

        btn_new = tk.Button(self.toolbar, text="New", command=self.new_file)
        btn_open = tk.Button(self.toolbar, text="Open", command=self.open_file)
        btn_save = tk.Button(self.toolbar, text="Save", command=self.save_file)
        btn_run = tk.Button(self.toolbar, text="Run ▶", command=self.run_code)
        btn_stop = tk.Button(self.toolbar, text="Stop ⏹", command=self.stop_run)
        btn_toggle = tk.Button(self.toolbar, text="Toggle Dark", command=self.toggle_dark_mode)

        for b in (btn_new, btn_open, btn_save, btn_run, btn_stop, btn_toggle):
            b.pack(side="left", padx=4)

        # info label
        self.lbl_fileinfo = tk.Label(self.toolbar, text="No file — Language: python (detected)")
        self.lbl_fileinfo.pack(side="right", padx=8)

        # Paned window عمودي
        self.main_pane = tk.PanedWindow(self.root, orient=tk.VERTICAL)
        self.main_pane.pack(fill="both", expand=True)

        # محرر النص مع gutter
        self.text_frame = tk.Frame(self.main_pane)
        self.main_pane.add(self.text_frame, stretch="always")

        self.gutter = tk.Text(self.text_frame, width=4, padx=4, pady=4, takefocus=0, border=0, background="#f0f0f0", state="disabled")
        self.gutter.pack(side="left", fill="y")

        self.txt_edit = tk.Text(self.text_frame, wrap="none", undo=True, font=self.text_font)
        self.txt_edit.pack(side="left", fill="both", expand=True)

        # scrollbars
        self.text_scroll = tk.Scrollbar(self.text_frame, command=self.on_vscroll)
        self.txt_edit.config(yscrollcommand=self.text_scroll.set)
        self.text_scroll.pack(side="right", fill="y")

        self.h_scroll = tk.Scrollbar(self.root, orient="horizontal", command=self.txt_edit.xview)
        self.txt_edit.config(xscrollcommand=self.h_scroll.set)
        self.h_scroll.pack(fill="x")

        # tags للتلوين
        self.setup_tags()

        # bind events
        self.txt_edit.bind("<KeyRelease>", lambda e: (self.syntax_highlight(), self.update_status_bar(), self.update_gutter()))
        self.txt_edit.bind("<ButtonRelease>", lambda e: (self.update_status_bar(), self.update_gutter()))

        # console frame
        self.console_frame = tk.Frame(self.main_pane, height=160)
        self.main_pane.add(self.console_frame)

        console_label = tk.Label(self.console_frame, text="Output Console (Run output)", anchor="w")
        console_label.pack(fill="x")

        self.console = tk.Text(self.console_frame, height=10, bg="#111111", fg="#e6e6e6", state="disabled")
        self.console.pack(fill="both", expand=True, side="left")

        self.console_scroll = tk.Scrollbar(self.console_frame, command=self.console.yview)
        self.console_scroll.pack(side="right", fill="y")
        self.console.config(yscrollcommand=self.console_scroll.set)

        # status bar
        self.status_bar = tk.Label(self.root, text="Words: 0 | Line: 1", anchor="w")
        self.status_bar.pack(fill="x", side="bottom")

    def on_vscroll(self, *args):
        # ربط scroll بين المحرر و gutter
        self.txt_edit.yview(*args)
        try:
            self.gutter.yview(*args)
        except Exception:
            pass
        self.text_scroll.set(*args)

    # ---------- تهيئة الـ tags للتلوين ----------
    def setup_tags(self):
        self.txt_edit.tag_configure("keyword", foreground="#569CD6")
        self.txt_edit.tag_configure("string", foreground="#CE9178")
        self.txt_edit.tag_configure("number", foreground="#B5CEA8")
        self.txt_edit.tag_configure("html_tag", foreground="#D7BA7D")
        self.txt_edit.tag_configure("css_prop", foreground="#9CDCFE")
        self.txt_edit.tag_configure("js_func", foreground="#C586C0")
        self.txt_edit.tag_configure("java_keyword", foreground="#D16969")

    # ---------- إنشاء القوائم ----------
    def create_menu(self):
        menubar = tk.Menu(self.root)

        # File
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As...", command=self.save_as_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        menubar.add_cascade(label="File", menu=file_menu)

        # Tools
        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="Run", command=self.run_code, accelerator="F5")
        tools_menu.add_command(label="Stop", command=self.stop_run, accelerator="Shift+F5")
        tools_menu.add_separator()
        tools_menu.add_command(label="Search & Replace", command=self.search_replace, accelerator="Ctrl+F")
        tools_menu.add_command(label="Word Count", command=self.word_count)
        tools_menu.add_command(label="Toggle Dark Mode", command=self.toggle_dark_mode)
        menubar.add_cascade(label="Tools", menu=tools_menu)

        # Font
        font_menu = tk.Menu(menubar, tearoff=0)
        font_menu.add_command(label="Change Font Family", command=self.change_font_family)
        font_menu.add_command(label="Change Font Size", command=self.change_font_size)
        font_menu.add_command(label="Change Font Color", command=self.change_font_color)
        menubar.add_cascade(label="Font", menu=font_menu)

        # Help
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    # ---------- ربط الاختصارات ----------
    def bind_shortcuts(self):
        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-q>", lambda e: self.root.quit())
        self.root.bind("<Control-f>", lambda e: self.search_replace())
        self.root.bind("<F5>", lambda e: self.run_code())
        self.root.bind("<Shift-F5>", lambda e: self.stop_run())

    # ---------- وظائف الملفات ----------
    def new_file(self):
        if self.maybe_ask_save():
            self.txt_edit.delete("1.0", tk.END)
            self.filepath = None
            self.update_fileinfo_label()
            self.syntax_highlight()

    def open_file(self):
        if not self.maybe_ask_save():
            return
        filepath = filedialog.askopenfilename(
            filetypes=[
                ("Code & Text", "*.py *.html *.css *.js *.java *.txt"),
                ("All Files", "*.*")
            ]
        )
        if not filepath:
            return
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        self.txt_edit.delete("1.0", tk.END)
        self.txt_edit.insert(tk.END, content)
        self.filepath = filepath
        self.update_fileinfo_label()
        self.syntax_highlight()
        self.update_gutter()

    def save_file(self):
        if not self.filepath:
            return self.save_as_file()
        content = self.txt_edit.get("1.0", tk.END)
        with open(self.filepath, "w", encoding="utf-8") as f:
            f.write(content)
        messagebox.showinfo("Saved", "File saved successfully!")
        self.txt_edit.edit_modified(False)

    def save_as_file(self):
        filepath = filedialog.asksaveasfilename(defaultextension=".txt",
                                                filetypes=[("All Files", "*.*"), ("Text Files", "*.txt")])
        if not filepath:
            return None
        content = self.txt_edit.get("1.0", tk.END)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        self.filepath = filepath
        self.update_fileinfo_label()
        messagebox.showinfo("Saved", "File saved successfully!")
        self.txt_edit.edit_modified(False)
        return filepath

    def maybe_ask_save(self):
        if self.txt_edit.edit_modified():
            resp = messagebox.askyesnocancel("Save", "You have unsaved changes. Save now?")
            if resp is None:
                return False
            if resp:
                self.save_file()
        return True

    # ---------- UI helpers ----------
    def update_fileinfo_label(self):
        name = os.path.basename(self.filepath) if self.filepath else "No file"
        lang = self.detect_language()
        self.lbl_fileinfo.config(text=f"{name} — Language: {lang}")

    def update_gutter(self):
        try:
            lines = int(self.txt_edit.index('end-1c').split('.')[0])
        except Exception:
            lines = 1
        gutter_text = "\n".join(str(i) for i in range(1, lines + 1))
        self.gutter.config(state="normal")
        self.gutter.delete("1.0", tk.END)
        self.gutter.insert("1.0", gutter_text)
        self.gutter.config(state="disabled")

    # ---------- status bar ----------
    def update_status_bar_periodic(self):
        self.update_status_bar()
        self.root.after(500, self.update_status_bar_periodic)

    def update_status_bar(self):
        text = self.txt_edit.get("1.0", tk.END)
        words = len(text.split())
        try:
            line = int(self.txt_edit.index(tk.INSERT).split('.')[0])
        except Exception:
            line = 1
        self.status_bar.config(text=f"Words: {words} | Line: {line}")

    # ---------- Syntax Highlighting ----------
    def syntax_highlight(self, event=None):
        text = self.txt_edit.get("1.0", "end-1c")
        for tag in self.txt_edit.tag_names():
            self.txt_edit.tag_remove(tag, "1.0", "end")
        lang = self.detect_language()

        if lang == "python":
            for kw in keyword.kwlist:
                for match in re.finditer(rf'\b{re.escape(kw)}\b', text):
                    self.txt_edit.tag_add("keyword", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
            for match in re.finditer(r'".*?"|\'.*?\'', text):
                self.txt_edit.tag_add("string", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
            for match in re.finditer(r'\b\d+\b', text):
                self.txt_edit.tag_add("number", f"1.0+{match.start()}c", f"1.0+{match.end()}c")

        elif lang == "html":
            for match in re.finditer(r'</?[\w\s="\'-:/.]+>', text):
                self.txt_edit.tag_add("html_tag", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
            for match in re.finditer(r'".*?"|\'.*?\'', text):
                self.txt_edit.tag_add("string", f"1.0+{match.start()}c", f"1.0+{match.end()}c")

        elif lang == "css":
            for match in re.finditer(r'\b[a-zA-Z-]+\b(?=\s*:)', text):
                self.txt_edit.tag_add("css_prop", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
            for match in re.finditer(r'".*?"|\'.*?\'', text):
                self.txt_edit.tag_add("string", f"1.0+{match.start()}c", f"1.0+{match.end()}c")

        elif lang == "javascript":
            for match in re.finditer(r'\b(function|const|let|var|return|if|else|for|while|async|await)\b', text):
                self.txt_edit.tag_add("js_func", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
            for match in re.finditer(r'".*?"|\'.*?\'|`.*?`', text):
                self.txt_edit.tag_add("string", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
            for match in re.finditer(r'\b\d+\b', text):
                self.txt_edit.tag_add("number", f"1.0+{match.start()}c", f"1.0+{match.end()}c")

        elif lang == "java":
            for match in re.finditer(r'\b(public|private|protected|class|static|void|int|String|new|return|if|else)\b', text):
                self.txt_edit.tag_add("java_keyword", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
            for match in re.finditer(r'".*?"|\'.*?\'', text):
                self.txt_edit.tag_add("string", f"1.0+{match.start()}c", f"1.0+{match.end()}c")
            for match in re.finditer(r'\b\d+\b', text):
                self.txt_edit.tag_add("number", f"1.0+{match.start()}c", f"1.0+{match.end()}c")

    # ---------- detect language ----------
    def detect_language(self):
        if self.filepath:
            ext = os.path.splitext(self.filepath)[1].lower()
            if ext == ".py": return "python"
            if ext in (".html", ".htm"): return "html"
            if ext == ".css": return "css"
            if ext == ".js": return "javascript"
            if ext == ".java": return "java"
        sample = self.txt_edit.get("1.0", "1.200").lower()
        if "<html" in sample or "<!doctype" in sample: return "html"
        if "function " in sample and "console.log" in sample: return "javascript"
        if "class " in sample and "public static void main" in sample: return "java"
        if "def " in sample or "import " in sample: return "python"
        if "{" in sample and ":" in sample and ";" in sample and "}" in sample: return "javascript"
        return "python"

    # ---------- Run / Stop ----------
    def run_code(self):
        # لو في عملية شغالة
        if self.run_process and self.run_process.poll() is None:
            messagebox.showwarning("Running", "A process is already running. Stop it first.")
            return

        # لازم نحفظ الملف يدوياً قبل التشغيل (مافيش auto-save)
        if not self.filepath:
            saved = self.save_as_file()
            if not saved:
                return
        else:
            try:
                with open(self.filepath, "w", encoding="utf-8") as f:
                    f.write(self.txt_edit.get("1.0", tk.END))
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save file before run: {e}")
                return

        lang = self.detect_language()
        workdir = os.path.dirname(self.filepath) if self.filepath else os.getcwd()

        # بناء الأوامر
        cmd = None
        if lang == "python":
            cmd = [sys.executable, self.filepath]
        elif lang == "javascript":
            if not self._check_cmd_exists("node"):
                messagebox.showerror("Missing", "Node.js not found in PATH. Install Node.js to run JS.")
                return
            cmd = ["node", self.filepath]
        elif lang == "java":
            if not self._check_cmd_exists("javac") or not self._check_cmd_exists("java"):
                messagebox.showerror("Missing", "JDK (javac/java) not found in PATH. Install JDK to run Java.")
                return
            classname = os.path.splitext(os.path.basename(self.filepath))[0]
            cmd = {"javac": ["javac", self.filepath], "java": ["java", "-cp", workdir, classname]}
        else:
            messagebox.showinfo("Unsupported", f"Run not supported for detected language: {lang}")
            return

        # تنظيف الكونسل وكتابة رسالة بداية
        self.console.config(state="normal")
        self.console.delete("1.0", tk.END)
        self.console.insert(tk.END, f"Running {os.path.basename(self.filepath)} ({lang})...\n")
        self.console.see(tk.END)
        self.console.config(state="disabled")

        # تشغيل في ثريد منفصل
        self.run_thread = threading.Thread(target=self._run_worker, args=(cmd, workdir, lang), daemon=True)
        self.run_thread.start()

    def _run_worker(self, cmd, workdir, lang):
        try:
            if lang == "java":
                proc_c = subprocess.Popen(cmd["javac"], cwd=workdir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                out_c, err_c = proc_c.communicate()
                if out_c:
                    self._append_console(out_c)
                if err_c:
                    self._append_console(err_c)
                if proc_c.returncode != 0:
                    self._append_console(f"javac failed with exit code {proc_c.returncode}\n")
                    return
                proc = subprocess.Popen(cmd["java"], cwd=workdir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            else:
                proc = subprocess.Popen(cmd, cwd=workdir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

            self.run_process = proc

            # قراءة المخرجات سطراً بسطر
            while True:
                if proc.stdout:
                    line = proc.stdout.readline()
                    if line:
                        self._append_console(line)
                    elif proc.poll() is not None:
                        break
                else:
                    break

            out, err = proc.communicate()
            if out:
                self._append_console(out)
            if err:
                self._append_console(err)

            self._append_console(f"\nProcess exited with code {proc.returncode}\n")
        except Exception as e:
            self._append_console(f"Run error: {e}\n")
        finally:
            self.run_process = None

    def stop_run(self):
        if self.run_process and self.run_process.poll() is None:
            try:
                self.run_process.terminate()
                def force_kill():
                    time.sleep(2)
                    if self.run_process and self.run_process.poll() is None:
                        try:
                            self.run_process.kill()
                        except Exception:
                            pass
                threading.Thread(target=force_kill, daemon=True).start()
                self._append_console("\nProcess terminated by user.\n")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to stop process: {e}")
        else:
            messagebox.showinfo("Stop", "No running process found.")

    def _append_console(self, text):
        def inner():
            self.console.config(state="normal")
            self.console.insert(tk.END, text)
            self.console.see(tk.END)
            self.console.config(state="disabled")
        self.root.after(0, inner)

    def _check_cmd_exists(self, name):
        try:
            proc = subprocess.Popen([name, "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            proc.communicate(timeout=2)
            return proc.returncode == 0 or proc.returncode is None
        except Exception:
            return False

    # ---------- Font / Search / About ----------
    def change_font_family(self):
        new_font = simpledialog.askstring("Change Font Family", "Enter font family (e.g., Arial, Consolas):", initialvalue=self.current_font_family)
        if new_font:
            self.current_font_family = new_font
            self.text_font.config(family=new_font)

    def change_font_size(self):
        try:
            new_size = simpledialog.askinteger("Change Font Size", "Enter new font size:", initialvalue=self.current_font_size, minvalue=6, maxvalue=72)
            if new_size:
                self.current_font_size = new_size
                self.text_font.config(size=new_size)
        except Exception:
            messagebox.showerror("Error", "Invalid font size!")

    def change_font_color(self):
        color = colorchooser.askcolor(title="Choose Font Color", initialcolor=self.current_font_color)[1]
        if color:
            self.current_font_color = color
            self.txt_edit.config(fg=color)

    def search_replace(self):
        search_win = tk.Toplevel(self.root)
        search_win.title("Search & Replace")
        search_win.geometry("380x180")
        tk.Label(search_win, text="Find:").pack(pady=(6,0))
        find_entry = tk.Entry(search_win, width=50)
        find_entry.pack(pady=2)
        tk.Label(search_win, text="Replace:").pack(pady=(6,0))
        replace_entry = tk.Entry(search_win, width=50)
        replace_entry.pack(pady=2)
        def replace_text():
            find_text = find_entry.get()
            replace_text = replace_entry.get()
            content = self.txt_edit.get("1.0", tk.END)
            new_content = content.replace(find_text, replace_text)
            self.txt_edit.delete("1.0", tk.END)
            self.txt_edit.insert(tk.END, new_content)
            self.syntax_highlight()
        tk.Button(search_win, text="Replace All", command=replace_text).pack(pady=8)

    def word_count(self):
        text = self.txt_edit.get("1.0", tk.END)
        words = len(text.split())
        chars = len(text) - 1
        messagebox.showinfo("Word Count", f"Words: {words}\nCharacters: {chars}")

    def show_about(self):
        messagebox.showinfo("About", "Khater Text Editor v6.2\nRun: Python / Node / Java\nMade with Python & Tkinter by General")

    # ---------- Dark mode شامل ----------
    def toggle_dark_mode(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def apply_theme(self):
        if self.dark_mode:
            bg = DARK_BG
            panel = DARK_PANEL
            fg = DARK_FG
            console_bg = "#0b0b0b"
        else:
            bg = LIGHT_BG
            panel = LIGHT_BG
            fg = LIGHT_FG
            console_bg = "#f5f5f5"

        # نافذة وخلفيات عامة
        try:
            self.root.configure(bg=bg)
        except Exception:
            pass

        # toolbar
        try:
            self.toolbar.configure(bg=panel)
            for child in self.toolbar.winfo_children():
                try:
                    child.configure(bg=panel, fg=fg)
                except Exception:
                    pass
        except Exception:
            pass

        # محرر، gutter، كونسل، status
        try:
            self.txt_edit.configure(bg=panel, fg=self.current_font_color if not self.dark_mode else fg, insertbackground=fg)
            self.gutter.configure(bg=panel, fg=fg)
            self.console.configure(bg=console_bg, fg=fg)
            self.status_bar.configure(bg=panel, fg=fg)
            self.lbl_fileinfo.configure(bg=panel, fg=fg)
        except Exception:
            pass

        # محاولة تغيير قوائم النظام (محدود على بعض الأنظمة)
        try:
            self.root.option_add('*Menu.background', panel)
            self.root.option_add('*Menu.foreground', fg)
            self.root.option_add('*Menu.activeBackground', bg)
            self.root.option_add('*Menu.activeForeground', fg)
        except Exception:
            pass

    # ------------------ نهاية الكلاس ------------------

# ---------- نقطة التشغيل ----------
if __name__ == "__main__":
    root = tk.Tk()
    app = KhaterTextEditor(root)
    root.mainloop()

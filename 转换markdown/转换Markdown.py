#!/usr/bin/env python3
"""ToMarkDown — 文档转 Markdown 原生 GUI 工具"""
import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
OUTPUT_DIR = ROOT / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# --- 自动安装 markitdown ---
try:
    from markitdown import MarkItDown
    _md = MarkItDown()
    HAS_MD = True
except ImportError:
    HAS_MD = False


def install_markitdown():
    import subprocess
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "markitdown", "mammoth",
         "pdfminer.six", "pdfplumber", "python-pptx", "openpyxl", "xlrd", "-q"]
    )
    global HAS_MD, _md
    from markitdown import MarkItDown
    _md = MarkItDown()
    HAS_MD = True


SUPPORTED = "*.pdf *.docx *.pptx *.xlsx *.xls *.html *.htm *.epub *.ipynb *.msg *.csv *.xml *.json *.jpg *.jpeg *.png *.gif *.webp *.mp3 *.wav *.m4a *.zip *.txt *.py"


class App:
    def __init__(self, root):
        self.root = root
        root.title("ToMarkDown — 文档转 Markdown")
        root.geometry("680x520")
        root.minsize(520, 400)
        root.configure(bg="#1a1a2e")

        # Style
        self.bg = "#1a1a2e"
        self.fg = "#c8d6e5"
        self.accent = "#1565c0"
        self.green = "#1b5e20"
        self.red = "#a71d2a"

        # --- 顶部 ---
        header = tk.Label(root, text="📄 ToMarkDown",
                          font=("Segoe UI", 22, "bold"),
                          fg="#e8edf2", bg=self.bg)
        header.pack(pady=(20, 4))

        sub = tk.Label(root, text="拖拽 / 选择文件 → 一键转 Markdown",
                       font=("Segoe UI", 11), fg="#6b7d95", bg=self.bg)
        sub.pack(pady=(0, 16))

        # --- 输出目录显示 ---
        dir_frame = tk.Frame(root, bg=self.bg)
        dir_frame.pack()
        tk.Label(dir_frame, text="输出:", font=("Segoe UI", 10),
                 fg="#6b7d95", bg=self.bg).pack(side=tk.LEFT, padx=(0, 6))
        self.dir_label = tk.Label(dir_frame,
                                  text=str(OUTPUT_DIR),
                                  font=("Segoe UI", 10),
                                  fg="#64b5f6", bg=self.bg, cursor="hand2")
        self.dir_label.pack(side=tk.LEFT)
        self.dir_label.bind("<Button-1>", lambda e: os.startfile(str(OUTPUT_DIR)))

        tk.Button(dir_frame, text="📂 改目录", command=self.pick_outdir,
                  font=("Segoe UI", 9), bg="#253550", fg="#a0b5ce",
                  borderwidth=0, padx=10, pady=2, cursor="hand2",
                  activebackground="#3a4f7a").pack(side=tk.LEFT, padx=(10, 0))

        # --- 按钮行 ---
        btn_frame = tk.Frame(root, bg=self.bg)
        btn_frame.pack(pady=(16, 10))

        self.add_btn = tk.Button(btn_frame, text="📎 添加文件",
                                 command=self.add_files,
                                 font=("Segoe UI", 12),
                                 bg=self.accent, fg="#fff",
                                 borderwidth=0, padx=18, pady=8,
                                 cursor="hand2", activebackground="#1976d2")
        self.add_btn.pack(side=tk.LEFT, padx=4)

        self.folder_btn = tk.Button(btn_frame, text="📂 添加文件夹",
                                    command=self.add_folder,
                                    font=("Segoe UI", 12),
                                    bg="#253550", fg="#a0b5ce",
                                    borderwidth=0, padx=18, pady=8,
                                    cursor="hand2", activebackground="#3a4f7a")
        self.folder_btn.pack(side=tk.LEFT, padx=4)

        self.convert_btn = tk.Button(btn_frame, text="🚀 开始转换",
                                     command=self.start_convert,
                                     font=("Segoe UI", 12, "bold"),
                                     bg=self.green, fg="#fff",
                                     borderwidth=0, padx=18, pady=8,
                                     cursor="hand2", activebackground="#2e7d32",
                                     state="disabled")
        self.convert_btn.pack(side=tk.LEFT, padx=4)

        # --- 文件列表 ---
        list_label = tk.Label(root, text="待转换文件:",
                              font=("Segoe UI", 10), fg="#6b7d95", bg=self.bg)
        list_label.pack(anchor="w", padx=30, pady=(10, 2))

        self.file_listbox = tk.Listbox(root,
                                       font=("Segoe UI", 10),
                                       bg="#0f1923", fg="#c8d6e5",
                                       selectbackground="#1565c0",
                                       selectforeground="#fff",
                                       borderwidth=0, highlightthickness=0,
                                       height=8)
        self.file_listbox.pack(fill=tk.BOTH, padx=30, pady=(0, 4), expand=True)
        self.file_listbox.bind("<Delete>", lambda e: self.remove_selected())

        # 右键删除
        del_menu = tk.Menu(root, tearoff=0, bg="#1a1a2e", fg="#c8d6e5")
        del_menu.add_command(label="移除选中", command=self.remove_selected)
        del_menu.add_command(label="清空全部", command=self.clear_files)
        self.file_listbox.bind("<Button-3>",
                               lambda e: del_menu.post(e.x_root, e.y_root))

        # --- 计数 ---
        self.count_label = tk.Label(root, text="0 个文件",
                                    font=("Segoe UI", 9), fg="#4a5f78",
                                    bg=self.bg)
        self.count_label.pack(anchor="w", padx=30, pady=(0, 6))

        # --- 进度条 ---
        self.progress = ttk.Progressbar(root, mode="determinate", length=620)
        self.progress.pack(padx=30, pady=(4, 2))
        self.progress_label = tk.Label(root, text="",
                                       font=("Segoe UI", 9),
                                       fg="#6b7d95", bg=self.bg)
        self.progress_label.pack()

        # --- 结果区 ---
        self.result_text = tk.Text(root,
                                   font=("Segoe UI", 10),
                                   bg="#0f1923", fg="#c8d6e5",
                                   borderwidth=0, highlightthickness=0,
                                   height=4, state="disabled", wrap="word")
        self.result_text.pack(fill=tk.BOTH, padx=30, pady=(8, 16), expand=True)

        self.files = []

        # --- 状态栏 ---
        status_frame = tk.Frame(root, bg="#0d1b2a")
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_label = tk.Label(status_frame,
                                     text="就绪" if HAS_MD else "MarkItDown 未安装 — 点转换时自动安装",
                                     font=("Segoe UI", 8),
                                     fg="#4a5f78", bg="#0d1b2a")
        self.status_label.pack(side=tk.LEFT, padx=10, pady=3)

        if HAS_MD:
            self.log("✅ 就绪 — 添加文件后点「开始转换」")
        else:
            self.log("⚠ MarkItDown 未安装，首次转换时将自动安装")

    # --- 文件操作 ---
    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="选择要转换的文件",
            filetypes=[("所有支持的文件", SUPPORTED), ("所有文件", "*.*")]
        )
        for p in paths:
            if p not in self.files:
                self.files.append(p)
        self._refresh_list()

    def add_folder(self):
        path = filedialog.askdirectory(title="选择要转换的文件夹")
        if not path:
            return
        import glob as _g
        patterns = SUPPORTED.split()
        for pat in patterns:
            for f in _g.glob(os.path.join(path, "**", pat), recursive=True):
                if f not in self.files:
                    self.files.append(f)
        self._refresh_list()

    def remove_selected(self):
        sel = self.file_listbox.curselection()
        for i in reversed(sel):
            if i < len(self.files):
                self.files.pop(i)
        self._refresh_list()

    def clear_files(self):
        self.files.clear()
        self._refresh_list()

    def pick_outdir(self):
        path = filedialog.askdirectory(title="选择输出目录")
        if path:
            global OUTPUT_DIR
            OUTPUT_DIR = Path(path)
            self.dir_label.config(text=str(OUTPUT_DIR))
            self.log(f"输出目录 → {OUTPUT_DIR}")

    def _refresh_list(self):
        self.file_listbox.delete(0, tk.END)
        for f in self.files:
            self.file_listbox.insert(tk.END, f"  {os.path.basename(f)}")
        self.count_label.config(text=f"{len(self.files)} 个文件")
        self.convert_btn.config(state="normal" if self.files else "disabled")

    # --- 转换 ---
    def start_convert(self):
        if not self.files:
            return
        if not HAS_MD:
            self.log("⏳ 正在安装 MarkItDown...")
            self.status_label.config(text="安装中...")
            try:
                install_markitdown()
                self.log("✅ 安装完成")
                self.status_label.config(text="就绪")
            except Exception as e:
                self.log(f"❌ 安装失败: {e}")
                messagebox.showerror("安装失败",
                                     f"请手动运行:\npip install markitdown mammoth pdfminer.six pdfplumber python-pptx\n\n{e}")
                return

        total = len(self.files)
        self.progress["maximum"] = total
        self.progress["value"] = 0
        self.progress_label.config(text=f"0 / {total}")
        self.convert_btn.config(state="disabled")
        self.add_btn.config(state="disabled")
        self.folder_btn.config(state="disabled")

        ok_count = 0
        fail_count = 0

        def convert_one(i, path):
            nonlocal ok_count, fail_count
            fname = os.path.basename(path)
            try:
                result = _md.convert(path)
                md_text = result.text_content

                stem = Path(fname).stem
                for ch in r'<>:"/\|?*':
                    stem = stem.replace(ch, "_")
                if not stem.strip():
                    stem = "converted"
                out_name = stem + ".md"
                out_path = OUTPUT_DIR / out_name
                OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
                out_path.write_text(md_text, encoding="utf-8")

                self.log(f"✅ {fname} → {out_name}  ({len(md_text)} 字符)")
                os.startfile(str(out_path))
                ok_count += 1
            except Exception as e:
                self.log(f"❌ {fname}  {e}")
                fail_count += 1

            # 更新进度
            self.root.after(0, self._update_progress, i + 1, total, ok_count, fail_count)

        # 在线程中逐个转换
        def run():
            for idx, fpath in enumerate(self.files):
                convert_one(idx, fpath)
            self.root.after(0, self._done)

        threading.Thread(target=run, daemon=True).start()

    def _update_progress(self, done, total, ok, fail):
        self.progress["value"] = done
        self.progress_label.config(text=f"{done} / {total}  —  ✅ {ok}  ❌ {fail}")

    def _done(self):
        self.convert_btn.config(state="normal")
        self.add_btn.config(state="normal")
        self.folder_btn.config(state="normal")
        self.log("─" * 50)
        self.log(f"📁 输出目录: {OUTPUT_DIR}")
        self.log("💡 转换完的文件已自动打开。点击上方蓝色路径打开文件夹。")

    def log(self, msg):
        self.result_text.config(state="normal")
        self.result_text.insert(tk.END, msg + "\n")
        self.result_text.see(tk.END)
        self.result_text.config(state="disabled")


def main():
    global HAS_MD
    # 首次启动时先尝试安装
    if not HAS_MD:
        print("MarkItDown 未安装，正在自动安装...")
        try:
            install_markitdown()
            print("安装成功!")
        except Exception as e:
            print(f"安装失败: {e}")
            print("将打开 GUI，点「开始转换」时再试。")

    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()

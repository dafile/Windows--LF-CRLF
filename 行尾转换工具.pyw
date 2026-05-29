# -*- coding: utf-8 -*-
"""
行尾符号转换工具
将文件从LF转换为CRLF格式
支持自定义文件扩展名
"""

import os
import sys
import glob
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

class LineEndingConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("行尾符号转换工具")
        self.root.geometry("700x550")
        self.root.resizable(True, True)

        # 设置图标（如果有的话）
        try:
            self.root.iconbitmap("icon.ico")
        except:
            pass

        self.files = []
        self.setup_ui()

    def setup_ui(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ===== 顶部：选择区域 =====
        top_frame = ttk.LabelFrame(main_frame, text="选择文件", padding="10")
        top_frame.pack(fill=tk.X, pady=(0, 10))

        # 按钮行
        btn_frame = ttk.Frame(top_frame)
        btn_frame.pack(fill=tk.X)

        ttk.Button(btn_frame, text="选择文件", command=self.select_files).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="选择目录", command=self.select_directory).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="清空列表", command=self.clear_list).pack(side=tk.LEFT, padx=(0, 20))

        # 扩展名设置
        ext_frame = ttk.Frame(top_frame)
        ext_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Label(ext_frame, text="文件扩展名:").pack(side=tk.LEFT)

        self.ext_var = tk.StringVar(value=".bat, .ps1, .cmd, .vbs")
        ext_entry = ttk.Entry(ext_frame, textvariable=self.ext_var, width=40)
        ext_entry.pack(side=tk.LEFT, padx=(5, 5))

        ttk.Label(ext_frame, text="(用逗号分隔)").pack(side=tk.LEFT)

        # ===== 中部：文件列表 =====
        list_frame = ttk.LabelFrame(main_frame, text="文件列表", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 文件列表
        columns = ("文件名", "路径", "状态", "当前格式")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="extended")

        self.tree.heading("文件名", text="文件名")
        self.tree.heading("路径", text="路径")
        self.tree.heading("状态", text="状态")
        self.tree.heading("当前格式", text="当前格式")

        self.tree.column("文件名", width=120)
        self.tree.column("路径", width=300)
        self.tree.column("状态", width=80)
        self.tree.column("当前格式", width=80)

        # 滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # ===== 底部：操作区 =====
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.pack(fill=tk.X)

        # 统计信息
        self.status_var = tk.StringVar(value="就绪 | 共 0 个文件")
        ttk.Label(bottom_frame, textvariable=self.status_var).pack(side=tk.LEFT)

        # 转换按钮
        convert_btn = ttk.Button(bottom_frame, text="转换为 CRLF", command=self.convert_files)
        convert_btn.pack(side=tk.RIGHT, padx=(5, 0))

        # 右键菜单
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="移除选中", command=self.remove_selected)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="全选", command=self.select_all)

        self.tree.bind("<Button-3>", self.show_context_menu)

    def get_extensions(self):
        """获取扩展名列表"""
        ext_str = self.ext_var.get()
        exts = [e.strip() for e in ext_str.split(",") if e.strip()]
        # 确保扩展名以.开头
        result = []
        for ext in exts:
            if not ext.startswith("."):
                ext = "." + ext
            result.append(ext.lower())
        return result

    def select_files(self):
        """选择文件"""
        exts = self.get_extensions()
        filetypes = [("所有支持的文件", "*" + " *".join(exts)), ("所有文件", "*.*")]

        files = filedialog.askopenfilenames(filetypes=filetypes)
        if files:
            self.add_files(files)

    def select_directory(self):
        """选择目录"""
        directory = filedialog.askdirectory()
        if directory:
            exts = self.get_extensions()
            files = []
            for ext in exts:
                files.extend(glob.glob(os.path.join(directory, "**", "*" + ext), recursive=True))
            self.add_files(files)

    def add_files(self, files):
        """添加文件到列表"""
        for f in files:
            f = os.path.abspath(f)
            if f not in [item[0] for item in self.files]:
                # 检测当前行尾格式
                line_ending = self.detect_line_ending(f)
                self.files.append((f, line_ending))

                # 添加到树形视图
                filename = os.path.basename(f)
                path = os.path.dirname(f)
                status = "待转换" if line_ending == "LF" else "已是CRLF"

                self.tree.insert("", tk.END, values=(filename, path, status, line_ending))

        self.update_status()

    def detect_line_ending(self, filepath):
        """检测文件的行尾格式"""
        try:
            with open(filepath, "rb") as f:
                content = f.read()

            if b"\r\n" in content:
                return "CRLF"
            elif b"\n" in content:
                return "LF"
            else:
                return "无换行"
        except:
            return "未知"

    def clear_list(self):
        """清空文件列表"""
        self.files.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.update_status()

    def remove_selected(self):
        """移除选中的文件"""
        selected = self.tree.selection()
        for item in selected:
            values = self.tree.item(item, "values")
            filepath = os.path.join(values[1], values[0])
            self.files = [(f, e) for f, e in self.files if os.path.abspath(filepath) != f]
            self.tree.delete(item)
        self.update_status()

    def select_all(self):
        """全选"""
        for item in self.tree.get_children():
            self.tree.selection_add(item)

    def show_context_menu(self, event):
        """显示右键菜单"""
        try:
            self.tree.selection_set(self.tree.identify_row(event.y))
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def convert_files(self):
        """转换文件"""
        if not self.files:
            messagebox.showwarning("提示", "没有要转换的文件！")
            return

        # 筛选出需要转换的文件
        to_convert = [(f, e) for f, e in self.files if e == "LF"]

        if not to_convert:
            messagebox.showinfo("提示", "所有文件都已是CRLF格式，无需转换！")
            return

        # 确认转换
        if not messagebox.askyesno("确认", f"确定要转换 {len(to_convert)} 个文件吗？\n\n注意：此操作会修改原文件！"):
            return

        # 执行转换
        success = 0
        failed = 0
        errors = []

        for filepath, _ in to_convert:
            try:
                with open(filepath, "rb") as f:
                    content = f.read()

                # 转换 LF 到 CRLF
                content = content.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")

                with open(filepath, "wb") as f:
                    f.write(content)

                success += 1

                # 更新列表状态
                for item in self.tree.get_children():
                    values = self.tree.item(item, "values")
                    if os.path.join(values[1], values[0]) == filepath:
                        self.tree.item(item, values=(values[0], values[1], "已转换", "CRLF"))
                        break

                # 更新内部列表
                self.files = [(f, "CRLF" if f == filepath else e) for f, e in self.files]

            except Exception as e:
                failed += 1
                errors.append(f"{os.path.basename(filepath)}: {str(e)}")

        # 显示结果
        msg = f"转换完成！\n\n成功: {success} 个\n失败: {failed} 个"
        if errors:
            msg += "\n\n失败详情:\n" + "\n".join(errors[:5])
            if len(errors) > 5:
                msg += f"\n...还有 {len(errors) - 5} 个"

        messagebox.showinfo("转换结果", msg)
        self.update_status()

    def update_status(self):
        """更新状态栏"""
        total = len(self.files)
        lf_count = len([e for _, e in self.files if e == "LF"])
        crlf_count = len([e for _, e in self.files if e == "CRLF"])

        self.status_var.set(f"共 {total} 个文件 | 待转换: {lf_count} | 已是CRLF: {crlf_count}")


def main():
    root = tk.Tk()
    app = LineEndingConverter(root)
    root.mainloop()


if __name__ == "__main__":
    main()

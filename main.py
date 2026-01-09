import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import sys
import os
import json
import threading
from pathlib import Path

# 导入你写的模块
try:
    import DataShrink
    import FormatConversion
except ImportError:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("错误", "找不到核心脚本！\n请确保 DataShrink.py 和 FormatConversion.py 与本程序在同一目录下。")
    sys.exit()

# 配置文件名称
CONFIG_FILE = "config.json"


class PrintRedirector:
    """重定向 print 输出到 GUI 的文本框"""

    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, str_msg):
        try:
            self.text_widget.config(state='normal')
            self.text_widget.insert(tk.END, str_msg)
            self.text_widget.see(tk.END)
            self.text_widget.config(state='disabled')
        except:
            pass

    def flush(self):
        pass


class DataToolApp:
    def __init__(self, root):
        self.root = root
        self.root.title("数据集处理工具箱")
        self.root.geometry("600x600")

        # 1. 加载配置 (在界面构建前加载，以便设置默认值)
        self.config_data = self.load_config()

        # 还原标准输出以便恢复
        self.original_stdout = sys.stdout

        # 主容器
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 创建选项卡控件
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # --- Tab 1: 数据集瘦身 ---
        self.tab_shrink = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_shrink, text='📉 数据集瘦身')
        self.setup_shrink_tab()

        # --- Tab 2: 格式转换 ---
        self.tab_convert = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_convert, text='🔄 格式转换')
        self.setup_convert_tab()

        # --- 日志输出区域 ---
        log_frame = ttk.LabelFrame(main_frame, text="运行日志", padding="5")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        self.log_text = scrolledtext.ScrolledText(log_frame, height=10, state='disabled', font=("Consolas", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # 重定向输出
        sys.stdout = PrintRedirector(self.log_text)

        # 2. 绑定关闭窗口事件，用于保存配置
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def load_config(self):
        """读取配置文件"""
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def on_close(self):
        """关闭程序时保存配置"""
        config = {
            # 保存 Tab 1 的设置
            "shrink_input": self.shrink_input_path.get(),
            "shrink_output_dir": self.shrink_output_dir.get(),
            "shrink_percent": self.shrink_percent.get(),
            "shrink_method": self.shrink_method.get(),

            # 保存 Tab 2 的设置
            "convert_input": self.convert_input_path.get(),
            "convert_output_dir": self.convert_output_dir.get(),
            "convert_fmt": self.convert_target_fmt.get()
        }

        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置失败: {e}")

        # 销毁窗口退出
        self.root.destroy()

    def setup_shrink_tab(self):
        frame = ttk.Frame(self.tab_shrink, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # 读取配置中的默认值
        default_input = self.config_data.get("shrink_input", "")
        default_output = self.config_data.get("shrink_output_dir", "")
        default_percent = self.config_data.get("shrink_percent", 10.0)
        default_method = self.config_data.get("shrink_method", "random")

        # 文件选择
        ttk.Label(frame, text="选择数据文件:").grid(row=0, column=0, sticky="w")
        self.shrink_input_path = tk.StringVar(value=default_input)
        ttk.Entry(frame, textvariable=self.shrink_input_path, width=40).grid(row=1, column=0, pady=5)
        ttk.Button(frame, text="浏览...", command=lambda: self.select_file(self.shrink_input_path)).grid(row=1,
                                                                                                         column=1,
                                                                                                         padx=5)

        # 输出目录
        ttk.Label(frame, text="输出目录 (可选，默认同源):").grid(row=2, column=0, sticky="w", pady=(15, 0))
        self.shrink_output_dir = tk.StringVar(value=default_output)
        ttk.Entry(frame, textvariable=self.shrink_output_dir, width=40).grid(row=3, column=0, pady=5)
        ttk.Button(frame, text="选择文件夹...", command=lambda: self.select_dir(self.shrink_output_dir)).grid(row=3,
                                                                                                              column=1,
                                                                                                              padx=5)

        # 参数设置
        params_frame = ttk.LabelFrame(frame, text="采样设置", padding=10)
        params_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=15)

        # 百分比
        ttk.Label(params_frame, text="保留百分比 (0-100%):").grid(row=0, column=0, sticky="w")
        self.shrink_percent = tk.DoubleVar(value=default_percent)
        scale = ttk.Scale(params_frame, from_=1, to=100, orient=tk.HORIZONTAL, variable=self.shrink_percent)
        scale.grid(row=0, column=1, sticky="ew", padx=10)
        ttk.Label(params_frame, textvariable=self.shrink_percent).grid(row=0, column=2)

        # 方法
        ttk.Label(params_frame, text="采样方法:").grid(row=1, column=0, sticky="w", pady=10)
        self.shrink_method = tk.StringVar(value=default_method)
        method_cb = ttk.Combobox(params_frame, textvariable=self.shrink_method, state="readonly")
        method_cb['values'] = ('random', 'head', 'tail', 'systematic')
        method_cb.grid(row=1, column=1, sticky="w", padx=10)

        # 运行按钮
        ttk.Button(frame, text="🚀 开始瘦身", command=self.run_shrink_thread).grid(row=5, column=0, columnspan=2,
                                                                                  pady=20, sticky="ew")

    def setup_convert_tab(self):
        frame = ttk.Frame(self.tab_convert, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # 读取配置中的默认值
        default_input = self.config_data.get("convert_input", "")
        default_output = self.config_data.get("convert_output_dir", "")
        default_fmt = self.config_data.get("convert_fmt", "csv")

        # 文件选择
        ttk.Label(frame, text="选择数据文件:").grid(row=0, column=0, sticky="w")
        self.convert_input_path = tk.StringVar(value=default_input)
        ttk.Entry(frame, textvariable=self.convert_input_path, width=40).grid(row=1, column=0, pady=5)
        ttk.Button(frame, text="浏览...", command=lambda: self.select_file(self.convert_input_path)).grid(row=1,
                                                                                                          column=1,
                                                                                                          padx=5)

        # 输出目录
        ttk.Label(frame, text="输出目录 (可选，默认同源):").grid(row=2, column=0, sticky="w", pady=(15, 0))
        self.convert_output_dir = tk.StringVar(value=default_output)
        ttk.Entry(frame, textvariable=self.convert_output_dir, width=40).grid(row=3, column=0, pady=5)
        ttk.Button(frame, text="选择文件夹...", command=lambda: self.select_dir(self.convert_output_dir)).grid(row=3,
                                                                                                               column=1,
                                                                                                               padx=5)

        # 目标格式
        ttk.Label(frame, text="转换为格式:").grid(row=4, column=0, sticky="w", pady=15)
        self.convert_target_fmt = tk.StringVar(value=default_fmt)
        fmt_cb = ttk.Combobox(frame, textvariable=self.convert_target_fmt, state="readonly")
        fmt_cb['values'] = ('csv', 'xlsx', 'json', 'parquet')
        fmt_cb.grid(row=5, column=0, sticky="w")

        # 运行按钮
        ttk.Button(frame, text="🔄 开始转换", command=self.run_convert_thread).grid(row=6, column=0, columnspan=2,
                                                                                   pady=30, sticky="ew")

    # --- 辅助函数 ---
    def select_file(self, str_var):
        current = str_var.get()
        initial_dir = os.path.dirname(current) if current and os.path.exists(current) else None

        filename = filedialog.askopenfilename(
            initialdir=initial_dir,
            filetypes=[("Data Files", "*.csv *.xlsx *.xls *.parquet *.json *.pkl")]
        )
        if filename:
            str_var.set(filename)

    def select_dir(self, str_var):
        current = str_var.get()
        initial_dir = current if current and os.path.exists(current) else None

        dirname = filedialog.askdirectory(initialdir=initial_dir)
        if dirname:
            str_var.set(dirname)

    def get_output_path(self, input_file, output_dir_str, suffix=None, ext=None):
        """构建输出路径"""
        input_path = Path(input_file)

        # 确定目录
        if output_dir_str and output_dir_str.strip():
            directory = Path(output_dir_str)
        else:
            directory = input_path.parent

        # 确定文件名
        name = input_path.stem
        if suffix:
            name += suffix

        target_ext = ext if ext else input_path.suffix
        if not target_ext.startswith('.'):
            target_ext = '.' + target_ext

        return directory / (name + target_ext)

    # --- 逻辑执行 ---
    def run_shrink_thread(self):
        threading.Thread(target=self.do_shrink, daemon=True).start()

    def do_shrink(self):
        input_file = self.shrink_input_path.get()
        if not input_file:
            print("❌ 错误: 请先选择文件")
            return

        try:
            percent = self.shrink_percent.get()
            method = self.shrink_method.get()
            output_dir = self.shrink_output_dir.get()

            output_path = self.get_output_path(input_file, output_dir, suffix=f"_shrunk_{int(percent)}pct")

            DataShrink.shrink_data(
                file_path=input_file,
                percent=percent,
                output_path=str(output_path),
                method=method
            )
            print("✅ 任务全部完成！")
            messagebox.showinfo("成功", f"处理完成！\n文件已保存至: {output_path}")

        except Exception as e:
            print(f"❌ 发生错误: {str(e)}")
            messagebox.showerror("错误", str(e))

    def run_convert_thread(self):
        threading.Thread(target=self.do_convert, daemon=True).start()

    def do_convert(self):
        input_file = self.convert_input_path.get()
        if not input_file:
            print("❌ 错误: 请先选择文件")
            return

        try:
            target_fmt = self.convert_target_fmt.get()
            output_dir = self.convert_output_dir.get()

            output_path = self.get_output_path(input_file, output_dir, ext=target_fmt)

            FormatConversion.convert_file(
                input_file=input_file,
                output_format=target_fmt,
                output_file=str(output_path)
            )
            print("✅ 任务全部完成！")
            messagebox.showinfo("成功", f"转换完成！\n文件已保存至: {output_path}")

        except Exception as e:
            print(f"❌ 发生错误: {str(e)}")
            messagebox.showerror("错误", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = DataToolApp(root)
    root.mainloop()
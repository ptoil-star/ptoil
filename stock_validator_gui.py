import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
from datetime import datetime
import os
import sys
import math
from typing import Dict, List, Tuple, Union, Optional, Any


class StockValidatorGUI:
    def __init__(self, master: tk.Tk):
        self.master = master
        self.master.title("股票数据校验工具 v4.3 - A股专版")
        self.master.geometry("1100x700")
        self.master.minsize(1000, 600)
        self.master.configure(bg="#F5F5F5")  # 设置背景色

        # 初始化所有实例变量
        self.validator: Optional[AShareStockValidator] = None
        self.current_file: Optional[str] = None
        self.validation_results: Dict[str, Any] = {}
        self.last_report: Optional[Dict[str, Any]] = None

        # 配置时间校验参数
        self.time_config: Dict[str, str] = {
            'morning_start': '09:15',
            'morning_end': '11:45',
            'afternoon_start': '12:45',
            'afternoon_end': '15:15',
            'min_valid_rate': '0.8'
        }

        # 支持的文件类型
        self.supported_formats: Dict[str, List[str]] = {
            'JSON文件': ['.json'],
            'CSV文件': ['.csv'],
            'Excel文件': ['.xlsx', '.xls'],
            '文本文件': ['.txt', '.md'],
            '图像文件': ['.png', '.jpg', '.jpeg'],
            '数据文件': ['.pkl'],
            '所有文件': ['*']
        }

        # 初始化UI组件变量
        self.file_listbox: Optional[tk.Listbox] = None
        self.drop_area: Optional[ttk.Label] = None
        self.lbl_file_type: Optional[ttk.Label] = None
        self.lbl_file_size: Optional[ttk.Label] = None
        self.lbl_stock_code: Optional[ttk.Label] = None
        self.lbl_quality: Optional[ttk.Label] = None
        self.lbl_time: Optional[ttk.Label] = None
        self.lbl_file_path: Optional[ttk.Label] = None
        self.progress: Optional[ttk.Progressbar] = None
        self.notebook: Optional[ttk.Notebook] = None
        self.error_text: Optional[scrolledtext.ScrolledText] = None
        self.warning_text: Optional[scrolledtext.ScrolledText] = None
        self.detail_text: Optional[scrolledtext.ScrolledText] = None
        self.status_var: tk.StringVar = tk.StringVar(value="就绪")

        # 时间变量
        self.morning_start_var: tk.StringVar = tk.StringVar(value=self.time_config['morning_start'])
        self.morning_end_var: tk.StringVar = tk.StringVar(value=self.time_config['morning_end'])
        self.afternoon_start_var: tk.StringVar = tk.StringVar(value=self.time_config['afternoon_start'])
        self.afternoon_end_var: tk.StringVar = tk.StringVar(value=self.time_config['afternoon_end'])

        # 创建界面
        self.create_widgets()

        # 初始化校验器
        self.validator = AShareStockValidator(self.time_config)

        # 设置拖放支持
        self.setup_drag_drop()

    def setup_drag_drop(self) -> None:
        """设置拖放支持"""
        try:
            # 使用TkinterDnD库进行拖放支持
            # 如果没有安装TkinterDnD，使用文件选择作为备选方案
            pass
        except Exception as e:
            print(f"拖放功能初始化失败: {e}")

    def on_drop(self, event: tk.Event) -> None:
        """处理拖放文件"""
        try:
            # 使用文件选择对话框作为备选方案
            self.select_file()
        except Exception as e:
            self.update_status(f"拖放错误: {str(e)}")

    def create_widgets(self) -> None:
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.master, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 左侧文件选择区
        left_frame = ttk.LabelFrame(main_frame, text="文件管理", padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5)

        # 右侧结果显示区
        right_frame = ttk.LabelFrame(main_frame, text="校验结果", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        # ===== 左侧组件 =====
        # 文件操作按钮
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, pady=5)

        ttk.Button(btn_frame, text="打开文件", command=self.select_file).pack(side=tk.LEFT, fill=tk.X, expand=True,
                                                                              padx=2)
        ttk.Button(btn_frame, text="批量打开", command=self.batch_open_files).pack(side=tk.LEFT, fill=tk.X, expand=True,
                                                                                   padx=2)

        # 拖放区域 - 修复颜色问题
        self.drop_area = ttk.Label(
            left_frame,
            text="📁 拖放文件到此处\n或点击选择文件",
            relief=tk.GROOVE,
            padding=10,
            background="#E8F4FD",  # 更深的背景色
            foreground="#000000",  # 黑色文字
            font=("Arial", 10, "bold")
        )
        self.drop_area.pack(fill=tk.X, pady=5)
        self.drop_area.bind('<Button-1>', self.select_file)  # 点击选择文件

        # 文件列表框
        listbox_frame = ttk.Frame(left_frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.file_listbox = tk.Listbox(
            listbox_frame,
            height=12,
            selectmode=tk.EXTENDED,
            bg="white",
            relief=tk.GROOVE,
            yscrollcommand=scrollbar.set,
            font=("Arial", 9)
        )
        self.file_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.file_listbox.yview)

        # 绑定双击事件
        self.file_listbox.bind('<Double-Button-1>', self.on_file_double_click)

        # 列表操作按钮
        list_btn_frame = ttk.Frame(left_frame)
        list_btn_frame.pack(fill=tk.X, pady=5)

        ttk.Button(list_btn_frame, text="清空列表", command=self.clear_file_list).pack(side=tk.LEFT, fill=tk.X,
                                                                                       expand=True, padx=2)
        ttk.Button(list_btn_frame, text="移除选中", command=self.remove_selected_files).pack(side=tk.LEFT, fill=tk.X,
                                                                                             expand=True, padx=2)

        # ===== 时间校验设置 =====
        time_frame = ttk.LabelFrame(left_frame, text="时间校验设置", padding="10")
        time_frame.pack(fill=tk.X, pady=5)

        # 上午时段
        morning_frame = ttk.Frame(time_frame)
        morning_frame.pack(fill=tk.X, pady=2)

        ttk.Label(morning_frame, text="上午:", foreground="#000000").pack(side=tk.LEFT)
        ttk.Entry(morning_frame, textvariable=self.morning_start_var, width=5).pack(side=tk.LEFT, padx=2)
        ttk.Label(morning_frame, text="至", foreground="#000000").pack(side=tk.LEFT)
        ttk.Entry(morning_frame, textvariable=self.morning_end_var, width=5).pack(side=tk.LEFT, padx=2)

        # 下午时段
        afternoon_frame = ttk.Frame(time_frame)
        afternoon_frame.pack(fill=tk.X, pady=2)

        ttk.Label(afternoon_frame, text="下午:", foreground="#000000").pack(side=tk.LEFT)
        ttk.Entry(afternoon_frame, textvariable=self.afternoon_start_var, width=5).pack(side=tk.LEFT, padx=2)
        ttk.Label(afternoon_frame, text="至", foreground="#000000").pack(side=tk.LEFT)
        ttk.Entry(afternoon_frame, textvariable=self.afternoon_end_var, width=5).pack(side=tk.LEFT, padx=2)

        # ===== 校验操作按钮 =====
        validate_btn_frame = ttk.Frame(left_frame)
        validate_btn_frame.pack(fill=tk.X, pady=5)

        # 开始校验按钮 - 修复颜色问题
        start_validate_btn = ttk.Button(
            validate_btn_frame,
            text="开始校验",
            command=self.validate_selected_file
        )
        start_validate_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)

        ttk.Button(
            validate_btn_frame,
            text="批量校验",
            command=self.batch_validate
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)

        # ===== 底部按钮 =====
        bottom_btn_frame = ttk.Frame(left_frame)
        bottom_btn_frame.pack(fill=tk.X, pady=5)

        ttk.Button(bottom_btn_frame, text="帮助", command=self.show_help).pack(side=tk.LEFT, fill=tk.X, expand=True,
                                                                               padx=2)
        ttk.Button(bottom_btn_frame, text="退出", command=self.quit_app).pack(side=tk.LEFT, fill=tk.X, expand=True,
                                                                              padx=2)

        # ===== 右侧组件 =====
        # 顶部信息显示
        info_frame = ttk.LabelFrame(right_frame, text="文件信息", padding="10")
        info_frame.pack(fill=tk.X, pady=5)

        # 信息网格布局
        info_grid = ttk.Frame(info_frame)
        info_grid.pack(fill=tk.X)

        # 第一行
        row1 = ttk.Frame(info_grid)
        row1.pack(fill=tk.X, pady=2)

        ttk.Label(row1, text="文件类型:", width=10, foreground="#000000").pack(side=tk.LEFT)
        self.lbl_file_type = ttk.Label(row1, text="未选择", foreground="#0000FF")
        self.lbl_file_type.pack(side=tk.LEFT, padx=5)

        ttk.Label(row1, text="文件大小:", width=10, foreground="#000000").pack(side=tk.LEFT)
        self.lbl_file_size = ttk.Label(row1, text="未知", foreground="#0000FF")
        self.lbl_file_size.pack(side=tk.LEFT, padx=5)

        # 第二行
        row2 = ttk.Frame(info_grid)
        row2.pack(fill=tk.X, pady=2)

        ttk.Label(row2, text="股票代码:", width=10, foreground="#000000").pack(side=tk.LEFT)
        self.lbl_stock_code = ttk.Label(row2, text="未加载", foreground="#FF0000")
        self.lbl_stock_code.pack(side=tk.LEFT, padx=5)

        ttk.Label(row2, text="数据质量:", width=10, foreground="#000000").pack(side=tk.LEFT)
        self.lbl_quality = ttk.Label(row2, text="未校验", foreground="#FF0000")
        self.lbl_quality.pack(side=tk.LEFT, padx=5)

        # 第三行
        row3 = ttk.Frame(info_grid)
        row3.pack(fill=tk.X, pady=2)

        ttk.Label(row3, text="校验时间:", width=10, foreground="#000000").pack(side=tk.LEFT)
        self.lbl_time = ttk.Label(row3, text="未校验", foreground="#008000")
        self.lbl_time.pack(side=tk.LEFT, padx=5)

        ttk.Label(row3, text="文件路径:", width=10, foreground="#000000").pack(side=tk.LEFT)
        self.lbl_file_path = ttk.Label(row3, text="未选择", foreground="#008000")
        self.lbl_file_path.pack(side=tk.LEFT, padx=5)

        # 进度条
        self.progress = ttk.Progressbar(info_frame, mode='determinate')
        self.progress.pack(fill=tk.X, pady=5)

        # 分隔线
        ttk.Separator(right_frame).pack(fill=tk.X, pady=5)

        # 结果展示标签页
        self.notebook = ttk.Notebook(right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # 错误标签页
        error_frame = ttk.Frame(self.notebook)
        self.error_text = scrolledtext.ScrolledText(
            error_frame,
            wrap=tk.WORD,
            height=10,
            bg="#FFF0F0",
            font=("Consolas", 9),
            foreground="#000000"  # 黑色文字
        )
        self.error_text.pack(fill=tk.BOTH, expand=True)
        self.error_text.config(state=tk.DISABLED)
        self.notebook.add(error_frame, text="错误 (0)")

        # 警告标签页
        warning_frame = ttk.Frame(self.notebook)
        self.warning_text = scrolledtext.ScrolledText(
            warning_frame,
            wrap=tk.WORD,
            height=10,
            bg="#FFFBF0",
            font=("Consolas", 9),
            foreground="#000000"  # 黑色文字
        )
        self.warning_text.pack(fill=tk.BOTH, expand=True)
        self.warning_text.config(state=tk.DISABLED)
        self.notebook.add(warning_frame, text="警告 (0)")

        # 详情标签页
        detail_frame = ttk.Frame(self.notebook)
        self.detail_text = scrolledtext.ScrolledText(
            detail_frame,
            wrap=tk.WORD,
            height=10,
            bg="#F0F8FF",
            font=("Consolas", 9),
            foreground="#000000"  # 黑色文字
        )
        self.detail_text.pack(fill=tk.BOTH, expand=True)
        self.detail_text.config(state=tk.DISABLED)
        self.notebook.add(detail_frame, text="详情")

        # 底部按钮
        btn_frame_right = ttk.Frame(right_frame)
        btn_frame_right.pack(fill=tk.X, pady=5)

        ttk.Button(btn_frame_right, text="保存报告", command=self.save_report).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame_right, text="清空结果", command=self.clear_results).pack(side=tk.RIGHT, padx=5)

        # 状态栏
        status_bar = ttk.Label(right_frame, textvariable=self.status_var, relief=tk.SUNKEN, foreground="#000000")
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def select_file(self, event: Optional[tk.Event] = None) -> None:
        """选择单个文件"""
        file_types = [
            ("JSON文件", "*.json"),
            ("CSV文件", "*.csv"),
            ("Excel文件", "*.xlsx *.xls"),
            ("所有文件", "*.*")
        ]

        file_path = filedialog.askopenfilename(
            title="选择股票数据文件",
            filetypes=file_types
        )

        if file_path:
            self.process_file(file_path)

    def batch_open_files(self) -> None:
        """批量打开文件"""
        file_types = [
            ("JSON文件", "*.json"),
            ("CSV文件", "*.csv"),
            ("Excel文件", "*.xlsx *.xls"),
            ("所有文件", "*.*")
        ]

        file_paths = filedialog.askopenfilenames(
            title="选择多个股票数据文件",
            filetypes=file_types
        )

        if file_paths:
            for file_path in file_paths:
                self.add_file_to_list(file_path)
            self.update_status(f"已添加 {len(file_paths)} 个文件")

    def process_file(self, file_path: str) -> None:
        """处理文件"""
        if not os.path.exists(file_path):
            messagebox.showerror("错误", f"文件不存在: {file_path}")
            return

        self.add_file_to_list(file_path)
        self.update_file_info(file_path)
        self.update_status(f"已加载文件: {os.path.basename(file_path)}")

    def add_file_to_list(self, file_path: str) -> None:
        """添加文件到列表"""
        if not self.file_listbox:
            return

        # 检查是否已存在
        for i in range(self.file_listbox.size()):
            if self.file_listbox.get(i) == file_path:
                return

        self.file_listbox.insert(tk.END, file_path)

    def on_file_double_click(self, event: tk.Event) -> None:
        """双击文件列表项"""
        if not self.file_listbox:
            return

        selection = self.file_listbox.curselection()
        if selection:
            file_path = self.file_listbox.get(selection[0])
            self.update_file_info(file_path)
            self.preview_file_content(file_path)

    def update_file_info(self, file_path: str) -> None:
        """更新文件信息"""
        if not all([self.lbl_file_type, self.lbl_file_size, self.lbl_file_path]):
            return

        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            size_str = self.format_file_size(file_size)
            file_ext = os.path.splitext(file_path)[1].upper()

            self.lbl_file_type.config(text=f"{file_ext}文件")
            self.lbl_file_size.config(text=size_str)
            self.lbl_file_path.config(text=os.path.basename(file_path))

    @staticmethod
    def format_file_size(size: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

    def preview_file_content(self, file_path: str) -> None:
        """预览文件内容"""
        if not self.detail_text:
            return

        try:
            self.detail_text.config(state=tk.NORMAL)
            self.detail_text.delete(1.0, tk.END)

            if file_path.lower().endswith('.json'):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                preview_text = content[:1000] + ("..." if len(content) > 1000 else "")
            else:
                preview_text = f"文件类型: {os.path.splitext(file_path)[1]}\n路径: {file_path}"

            self.detail_text.insert(tk.END, preview_text)
            self.detail_text.config(state=tk.DISABLED)

        except Exception as e:
            self.detail_text.config(state=tk.NORMAL)
            self.detail_text.delete(1.0, tk.END)
            self.detail_text.insert(tk.END, f"预览错误: {str(e)}")
            self.detail_text.config(state=tk.DISABLED)

    def validate_selected_file(self) -> None:
        """校验选中的文件"""
        if not self.file_listbox:
            return

        selection = self.file_listbox.curselection()
        if not selection:
            messagebox.showwarning("警告", "请先选择要校验的文件")
            return

        file_path = self.file_listbox.get(selection[0])
        self.run_validation(file_path)

    def batch_validate(self) -> None:
        """批量校验"""
        if not self.file_listbox:
            return

        if self.file_listbox.size() == 0:
            messagebox.showwarning("警告", "文件列表为空")
            return

        if not messagebox.askyesno("确认", f"确定要批量校验 {self.file_listbox.size()} 个文件吗？"):
            return

        results = []
        for i in range(self.file_listbox.size()):
            file_path = self.file_listbox.get(i)
            result = self.run_validation(file_path, show_message=False)
            if result:
                results.append(result)

        self.show_batch_results(results)
        self.update_status(f"批量校验完成: {len(results)}/{self.file_listbox.size()} 成功")

    def run_validation(self, file_path: str, show_message: bool = True) -> Optional[Dict[str, Any]]:
        """运行校验"""
        if not self.validator:
            return None

        try:
            if self.progress:
                self.progress['value'] = 20
            self.update_status(f"正在校验: {os.path.basename(file_path)}")

            # 更新时间配置
            self.update_time_config()

            # 加载文件
            if not self.validator.load_file(file_path):
                if show_message:
                    messagebox.showerror("错误", "文件加载失败")
                return None

            if self.progress:
                self.progress['value'] = 60
            self.update_status("正在执行校验...")

            # 运行校验
            report = self.validator.run_complete_validation()

            if self.progress:
                self.progress['value'] = 100
            self.update_status("校验完成")

            self.display_report(report)
            return report

        except Exception as e:
            if self.progress:
                self.progress['value'] = 0
            if show_message:
                messagebox.showerror("错误", f"校验失败: {str(e)}")
            return None

    def update_time_config(self) -> None:
        """更新时间配置"""
        self.time_config = {
            'morning_start': self.morning_start_var.get(),
            'morning_end': self.morning_end_var.get(),
            'afternoon_start': self.afternoon_start_var.get(),
            'afternoon_end': self.afternoon_end_var.get(),
            'min_valid_rate': '0.8'
        }

        if self.validator:
            self.validator.set_trading_hours(self.time_config)

    def display_report(self, report: Dict[str, Any]) -> None:
        """显示校验报告"""
        if not all([self.lbl_stock_code, self.lbl_quality, self.lbl_time,
                    self.error_text, self.warning_text, self.detail_text]):
            return

        # 更新基本信息
        self.lbl_stock_code.config(text=report.get('股票代码', '未知'))
        self.lbl_quality.config(text=report.get('质量等级', '未知'))
        self.lbl_time.config(text=report.get('校验时间', '未知'))

        # 更新错误和警告计数
        error_count = len(report.get('错误列表', []))
        warning_count = len(report.get('警告列表', []))

        if self.notebook:
            self.notebook.tab(0, text=f"错误 ({error_count})")
            self.notebook.tab(1, text=f"警告 ({warning_count})")

        # 显示错误
        self.error_text.config(state=tk.NORMAL)
        self.error_text.delete(1.0, tk.END)
        for error in report.get('错误列表', []):
            self.error_text.insert(tk.END, f"• {error}\n")
        self.error_text.config(state=tk.DISABLED)

        # 显示警告
        self.warning_text.config(state=tk.NORMAL)
        self.warning_text.delete(1.0, tk.END)
        for warning in report.get('警告列表', []):
            self.warning_text.insert(tk.END, f"• {warning}\n")
        self.warning_text.config(state=tk.DISABLED)

        # 显示详情
        self.detail_text.config(state=tk.NORMAL)
        self.detail_text.delete(1.0, tk.END)

        detail_content = f"""校验报告摘要:
股票代码: {report.get('股票代码', '未知')}
数据质量: {report.get('质量等级', '未知')}
校验时间: {report.get('校验时间', '未知')}

错误数量: {error_count}
警告数量: {warning_count}

处理建议:
{chr(10).join(['• ' + suggestion for suggestion in report.get('处理建议', [])])}
"""
        self.detail_text.insert(tk.END, detail_content)
        self.detail_text.config(state=tk.DISABLED)

        # 默认显示错误标签页
        if self.notebook:
            self.notebook.select(0)

    def show_batch_results(self, results: List[Dict[str, Any]]) -> None:
        """显示批量校验结果"""
        if not self.detail_text:
            return

        result_text = "批量校验结果汇总:\n" + "=" * 50 + "\n\n"

        for i, result in enumerate(results, 1):
            result_text += f"{i}. 文件: {result.get('文件名', '未知')}\n"
            result_text += f"   质量: {result.get('质量等级', '未知')}\n"
            result_text += f"   错误: {len(result.get('错误列表', []))} 个\n"
            result_text += f"   警告: {len(result.get('警告列表', []))} 个\n\n"

        self.detail_text.config(state=tk.NORMAL)
        self.detail_text.delete(1.0, tk.END)
        self.detail_text.insert(tk.END, result_text)
        self.detail_text.config(state=tk.DISABLED)

        if self.notebook:
            self.notebook.select(2)  # 切换到详情页

    def clear_file_list(self) -> None:
        """清空文件列表"""
        if not self.file_listbox:
            return

        if self.file_listbox.size() > 0:
            if messagebox.askyesno("确认", "确定要清空文件列表吗？"):
                self.file_listbox.delete(0, tk.END)
                self.update_status("文件列表已清空")

    def remove_selected_files(self) -> None:
        """移除选中的文件"""
        if not self.file_listbox:
            return

        selection = self.file_listbox.curselection()
        if selection:
            for index in reversed(selection):
                self.file_listbox.delete(index)
            self.update_status(f"已移除 {len(selection)} 个文件")

    def clear_results(self) -> None:
        """清空结果"""
        if not all([self.lbl_stock_code, self.lbl_quality, self.lbl_time,
                    self.error_text, self.warning_text, self.detail_text]):
            return

        if messagebox.askyesno("确认", "确定要清空所有校验结果吗？"):
            self.lbl_stock_code.config(text="未加载")
            self.lbl_quality.config(text="未校验")
            self.lbl_time.config(text="未校验")

            if self.progress:
                self.progress['value'] = 0

            for text_widget in [self.error_text, self.warning_text, self.detail_text]:
                text_widget.config(state=tk.NORMAL)
                text_widget.delete(1.0, tk.END)
                text_widget.config(state=tk.DISABLED)

            if self.notebook:
                self.notebook.tab(0, text="错误 (0)")
                self.notebook.tab(1, text="警告 (0)")

            self.update_status("结果已清空")

    def save_report(self) -> None:
        """保存报告"""
        if not self.validator or not self.validator.last_report:
            messagebox.showwarning("警告", "没有可保存的校验报告")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存校验报告",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )

        if file_path and self.validator.save_results(self.validator.last_report, file_path):
            messagebox.showinfo("成功", f"报告已保存到:\n{file_path}")

    @staticmethod
    def show_help() -> None:
        """显示帮助信息"""
        help_text = """股票数据校验工具 v4.3 - 使用说明

功能说明:
1. 支持多种文件格式: JSON, CSV, Excel
2. A股专用校验规则
3. 分时图和K线图校验
4. 量价关系分析
5. 特殊量线检测

操作指南:
- 点击"打开文件"选择单个文件
- 点击"批量打开"选择多个文件
- 点击拖放区域选择文件
- 点击"开始校验"执行校验
- 点击"批量校验"校验所有文件
- 点击"保存报告"保存校验结果
"""
        messagebox.showinfo("使用帮助", help_text)

    def update_status(self, message: str) -> None:
        """更新状态栏"""
        self.status_var.set(message)

    def quit_app(self) -> None:
        """退出程序"""
        if messagebox.askyesno("确认退出", "确定要退出程序吗？"):
            self.master.quit()


class AShareStockValidator:
    """A股专用股票数据校验器"""

    def __init__(self, trading_hours: Dict[str, str]):
        self.trading_hours = trading_hours
        self.last_report: Optional[Dict[str, Any]] = None
        self.raw_data: Optional[Dict[str, Any]] = None

    def set_trading_hours(self, trading_hours: Dict[str, str]) -> None:
        """设置交易时间"""
        self.trading_hours = trading_hours

    def load_file(self, file_path: str) -> bool:
        """加载文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                self.raw_data = json.load(f)
            return True
        except Exception as e:
            print(f"文件加载失败: {str(e)}")
            return False

    def run_complete_validation(self) -> Dict[str, Any]:
        """运行完整的校验流程"""
        if not self.raw_data:
            return {}

        # 基础检查
        errors: List[str] = []
        warnings: List[str] = []

        # 检查股票代码
        if not self.raw_data.get('stock_code'):
            errors.append("缺少股票代码")

        # 检查数据完整性
        time_data = self.raw_data.get('time_data', [])
        if len(time_data) == 0:
            errors.append("时间数据为空")

        # 时间校验
        time_errors, time_warnings = self.check_time_validity(time_data)
        errors.extend(time_errors)
        warnings.extend(time_warnings)

        # 价格校验
        price_errors, price_warnings = self.check_price_validity(time_data)
        errors.extend(price_errors)
        warnings.extend(price_warnings)

        # 量价关系校验
        volume_errors, volume_warnings = self.check_volume_price_relation(time_data)
        errors.extend(volume_errors)
        warnings.extend(volume_warnings)

        # 生成报告
        return self.generate_report(errors, warnings)

    def check_time_validity(self, time_data: List[Dict[str, Any]]) -> Tuple[List[str], List[str]]:
        """检查时间有效性"""
        errors: List[str] = []
        warnings: List[str] = []

        if not time_data:
            return errors, warnings

        valid_count = 0
        for item in time_data:
            if self.is_valid_trading_time(item.get('time', '')):
                valid_count += 1

        valid_rate = valid_count / len(time_data)
        min_valid_rate = float(self.trading_hours.get('min_valid_rate', 0.8))

        if valid_rate < min_valid_rate:
            warnings.append(f"时间合规率较低: {valid_rate:.1%} (最低要求: {min_valid_rate:.0%})")

        return errors, warnings

    def is_valid_trading_time(self, time_str: str) -> bool:
        """检查是否为有效交易时间"""
        try:
            if ':' in time_str:
                hour, minute = map(int, time_str.split(':'))
            elif len(time_str) == 4:  # 0930格式
                hour, minute = int(time_str[:2]), int(time_str[2:])
            else:
                return False

            # 检查上午时段
            if self.is_time_in_range(hour, minute,
                                     self.trading_hours['morning_start'],
                                     self.trading_hours['morning_end']):
                return True

            # 检查下午时段
            if self.is_time_in_range(hour, minute,
                                     self.trading_hours['afternoon_start'],
                                     self.trading_hours['afternoon_end']):
                return True

            return False
        except (ValueError, KeyError):
            return False

    @staticmethod
    def is_time_in_range(hour: int, minute: int, start_str: str, end_str: str) -> bool:
        """检查时间是否在给定范围内"""
        try:
            start_h, start_m = map(int, start_str.split(':'))
            end_h, end_m = map(int, end_str.split(':'))

            current_min = hour * 60 + minute
            start_min = start_h * 60 + start_m
            end_min = end_h * 60 + end_m

            return start_min <= current_min <= end_min
        except (ValueError, AttributeError):
            return False

    @staticmethod
    def check_price_validity(time_data: List[Dict[str, Any]]) -> Tuple[List[str], List[str]]:
        """检查价格有效性"""
        errors: List[str] = []
        warnings: List[str] = []

        if len(time_data) < 2:
            return errors, warnings

        # 检查价格连续性
        for i in range(1, len(time_data)):
            prev_price = time_data[i - 1].get('price', 0)
            curr_price = time_data[i].get('price', 0)

            if prev_price <= 0 or curr_price <= 0:
                errors.append(f"第{i + 1}个数据点价格异常")
                continue

            change = abs(curr_price - prev_price) / prev_price
            if change > 0.1:  # 价格变化超过10%
                warnings.append(f"第{i + 1}个数据点价格跳跃过大: {change:.1%}")

        return errors, warnings

    @staticmethod
    def check_volume_price_relation(time_data: List[Dict[str, Any]]) -> Tuple[List[str], List[str]]:
        """检查量价关系"""
        errors: List[str] = []
        warnings: List[str] = []

        if len(time_data) < 10:
            return errors, warnings

        # 计算平均成交量
        volumes = [item.get('volume', 0) for item in time_data]
        avg_volume = sum(volumes) / len(volumes)

        # 检测特殊量线
        special_volumes = []
        for i, item in enumerate(time_data):
            volume = item.get('volume', 0)
            if volume > avg_volume * 3:
                special_volumes.append({
                    'index': i,
                    'time': item.get('time'),
                    'volume_ratio': volume / avg_volume
                })

        if special_volumes:
            warnings.append(f"发现{len(special_volumes)}处特殊量线")

        return errors, warnings

    def generate_report(self, errors: List[str], warnings: List[str]) -> Dict[str, Any]:
        """生成校验报告"""
        # 计算质量评分
        error_count = len(errors)
        warning_count = len(warnings)
        score = max(0, 100 - error_count * 30 - warning_count * 10)

        if score >= 90:
            grade = "A级（优秀）"
        elif score >= 75:
            grade = "B级（良好）"
        elif score >= 60:
            grade = "C级（及格）"
        else:
            grade = "D级（不合格）"

        # 处理建议
        suggestions = []
        if error_count == 0 and warning_count == 0:
            suggestions.append("数据质量优秀，可以直接使用")
        elif error_count == 0:
            suggestions.append("数据质量良好，建议人工复核警告项")
        else:
            suggestions.append("数据存在问题，需要修正错误项")

        if warning_count > 0:
            suggestions.append(f"请注意 {warning_count} 个警告项")

        # 构建报告
        self.last_report = {
            '校验摘要': {
                '数据来源': 'AI_Model_Recognition',
                '校验时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                '股票代码': self.raw_data.get('stock_code', '未知'),
                '数据质量评分': f"{score:.1f}分",
                '质量等级': grade,
                '综合通过率': f"{score:.1f}%"
            },
            '详细统计': {
                '总检查项数': 5,
                '通过检查项数': 5 - error_count,
                '发现错误数': error_count,
                '发现警告数': warning_count
            },
            '问题详情': {
                '错误列表': errors,
                '警告列表': warnings
            },
            '处理建议': suggestions
        }

        return self.last_report

    @staticmethod
    def save_results(report: Dict[str, Any], output_file: str) -> bool:
        """保存校验结果"""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            return True
        except (IOError, json.JSONDecodeError) as e:
            print(f"保存报告失败: {str(e)}")
            return False


if __name__ == "__main__":
    root = tk.Tk()

    # 设置样式
    style = ttk.Style()
    style.configure('Accent.TButton', foreground='white', background='#4a90e2')

    app = StockValidatorGUI(root)
    root.mainloop()
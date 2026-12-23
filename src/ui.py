"""Tkinter 桌面界面：把 core 返回的每一步渲染成可回放的推导过程。"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from .core import (
    ConversionError,
    ConversionResult,
    ConversionStep,
    PHASE_ORDER,
    convert,
)


COLORS = {
    "bg": "#F2F6FA",
    "header": "#0F213D",
    "header_sub": "#B8C8DB",
    "header_accent": "#7ADFD2",
    "card": "#FFFFFF",
    "border": "#DCE5EF",
    "text": "#14243A",
    "muted": "#64748B",
    "soft": "#F5F8FC",
    "primary": "#0F766E",
    "primary_dark": "#0B5D57",
    "primary_soft": "#E4F5F1",
    "primary_border": "#B9DFD6",
    "accent": "#C77805",
    "accent_soft": "#FFF4DC",
    "danger": "#B42318",
    "danger_soft": "#FEF3F2",
    "disabled": "#94A3B8",
}

UI_FAMILY = "Microsoft YaHei UI"
MONO_FAMILY = "Consolas"

BASE_LABELS = {
    2: "2 · 二进制",
    8: "8 · 八进制",
    10: "10 · 十进制",
    16: "16 · 十六进制",
}
BASE_VALUES = tuple(BASE_LABELS)
BASE_LABEL_TO_VALUE = {label: value for value, label in BASE_LABELS.items()}

PRESETS = (
    ("1011₂ → 10", "整数 · 二进制到十进制", "1011", 2, 10),
    ("11.625₁₀ → 2", "有限小数 · 十进制到二进制", "11.625", 10, 2),
    ("0.1₁₀ → 2", "循环小数 · 观察循环节", "0.1", 10, 2),
    ("A.8₁₆ → 2", "十六进制 · 含字母数位", "A.8", 16, 2),
)

PHASE_CHIP_TEXT = {
    "展开": "1  按权展开",
    "整数": "2  整数 · 除基取余",
    "小数": "3  小数 · 乘基取整",
    "结果": "4  合并结果",
}

BUTTON_STYLES = {
    "primary": {
        "bg": COLORS["primary"],
        "hover": COLORS["primary_dark"],
        "fg": "#FFFFFF",
        "disabled_bg": "#C7D4E0",
        "disabled_fg": "#F8FAFC",
    },
    "secondary": {
        "bg": "#ECF2F7",
        "hover": "#DFE8F1",
        "fg": COLORS["text"],
        "disabled_bg": "#F2F5F8",
        "disabled_fg": COLORS["disabled"],
    },
    "accent": {
        "bg": COLORS["accent_soft"],
        "hover": "#FFE7B8",
        "fg": "#8A4B00",
        "disabled_bg": "#F5F3EE",
        "disabled_fg": COLORS["disabled"],
    },
}


class BaseConverterApp:
    """主窗口。界面只读取 ConversionResult，不在 UI 层做进制运算。"""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("进位制转换可视化演示器 · Base Converter Demo")
        self.root.configure(bg=COLORS["bg"])

        # 按系统 DPI 缩放间距和控件尺寸；字体由 Tk 根据 DPI 自动缩放。
        self.scale = max(1.0, self.root.winfo_fpixels("1i") / 96.0)
        self.ui_scale = self.scale
        self._setup_window()
        self._setup_styles()

        self.result: ConversionResult | None = None
        self.current_index = 0
        self.auto_playing = False
        self._auto_job: str | None = None
        self._copy_job: str | None = None
        self._tagged_iid: str | None = None

        self.source_var = tk.StringVar(value=BASE_LABELS[2])
        self.target_var = tk.StringVar(value=BASE_LABELS[10])
        self.input_var = tk.StringVar(value="1011.101")
        self.input_var.trace_add("write", self._on_input_edited)
        self.error_var = tk.StringVar(value="")
        self.speed_var = tk.DoubleVar(value=0.8)

        self._build_header()
        self._build_body()
        # 只在数字输入框获得焦点时响应回车，避免和按钮自身的键盘触发重复执行。
        self.input_entry.bind("<Return>", self._on_return_key)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # 首次进入就直接展示一个完整例子，方便课堂上立刻开讲。
        self.convert_input()

    # ------------------------------------------------------------------ #
    # 基础工具：尺寸、字体、样式
    # ------------------------------------------------------------------ #
    def px(self, value: float) -> int:
        return max(1, int(round(value * self.ui_scale)))

    def font(self, size: int, *, bold: bool = False, mono: bool = False):
        family = MONO_FAMILY if mono else UI_FAMILY
        if bold:
            return (family, size, "bold")
        return (family, size)

    def _setup_window(self) -> None:
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        width = min(self.px(1250), screen_w - self.px(36))
        height = min(self.px(810), screen_h - self.px(44))
        self.root.minsize(min(self.px(1050), width), min(self.px(690), height))
        self.root.maxsize(screen_w, screen_h)
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _setup_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Base.TCombobox",
            font=self.font(10),
            padding=self.px(5),
            fieldbackground=COLORS["soft"],
            background=COLORS["soft"],
            foreground=COLORS["text"],
            arrowcolor=COLORS["primary_dark"],
            bordercolor=COLORS["border"],
            lightcolor=COLORS["border"],
            darkcolor=COLORS["border"],
            selectbackground="#D8EEE9",
            selectforeground=COLORS["text"],
        )
        style.map(
            "Base.TCombobox",
            fieldbackground=[("readonly", COLORS["soft"])],
            foreground=[("readonly", COLORS["text"])],
            bordercolor=[("focus", COLORS["primary"])],
        )
        self.root.option_add("*TCombobox*Listbox.font", self.font(10))
        self.root.option_add("*TCombobox*Listbox.background", COLORS["card"])
        self.root.option_add("*TCombobox*Listbox.foreground", COLORS["text"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", COLORS["primary_soft"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", COLORS["text"])

        style.configure(
            "Step.Horizontal.TProgressbar",
            troughcolor="#E7EEF5",
            background=COLORS["primary"],
            bordercolor="#E7EEF5",
            lightcolor=COLORS["primary"],
            darkcolor=COLORS["primary"],
            thickness=self.px(8),
        )
        style.configure(
            "Steps.Treeview",
            background=COLORS["card"],
            fieldbackground=COLORS["card"],
            foreground=COLORS["text"],
            rowheight=self.px(31),
            font=self.font(9),
            borderwidth=0,
            relief="flat",
        )
        style.map(
            "Steps.Treeview",
            background=[("selected", COLORS["primary_soft"])],
            foreground=[("selected", COLORS["text"])],
        )
        style.configure(
            "Steps.Treeview.Heading",
            background="#EDF3F8",
            foreground=COLORS["muted"],
            font=self.font(9, bold=True),
            relief="flat",
            borderwidth=0,
            padding=(self.px(8), self.px(7)),
        )
        style.map("Steps.Treeview.Heading", background=[("active", "#E4ECF4")])
        style.configure(
            "Speed.Horizontal.TScale",
            background=COLORS["primary"],
            troughcolor="#E2EAF2",
            bordercolor="#E2EAF2",
            lightcolor=COLORS["primary"],
            darkcolor=COLORS["primary_dark"],
        )
        style.configure(
            "Vertical.TScrollbar",
            background="#D9E3ED",
            troughcolor=COLORS["card"],
            bordercolor=COLORS["card"],
            arrowcolor=COLORS["muted"],
            darkcolor="#D9E3ED",
            lightcolor="#D9E3ED",
        )

    def _make_button(
        self,
        parent: tk.Misc,
        text: str,
        command,
        *,
        kind: str = "primary",
        font_size: int = 10,
        bold: bool = True,
        padx: int = 14,
        pady: int = 9,
    ) -> tk.Button:
        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=self.font(font_size, bold=bold),
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            padx=self.px(padx),
            pady=self.px(pady),
        )
        self._configure_button(button, kind, enabled=True)
        button.bind("<Enter>", lambda _event, b=button, k=kind: self._hover_button(b, k, True))
        button.bind("<Leave>", lambda _event, b=button, k=kind: self._hover_button(b, k, False))
        return button

    def _configure_button(self, button: tk.Button, kind: str, *, enabled: bool, hover: bool = False) -> None:
        palette = BUTTON_STYLES[kind]
        background = palette["bg"]
        if not enabled:
            background = palette["disabled_bg"]
        elif hover:
            background = palette["hover"]
        button.configure(
            state=tk.NORMAL if enabled else tk.DISABLED,
            bg=background,
            fg=palette["fg"] if enabled else palette["disabled_fg"],
            disabledforeground=palette["disabled_fg"],
            activebackground=palette["hover"],
            activeforeground=palette["fg"],
        )

    def _hover_button(self, button: tk.Button, kind: str, hover: bool) -> None:
        if str(button.cget("state")) == tk.DISABLED:
            return
        self._configure_button(button, kind, enabled=True, hover=hover)

    # ------------------------------------------------------------------ #
    # 页面骨架
    # ------------------------------------------------------------------ #
    def _build_header(self) -> None:
        header = tk.Frame(self.root, bg=COLORS["header"], height=self.px(94))
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        inner = tk.Frame(header, bg=COLORS["header"])
        inner.pack(fill=tk.BOTH, expand=True, padx=self.px(28), pady=self.px(15))

        title_box = tk.Frame(inner, bg=COLORS["header"])
        title_box.pack(side=tk.LEFT, fill=tk.Y)
        tk.Label(
            title_box,
            text="进位制转换 · 步骤可视化",
            bg=COLORS["header"],
            fg="#FFFFFF",
            font=self.font(20, bold=True),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            title_box,
            text="把「按权展开 → 除基取余 → 乘基取整」拆成看得见的每一步",
            bg=COLORS["header"],
            fg=COLORS["header_sub"],
            font=self.font(9),
            anchor="w",
        ).pack(anchor="w", pady=(self.px(4), 0))

        badge_box = tk.Frame(inner, bg=COLORS["header"])
        badge_box.pack(side=tk.RIGHT, anchor="e")
        tk.Label(
            badge_box,
            text="BASE CONVERTER DEMO",
            bg=COLORS["header"],
            fg=COLORS["header_accent"],
            font=self.font(10, bold=True, mono=True),
            anchor="e",
        ).pack(anchor="e")
        tk.Label(
            badge_box,
            text="2 / 8 / 10 / 16 进制 · 精确分数运算",
            bg=COLORS["header"],
            fg=COLORS["header_sub"],
            font=self.font(9),
            anchor="e",
        ).pack(anchor="e", pady=(self.px(4), 0))

    def _build_body(self) -> None:
        body = tk.Frame(self.root, bg=COLORS["bg"])
        body.pack(fill=tk.BOTH, expand=True, padx=self.px(22), pady=self.px(16))
        body.grid_columnconfigure(0, minsize=self.px(350), weight=0)
        body.grid_columnconfigure(1, minsize=self.px(620), weight=1)
        body.grid_rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=COLORS["bg"], width=self.px(350))
        left.grid(row=0, column=0, sticky="nsew")
        left.grid_propagate(False)

        self._build_input_card(left)
        self._build_result_card(left)

        player = tk.Frame(
            body,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        player.grid(row=0, column=1, sticky="nsew", padx=(self.px(14), 0))
        self._build_player_card(player)

    # ------------------------------------------------------------------ #
    # 左侧：输入卡与结果卡
    # ------------------------------------------------------------------ #
    def _build_input_card(self, parent: tk.Misc) -> None:
        card = tk.Frame(
            parent,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        card.pack(fill=tk.X)
        inner = tk.Frame(card, bg=COLORS["card"])
        inner.pack(fill=tk.X, padx=self.px(18), pady=self.px(15))

        tk.Label(
            inner,
            text="STEP 01  /  设置题目",
            bg=COLORS["card"],
            fg=COLORS["primary"],
            font=self.font(8, bold=True, mono=False),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            inner,
            text="输入与进制",
            bg=COLORS["card"],
            fg=COLORS["text"],
            font=self.font(14, bold=True),
            anchor="w",
        ).pack(anchor="w", pady=(self.px(1), self.px(2)))
        tk.Label(
            inner,
            text="可含正负号和小数点；每个数位都必须属于所选进制。",
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(9),
            anchor="w",
            justify="left",
            wraplength=self.px(310),
        ).pack(anchor="w", pady=(0, self.px(10)))

        base_box = tk.Frame(inner, bg=COLORS["card"])
        base_box.pack(fill=tk.X)
        base_box.grid_columnconfigure(1, weight=1)

        tk.Label(
            base_box,
            text="源进制",
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(9),
        ).grid(row=0, column=0, sticky="w", padx=(0, self.px(8)), pady=self.px(3))
        self.source_combo = ttk.Combobox(
            base_box,
            textvariable=self.source_var,
            values=[BASE_LABELS[b] for b in BASE_VALUES],
            state="readonly",
            style="Base.TCombobox",
            font=self.font(10),
            width=14,
        )
        self.source_combo.grid(row=0, column=1, sticky="ew", pady=self.px(3))

        tk.Label(
            base_box,
            text="目标进制",
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(9),
        ).grid(row=1, column=0, sticky="w", padx=(0, self.px(8)), pady=self.px(3))
        self.target_combo = ttk.Combobox(
            base_box,
            textvariable=self.target_var,
            values=[BASE_LABELS[b] for b in BASE_VALUES],
            state="readonly",
            style="Base.TCombobox",
            font=self.font(10),
            width=14,
        )
        self.target_combo.grid(row=1, column=1, sticky="ew", pady=self.px(3))

        self.swap_button = self._make_button(
            base_box,
            "互换",
            self.swap_bases,
            kind="secondary",
            font_size=8,
            bold=True,
            padx=7,
            pady=6,
        )
        self.swap_button.grid(row=0, column=2, rowspan=2, padx=(self.px(8), 0))

        input_header = tk.Frame(inner, bg=COLORS["card"])
        input_header.pack(fill=tk.X, pady=(self.px(12), self.px(4)))
        tk.Label(
            input_header,
            text="待转换的数",
            bg=COLORS["card"],
            fg=COLORS["text"],
            font=self.font(9, bold=True),
            anchor="w",
        ).pack(side=tk.LEFT)
        tk.Label(
            input_header,
            text="最多 64 位",
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(8),
            anchor="e",
        ).pack(side=tk.RIGHT)

        self.input_entry = tk.Entry(
            inner,
            textvariable=self.input_var,
            font=self.font(18, bold=True, mono=True),
            bg=COLORS["soft"],
            fg=COLORS["text"],
            insertbackground=COLORS["primary"],
            selectbackground="#BFE5DD",
            selectforeground=COLORS["text"],
            relief=tk.FLAT,
            bd=0,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["primary"],
        )
        self.input_entry.pack(fill=tk.X, ipady=self.px(8))

        self.error_label = tk.Label(
            inner,
            textvariable=self.error_var,
            bg=COLORS["card"],
            fg=COLORS["danger"],
            font=self.font(8),
            anchor="nw",
            justify="left",
            wraplength=self.px(310),
        )

        self.convert_button = self._make_button(
            inner,
            "开始转换  →",
            self.convert_input,
            kind="primary",
            font_size=11,
            bold=True,
            padx=14,
            pady=8,
        )
        self.convert_button.pack(fill=tk.X)

        self.enter_hint_label = tk.Label(
            inner,
            text="按 Enter 也可开始转换",
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(8),
            anchor="center",
        )
        self.enter_hint_label.pack(fill=tk.X, pady=(self.px(3), 0))

        presets_box = tk.Frame(inner, bg=COLORS["card"])
        presets_box.pack(fill=tk.X, pady=(self.px(10), 0))
        tk.Label(
            presets_box,
            text="快速演示",
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(8, bold=True),
            anchor="w",
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, self.px(5)))
        presets_box.grid_columnconfigure(0, weight=1, uniform="preset")
        presets_box.grid_columnconfigure(1, weight=1, uniform="preset")

        for index, (title, _subtitle, value, source, target) in enumerate(PRESETS):
            button = tk.Button(
                presets_box,
                text=f"{title}\n{_subtitle}",
                command=lambda v=value, s=source, t=target: self.load_preset(v, s, t),
                font=self.font(8),
                bg=COLORS["soft"],
                fg=COLORS["text"],
                activebackground=COLORS["primary_soft"],
                activeforeground=COLORS["text"],
                relief=tk.FLAT,
                bd=0,
                highlightthickness=0,
                cursor="hand2",
                justify="left",
                anchor="w",
                padx=self.px(8),
                pady=self.px(5),
            )
            button.grid(
                row=1 + index // 2,
                column=index % 2,
                sticky="ew",
                padx=(0 if index % 2 == 0 else self.px(3), 0 if index % 2 else self.px(3)),
                pady=(0, self.px(5)),
            )
            button.bind(
                "<Enter>",
                lambda _event, b=button: b.configure(bg=COLORS["primary_soft"]),
            )
            button.bind(
                "<Leave>",
                lambda _event, b=button: b.configure(bg=COLORS["soft"]),
            )

    def _build_result_card(self, parent: tk.Misc) -> None:
        self.result_card = tk.Frame(
            parent,
            bg=COLORS["card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
        )
        self.result_card.pack(fill=tk.X, pady=(self.px(12), 0))
        inner = tk.Frame(self.result_card, bg=COLORS["card"])
        inner.pack(fill=tk.X, padx=self.px(18), pady=self.px(13))

        top = tk.Frame(inner, bg=COLORS["card"])
        top.pack(fill=tk.X)
        tk.Label(
            top,
            text="RESULT  /  转换结果",
            bg=COLORS["card"],
            fg=COLORS["primary"],
            font=self.font(8, bold=True),
            anchor="w",
        ).pack(side=tk.LEFT)
        self.copy_button = self._make_button(
            top,
            "复制结果",
            self.copy_result,
            kind="secondary",
            font_size=8,
            bold=False,
            padx=7,
            pady=2,
        )
        self.copy_button.pack(side=tk.RIGHT)

        self.result_var = tk.StringVar(value="—")
        self.result_entry = tk.Entry(
            inner,
            textvariable=self.result_var,
            state="readonly",
            readonlybackground=COLORS["card"],
            fg=COLORS["text"],
            font=self.font(22, bold=True, mono=True),
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
            takefocus=1,
            selectbackground="#BFE5DD",
            selectforeground=COLORS["text"],
        )
        self.result_entry.pack(fill=tk.X, pady=(self.px(5), self.px(1)))

        self.result_note_var = tk.StringVar(value="等待输入")
        self.result_note_label = tk.Label(
            inner,
            textvariable=self.result_note_var,
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(9),
            anchor="w",
            justify="left",
        )
        self.result_note_label.pack(fill=tk.X, pady=(0, self.px(8)))

        tk.Frame(inner, bg=COLORS["border"], height=1).pack(fill=tk.X, pady=(0, self.px(8)))
        decimal_row = tk.Frame(inner, bg=COLORS["card"])
        decimal_row.pack(fill=tk.X)
        tk.Label(
            decimal_row,
            text="精确十进制值",
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(8),
            anchor="w",
        ).pack(side=tk.LEFT, padx=(0, self.px(8)))
        self.decimal_var = tk.StringVar(value="—")
        # 用单行只读输入框而不是自动换行的 Label：超长精确值不会把结果卡撑出窗口，
        # 需要时可用方向键 / 鼠标横向滚动并选中复制完整内容。
        self.decimal_entry = tk.Entry(
            decimal_row,
            textvariable=self.decimal_var,
            state="readonly",
            readonlybackground=COLORS["card"],
            fg=COLORS["text"],
            font=self.font(9, bold=True, mono=True),
            justify="right",
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
            width=20,
            selectbackground="#BFE5DD",
            selectforeground=COLORS["text"],
        )
        self.decimal_entry.pack(side=tk.RIGHT, fill=tk.X, expand=True)

    # ------------------------------------------------------------------ #
    # 右侧：步骤播放器
    # ------------------------------------------------------------------ #
    def _build_player_card(self, player: tk.Misc) -> None:
        header = tk.Frame(player, bg=COLORS["card"])
        header.pack(fill=tk.X, padx=self.px(22), pady=(self.px(16), self.px(9)))
        header_left = tk.Frame(header, bg=COLORS["card"])
        header_left.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(
            header_left,
            text="STEP 02  /  分步推导",
            bg=COLORS["card"],
            fg=COLORS["primary"],
            font=self.font(8, bold=True),
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            header_left,
            text="把每一步算清楚",
            bg=COLORS["card"],
            fg=COLORS["text"],
            font=self.font(14, bold=True),
            anchor="w",
        ).pack(anchor="w", pady=(self.px(1), 0))
        tk.Label(
            header,
            text="单步 / 回放 / 跳转",
            bg=COLORS["primary_soft"],
            fg=COLORS["primary_dark"],
            font=self.font(8, bold=True),
            padx=self.px(9),
            pady=self.px(5),
        ).pack(side=tk.RIGHT, anchor="e")

        phase_bar = tk.Frame(player, bg=COLORS["card"])
        phase_bar.pack(fill=tk.X, padx=self.px(22))
        self.phase_labels: dict[str, tk.Label] = {}
        for col, phase in enumerate(PHASE_ORDER):
            phase_bar.grid_columnconfigure(col, weight=1, uniform="phase")
            label = tk.Label(
                phase_bar,
                text=PHASE_CHIP_TEXT[phase],
                bg="#EEF3F8",
                fg=COLORS["muted"],
                font=self.font(9, bold=True),
                padx=self.px(6),
                pady=self.px(7),
            )
            label.grid(
                row=0,
                column=col,
                sticky="ew",
                padx=(0 if col == 0 else self.px(3), 0 if col == 3 else self.px(3)),
            )
            self.phase_labels[phase] = label

        progress_row = tk.Frame(player, bg=COLORS["card"])
        progress_row.pack(fill=tk.X, padx=self.px(22), pady=(self.px(10), self.px(9)))
        self.progress_text_var = tk.StringVar(value="步骤 0 / 0")
        self.progress_text = tk.Label(
            progress_row,
            textvariable=self.progress_text_var,
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(8, bold=True, mono=True),
            anchor="w",
        )
        self.progress_text.pack(side=tk.LEFT)
        self.progress = ttk.Progressbar(
            progress_row,
            style="Step.Horizontal.TProgressbar",
            orient=tk.HORIZONTAL,
            mode="determinate",
            maximum=1,
            value=0,
        )
        self.progress.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(self.px(12), 0))

        self.current_panel = tk.Frame(
            player,
            bg="#F0F9F6",
            highlightbackground=COLORS["primary_border"],
            highlightthickness=1,
        )
        self.current_panel.pack(fill=tk.X, padx=self.px(22))
        accent = tk.Frame(self.current_panel, bg=COLORS["primary"], width=self.px(4))
        accent.pack(side=tk.LEFT, fill=tk.Y)
        accent.pack_propagate(False)
        current_content = tk.Frame(self.current_panel, bg="#F0F9F6")
        current_content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=self.px(16), pady=self.px(12))

        meta = tk.Frame(current_content, bg="#F0F9F6")
        meta.pack(fill=tk.X)
        self.current_phase_var = tk.StringVar(value="等待")
        tk.Label(
            meta,
            textvariable=self.current_phase_var,
            bg=COLORS["primary"],
            fg="#FFFFFF",
            font=self.font(8, bold=True),
            padx=self.px(8),
            pady=self.px(3),
        ).pack(side=tk.LEFT)
        self.current_title_var = tk.StringVar(value="等待输入")
        tk.Label(
            meta,
            textvariable=self.current_title_var,
            bg="#F0F9F6",
            fg=COLORS["text"],
            font=self.font(10, bold=True),
            anchor="w",
        ).pack(side=tk.LEFT, padx=(self.px(9), 0))

        self.current_formula_var = tk.StringVar(value="—")
        self.formula_label = tk.Label(
            current_content,
            textvariable=self.current_formula_var,
            bg="#F0F9F6",
            fg="#0D4F59",
            font=self.font(15, bold=True, mono=True),
            anchor="w",
            justify="left",
            wraplength=self.px(650),
        )
        self.formula_label.pack(fill=tk.X, pady=(self.px(9), self.px(4)))

        self.current_explanation_var = tk.StringVar(
            value="输入数字并选择进制，程序会把完整推导过程拆成步骤。"
        )
        self.explanation_label = tk.Label(
            current_content,
            textvariable=self.current_explanation_var,
            bg="#F0F9F6",
            fg="#365364",
            font=self.font(9),
            anchor="w",
            justify="left",
            wraplength=self.px(650),
        )
        self.explanation_label.pack(fill=tk.X)
        self.current_panel.bind("<Configure>", self._on_current_panel_configure)

        controls = tk.Frame(player, bg=COLORS["card"])
        controls.pack(fill=tk.X, padx=self.px(22), pady=(self.px(10), self.px(9)))
        self.prev_button = self._make_button(
            controls, "← 上一步", self.previous_step, kind="secondary", font_size=9, padx=10, pady=7
        )
        self.prev_button.pack(side=tk.LEFT)
        self.next_button = self._make_button(
            controls, "下一步 →", self.next_step, kind="primary", font_size=9, padx=12, pady=7
        )
        self.next_button.pack(side=tk.LEFT, padx=(self.px(6), 0))
        self.auto_button = self._make_button(
            controls, "自动播放", self.toggle_auto_play, kind="accent", font_size=9, padx=10, pady=7
        )
        self.auto_button.pack(side=tk.LEFT, padx=(self.px(6), 0))
        self.reset_button = self._make_button(
            controls, "回到开头", self.restart_steps, kind="secondary", font_size=9, padx=10, pady=7
        )
        self.reset_button.pack(side=tk.LEFT, padx=(self.px(6), 0))

        speed_box = tk.Frame(controls, bg=COLORS["card"])
        speed_box.pack(side=tk.RIGHT)
        self.speed_text_var = tk.StringVar(value="节奏 0.8 秒")
        tk.Label(
            speed_box,
            textvariable=self.speed_text_var,
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(8),
        ).pack(side=tk.LEFT, padx=(0, self.px(5)))
        self.speed_scale = ttk.Scale(
            speed_box,
            from_=0.3,
            to=2.0,
            orient=tk.HORIZONTAL,
            variable=self.speed_var,
            command=self._on_speed_changed,
            length=self.px(88),
            style="Speed.Horizontal.TScale",
        )
        self.speed_scale.pack(side=tk.LEFT)

        tree_header = tk.Frame(player, bg=COLORS["card"])
        tree_header.pack(fill=tk.X, padx=self.px(22), pady=(self.px(1), self.px(5)))
        tk.Label(
            tree_header,
            text="完整步骤",
            bg=COLORS["card"],
            fg=COLORS["text"],
            font=self.font(9, bold=True),
        ).pack(side=tk.LEFT)
        tk.Label(
            tree_header,
            text="点击任意一行，可直接跳转到该步",
            bg=COLORS["card"],
            fg=COLORS["muted"],
            font=self.font(8),
        ).pack(side=tk.LEFT, padx=(self.px(7), 0))

        tree_box = tk.Frame(player, bg=COLORS["card"])
        tree_box.pack(fill=tk.BOTH, expand=True, padx=self.px(22), pady=(0, self.px(16)))
        self.tree = ttk.Treeview(
            tree_box,
            columns=("no", "phase", "formula", "note"),
            show="headings",
            selectmode="none",
            style="Steps.Treeview",
        )
        self.tree.heading("no", text="序号", anchor="w")
        self.tree.heading("phase", text="阶段", anchor="w")
        self.tree.heading("formula", text="算式 / 内容", anchor="w")
        self.tree.heading("note", text="在这一步做什么", anchor="w")
        self.tree.column("no", width=self.px(46), minwidth=self.px(42), stretch=False, anchor="w")
        self.tree.column("phase", width=self.px(64), minwidth=self.px(58), stretch=False, anchor="w")
        self.tree.column("formula", width=self.px(320), minwidth=self.px(180), stretch=True, anchor="w")
        self.tree.column("note", width=self.px(255), minwidth=self.px(150), stretch=True, anchor="w")
        self.tree.tag_configure("current", background=COLORS["primary_soft"], foreground=COLORS["text"])

        scrollbar = ttk.Scrollbar(tree_box, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<ButtonRelease-1>", self._on_tree_click)

    # ------------------------------------------------------------------ #
    # 交互事件
    # ------------------------------------------------------------------ #
    def _on_return_key(self, _event) -> str | None:
        self.convert_input()
        return "break"

    def _on_input_edited(self, *_args) -> None:
        if self.error_var.get().strip():
            self.error_var.set("")
            self.error_label.pack_forget()
            self.input_entry.configure(highlightbackground=COLORS["border"])

    def _on_current_panel_configure(self, event) -> None:
        width = max(self.px(180), event.width - self.px(44))
        self.formula_label.configure(wraplength=width)
        self.explanation_label.configure(wraplength=width)

    def _on_speed_changed(self, value: str) -> None:
        try:
            seconds = float(value)
        except (TypeError, ValueError):
            return
        self.speed_text_var.set(f"节奏 {seconds:.1f} 秒")

    def _on_tree_click(self, event) -> None:
        iid = self.tree.identify_row(event.y)
        if not iid or self.result is None:
            return
        try:
            index = int(iid)
        except ValueError:
            return
        if 0 <= index < len(self.result.steps):
            self._jump_to(index)

    def _on_close(self) -> None:
        self._stop_auto()
        if self._copy_job is not None:
            try:
                self.root.after_cancel(self._copy_job)
            except tk.TclError:
                pass
            self._copy_job = None
        self.root.destroy()

    # ------------------------------------------------------------------ #
    # 转换与步骤回放
    # ------------------------------------------------------------------ #
    def _read_bases(self) -> tuple[int, int]:
        return (
            BASE_LABEL_TO_VALUE[self.source_var.get()],
            BASE_LABEL_TO_VALUE[self.target_var.get()],
        )

    def convert_input(self) -> None:
        self._stop_auto()
        source_base, target_base = self._read_bases()
        try:
            result = convert(self.input_var.get(), source_base, target_base)
        except ConversionError as exc:
            self._show_validation_error(str(exc))
            return

        self.result = result
        self.current_index = 0
        self.error_var.set("")
        self.error_label.pack_forget()
        self.input_entry.configure(highlightbackground=COLORS["border"])
        self._render_result(result)
        self._populate_tree(result.steps)
        self._render_current_step()

    def _show_validation_error(self, message: str) -> None:
        self.result = None
        self.current_index = 0
        self.error_var.set(message)
        if not self.error_label.winfo_manager():
            self.error_label.pack(
                fill=tk.X,
                pady=(self.px(4), self.px(5)),
                before=self.convert_button,
            )
        self.input_entry.configure(highlightbackground=COLORS["danger"])
        self.input_entry.focus_set()
        self._render_empty_result("输入有误", message)
        self._clear_tree()
        self.current_phase_var.set("输入有误")
        self.current_title_var.set("请先修正输入")
        self.current_formula_var.set("无法完成转换")
        self.current_explanation_var.set(message)
        for label in self.phase_labels.values():
            label.configure(bg="#EEF3F8", fg=COLORS["muted"])
        self.progress.configure(maximum=1, value=0)
        self.progress_text_var.set("步骤 0 / 0")
        self._update_controls()

    def _render_empty_result(self, value: str, note: str) -> None:
        self._cancel_copy_feedback()
        self.result_var.set(value)
        self.result_entry.configure(font=self.font(22, bold=True, mono=True))
        self.result_note_var.set(note)
        self.result_note_label.configure(fg=COLORS["danger"])
        self.decimal_var.set("—")
        self.decimal_entry.configure(font=self.font(9, bold=True, mono=True), justify="right")
        self.decimal_entry.xview_moveto(0)
        self._configure_button(self.copy_button, "secondary", enabled=False)

    def _render_result(self, result: ConversionResult) -> None:
        self._cancel_copy_feedback()
        self.result_var.set(result.result)
        length = len(result.result)
        if length <= 18:
            size = 22
        elif length <= 30:
            size = 18
        elif length <= 48:
            size = 14
        else:
            size = 11
        self.result_entry.configure(font=self.font(size, bold=True, mono=True))
        self.result_note_var.set(result.result_label)
        if result.truncated:
            note_color = COLORS["danger"]
        elif result.is_repeating:
            note_color = COLORS["accent"]
        else:
            note_color = COLORS["primary_dark"]
        self.result_note_label.configure(fg=note_color)
        self.decimal_var.set(result.decimal_exact)
        decimal_length = len(result.decimal_exact)
        decimal_size = 9 if decimal_length <= 30 else 8
        decimal_justify = "right" if decimal_length <= 22 else "left"
        self.decimal_entry.configure(
            font=self.font(decimal_size, bold=True, mono=True),
            justify=decimal_justify,
        )
        self.decimal_entry.xview_moveto(0)
        self._configure_button(self.copy_button, "secondary", enabled=True)

    def _populate_tree(self, steps: tuple[ConversionStep, ...]) -> None:
        self._clear_tree()
        for index, step in enumerate(steps):
            self.tree.insert(
                "",
                tk.END,
                iid=str(index),
                values=(
                    f"{index + 1:02d}",
                    step.phase,
                    self._compact_text(step.formula, 46),
                    self._compact_text(step.explanation, 24),
                ),
            )

    @staticmethod
    def _compact_text(text: str, limit: int) -> str:
        """列表是目录，过长文本显示省略号；完整内容请看上方当前步骤卡片。"""

        if len(text) <= limit:
            return text
        return text[: limit - 1].rstrip() + "…"

    def _clear_tree(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._tagged_iid = None

    def _render_current_step(self) -> None:
        if self.result is None or not self.result.steps:
            return
        total = len(self.result.steps)
        index = max(0, min(self.current_index, total - 1))
        self.current_index = index
        step = self.result.steps[index]

        self.current_phase_var.set(step.phase)
        self.current_title_var.set(step.title)
        self.current_formula_var.set(step.formula)
        self.current_explanation_var.set(step.explanation)
        self.current_formula_var.set(step.formula)

        current_phase_index = PHASE_ORDER.index(step.phase)
        for index_phase, phase in enumerate(PHASE_ORDER):
            label = self.phase_labels[phase]
            if index_phase < current_phase_index:
                label.configure(bg=COLORS["primary_soft"], fg=COLORS["primary_dark"])
            elif index_phase == current_phase_index:
                label.configure(bg=COLORS["primary"], fg="#FFFFFF")
            else:
                label.configure(bg="#EEF3F8", fg=COLORS["muted"])

        self.progress.configure(maximum=total, value=index + 1)
        self.progress_text_var.set(f"步骤 {index + 1:02d} / {total:02d}")

        iid = str(index)
        if self._tagged_iid and self._tagged_iid != iid and self.tree.exists(self._tagged_iid):
            self.tree.item(self._tagged_iid, tags=())
        if self.tree.exists(iid):
            self.tree.item(iid, tags=("current",))
            self.tree.see(iid)
            self._tagged_iid = iid
        self._update_controls()

    def _update_controls(self) -> None:
        has_steps = self.result is not None and bool(self.result.steps)
        if not has_steps:
            for button, kind in (
                (self.prev_button, "secondary"),
                (self.next_button, "primary"),
                (self.auto_button, "accent"),
                (self.reset_button, "secondary"),
            ):
                self._configure_button(button, kind, enabled=False)
            self.auto_button.configure(text="自动播放")
            return

        total = len(self.result.steps)
        at_start = self.current_index <= 0
        at_end = self.current_index >= total - 1
        self._configure_button(self.prev_button, "secondary", enabled=not at_start)
        self._configure_button(self.next_button, "primary", enabled=not at_end)
        self._configure_button(self.auto_button, "accent", enabled=True)
        self._configure_button(self.reset_button, "secondary", enabled=not at_start)
        if self.auto_playing:
            self.auto_button.configure(text="暂停播放")
        elif at_end:
            self.auto_button.configure(text="重新播放")
        else:
            self.auto_button.configure(text="自动播放")

    def _jump_to(self, index: int) -> None:
        if self.result is None:
            return
        self._stop_auto()
        self.current_index = max(0, min(index, len(self.result.steps) - 1))
        self._render_current_step()

    def previous_step(self) -> None:
        self._jump_to(self.current_index - 1)

    def next_step(self) -> None:
        self._jump_to(self.current_index + 1)

    def restart_steps(self) -> None:
        self._jump_to(0)

    def _stop_auto(self) -> None:
        if self._auto_job is not None:
            try:
                self.root.after_cancel(self._auto_job)
            except tk.TclError:
                pass
            self._auto_job = None
        was_playing = self.auto_playing
        self.auto_playing = False
        if was_playing and hasattr(self, "auto_button"):
            self._update_controls()

    def toggle_auto_play(self) -> None:
        if self.result is None or not self.result.steps:
            return
        if self.auto_playing:
            self._stop_auto()
            return
        if self.current_index >= len(self.result.steps) - 1:
            self.current_index = 0
            self._render_current_step()
        self.auto_playing = True
        self._update_controls()
        self._schedule_auto_next()

    def _schedule_auto_next(self) -> None:
        if not self.auto_playing:
            return
        delay_ms = max(250, int(round(float(self.speed_var.get()) * 1000)))
        self._auto_job = self.root.after(delay_ms, self._auto_tick)

    def _auto_tick(self) -> None:
        self._auto_job = None
        if not self.auto_playing or self.result is None:
            return
        if self.current_index >= len(self.result.steps) - 1:
            self._stop_auto()
            return
        self.current_index += 1
        self._render_current_step()
        if self.auto_playing and self.current_index < len(self.result.steps) - 1:
            self._schedule_auto_next()
        elif self.auto_playing:
            self._stop_auto()

    # ------------------------------------------------------------------ #
    # 输入快捷操作
    # ------------------------------------------------------------------ #
    def load_preset(self, value: str, source_base: int, target_base: int) -> None:
        self._stop_auto()
        self.source_var.set(BASE_LABELS[source_base])
        self.target_var.set(BASE_LABELS[target_base])
        self.input_var.set(value)
        self.convert_input()

    def swap_bases(self) -> None:
        source_base, target_base = self._read_bases()
        self.source_var.set(BASE_LABELS[target_base])
        self.target_var.set(BASE_LABELS[source_base])
        # 进制互换后，原输入对新的源进制可能不合法；统一交给校验逻辑显示错误。
        self.convert_input()

    def copy_result(self) -> None:
        if self.result is None:
            return
        self._cancel_copy_feedback()
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.result.result)
        except tk.TclError:
            return
        self.copy_button.configure(text="已复制")
        self._copy_job = self.root.after(1300, self._restore_copy_button)

    def _cancel_copy_feedback(self) -> None:
        """取消尚未触发的“已复制”恢复任务，并把按钮文字恢复为默认。"""

        if self._copy_job is not None:
            try:
                self.root.after_cancel(self._copy_job)
            except tk.TclError:
                pass
            self._copy_job = None
        if hasattr(self, "copy_button"):
            self.copy_button.configure(text="复制结果")

    def _restore_copy_button(self) -> None:
        self._copy_job = None
        self.copy_button.configure(text="复制结果")


def run() -> None:
    root = tk.Tk()
    BaseConverterApp(root)
    root.mainloop()

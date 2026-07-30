#!/usr/bin/env python3
"""生成 OneNET 产品级鉴权 Token 的桌面工具。"""

import base64
import binascii
import hashlib
import hmac
import tkinter as tk
from tkinter import ttk
from urllib.parse import quote


VERSION = "2018-10-31"
DEFAULT_EXPIRATION_TIME = "7956886942"
SIGN_METHOD = "md5"


def generate_token(
    product_id: str,
    product_password: str,
    expiration_time: str = DEFAULT_EXPIRATION_TIME,
) -> str:
    """根据产品 ID、产品密码和过期时间生成产品级鉴权 Token。"""
    product_id = product_id.strip()
    product_password = product_password.strip()
    expiration_time = expiration_time.strip() or DEFAULT_EXPIRATION_TIME

    if not product_id:
        raise ValueError("产品 ID 不能为空")
    if not product_password:
        raise ValueError("产品密码不能为空")
    if not expiration_time.isdigit() or int(expiration_time) <= 0:
        raise ValueError("et 必须是正整数 Unix 时间戳")

    try:
        key = base64.b64decode(product_password, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("产品密码不是有效的 Base64 字符串") from exc

    resource = f"products/{product_id}"
    string_for_signature = "\n".join(
        (expiration_time, SIGN_METHOD, resource, VERSION)
    )
    digest = hmac.new(
        key,
        string_for_signature.encode("utf-8"),
        digestmod=hashlib.md5,
    ).digest()
    signature = base64.b64encode(digest).decode("ascii")

    return (
        f"version={quote(VERSION, safe='')}"
        f"&res={quote(resource, safe='')}"
        f"&et={expiration_time}"
        f"&method={quote(SIGN_METHOD, safe='')}"
        f"&sign={quote(signature, safe='')}"
    )


class TokenGeneratorApp:
    """OneNET Token 生成器桌面界面。"""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.product_id = tk.StringVar()
        self.product_password = tk.StringVar()
        self.expiration_time = tk.StringVar(value=DEFAULT_EXPIRATION_TIME)
        self.show_password = tk.BooleanVar(value=False)
        self.status = tk.StringVar(value="请输入产品信息后生成 TOKEN")

        self._configure_window()
        self._configure_styles()
        self._build_ui()

    def _configure_window(self) -> None:
        self.root.title("OneNET 鉴权 TOKEN 生成工具")
        self.root.geometry("760x540")
        self.root.minsize(660, 500)
        self.root.configure(background="#f3f6fa")

        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - self.root.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - self.root.winfo_height()) // 2
        self.root.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    def _configure_styles(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Title.TLabel",
            background="#f3f6fa",
            foreground="#183153",
            font=("Microsoft YaHei UI", 20, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background="#f3f6fa",
            foreground="#607086",
            font=("Microsoft YaHei UI", 10),
        )
        style.configure(
            "Field.TLabel",
            background="#ffffff",
            foreground="#24364b",
            font=("Microsoft YaHei UI", 10, "bold"),
        )
        style.configure(
            "Hint.TLabel",
            background="#ffffff",
            foreground="#718096",
            font=("Microsoft YaHei UI", 9),
        )
        style.configure(
            "Status.TLabel",
            background="#ffffff",
            foreground="#607086",
            font=("Microsoft YaHei UI", 9),
        )
        style.configure(
            "Primary.TButton",
            background="#1769e0",
            foreground="#ffffff",
            font=("Microsoft YaHei UI", 10, "bold"),
            padding=(20, 9),
        )
        style.map(
            "Primary.TButton",
            background=[("active", "#0f58c5"), ("pressed", "#0b4cac")],
        )
        style.configure(
            "Secondary.TButton",
            background="#e8eef7",
            foreground="#24405f",
            font=("Microsoft YaHei UI", 10),
            padding=(16, 9),
        )

    def _build_ui(self) -> None:
        container = tk.Frame(
            self.root,
            background="#f3f6fa",
            padx=34,
            pady=24,
        )
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text="OneNET 鉴权 TOKEN 生成工具",
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            container,
            text="产品级鉴权 · HMAC-MD5 · version=2018-10-31",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 18))

        card = tk.Frame(
            container,
            background="#ffffff",
            highlightbackground="#dce4ee",
            highlightthickness=1,
            padx=24,
            pady=20,
        )
        card.pack(fill="both", expand=True)
        card.columnconfigure(1, weight=1)
        card.rowconfigure(7, weight=1)

        ttk.Label(card, text="产品 ID", style="Field.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 18), pady=(0, 14)
        )
        product_entry = ttk.Entry(
            card,
            textvariable=self.product_id,
            font=("Consolas", 11),
        )
        product_entry.grid(row=0, column=1, columnspan=2, sticky="ew", pady=(0, 14))

        ttk.Label(card, text="产品密码", style="Field.TLabel").grid(
            row=1, column=0, sticky="w", padx=(0, 18), pady=(0, 14)
        )
        self.password_entry = ttk.Entry(
            card,
            textvariable=self.product_password,
            show="●",
            font=("Consolas", 11),
        )
        self.password_entry.grid(row=1, column=1, sticky="ew", pady=(0, 14))
        ttk.Checkbutton(
            card,
            text="显示",
            variable=self.show_password,
            command=self._toggle_password,
        ).grid(row=1, column=2, sticky="e", padx=(12, 0), pady=(0, 14))

        ttk.Label(card, text="et 时间戳", style="Field.TLabel").grid(
            row=2, column=0, sticky="w", padx=(0, 18)
        )
        ttk.Entry(
            card,
            textvariable=self.expiration_time,
            font=("Consolas", 11),
        ).grid(row=2, column=1, columnspan=2, sticky="ew")
        ttk.Label(
            card,
            text="留空时使用默认值 7956886942（北京时间 2222-02-22 22:22:22）",
            style="Hint.TLabel",
        ).grid(row=3, column=1, columnspan=2, sticky="w", pady=(5, 16))

        button_bar = tk.Frame(card, background="#ffffff")
        button_bar.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(0, 18))
        ttk.Button(
            button_bar,
            text="生成 TOKEN",
            style="Primary.TButton",
            command=self._generate,
        ).pack(side="left")
        ttk.Button(
            button_bar,
            text="复制 TOKEN",
            style="Secondary.TButton",
            command=self._copy_token,
        ).pack(side="left", padx=(10, 0))
        ttk.Button(
            button_bar,
            text="清空",
            style="Secondary.TButton",
            command=self._clear,
        ).pack(side="left", padx=(10, 0))

        ttk.Label(card, text="鉴权 TOKEN", style="Field.TLabel").grid(
            row=5, column=0, columnspan=3, sticky="w", pady=(0, 7)
        )
        self.token_output = tk.Text(
            card,
            height=6,
            wrap="word",
            relief="solid",
            borderwidth=1,
            background="#f8fafc",
            foreground="#203247",
            insertbackground="#203247",
            font=("Consolas", 10),
            padx=10,
            pady=9,
        )
        self.token_output.grid(
            row=6,
            column=0,
            columnspan=3,
            rowspan=2,
            sticky="nsew",
        )
        self.token_output.configure(state="disabled")

        self.status_label = ttk.Label(
            card,
            textvariable=self.status,
            style="Status.TLabel",
        )
        self.status_label.grid(
            row=8, column=0, columnspan=3, sticky="w", pady=(9, 0)
        )

        product_entry.focus_set()
        self.root.bind("<Return>", lambda _event: self._generate())

    def _toggle_password(self) -> None:
        self.password_entry.configure(show="" if self.show_password.get() else "●")

    def _set_output(self, text: str) -> None:
        self.token_output.configure(state="normal")
        self.token_output.delete("1.0", "end")
        self.token_output.insert("1.0", text)
        self.token_output.configure(state="disabled")

    def _set_status(self, message: str, error: bool = False) -> None:
        self.status.set(message)
        self.status_label.configure(foreground="#c62828" if error else "#1f7a45")

    def _generate(self) -> None:
        try:
            token = generate_token(
                self.product_id.get(),
                self.product_password.get(),
                self.expiration_time.get(),
            )
        except ValueError as exc:
            self._set_output("")
            self._set_status(f"生成失败：{exc}", error=True)
            return

        self._set_output(token)
        self._set_status("TOKEN 生成成功")

    def _copy_token(self) -> None:
        token = self.token_output.get("1.0", "end-1c").strip()
        if not token:
            self._set_status("没有可复制的 TOKEN，请先生成", error=True)
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(token)
        self.root.update()
        self._set_status("TOKEN 已复制到剪贴板")

    def _clear(self) -> None:
        self.product_id.set("")
        self.product_password.set("")
        self.expiration_time.set(DEFAULT_EXPIRATION_TIME)
        self._set_output("")
        self.status_label.configure(foreground="#607086")
        self.status.set("已清空，et 已恢复为默认值")


def main() -> None:
    root = tk.Tk()
    TokenGeneratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

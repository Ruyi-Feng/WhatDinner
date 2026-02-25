import tkinter as tk
from tkinter import messagebox, ttk
import random
import json
import os
import sys

def _get_base_dir():
    """打包成 exe 时，数据文件放在 exe 同目录；否则用脚本所在目录"""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

# --- UI 主题常量 (高对比度、易读) ---
BG_MAIN = "#f0f2f5"
BG_CARD = "#ffffff"
FG_TEXT = "#1a1a2e"
FG_LABEL = "#2d3748"
# 主按钮：浅蓝 + 深蓝字
ACCENT = "#93c5fd"
ACCENT_HOVER = "#7dd3fc"
ACCENT_FG = "#1e3a8a"
# 保存按钮：浅绿 + 深绿字
SUCCESS = "#86efac"
SUCCESS_HOVER = "#6ee7b7"
SUCCESS_FG = "#14532d"
BORDER = "#e2e8f0"
RADIO_FG = "#1e293b"
# 标题略小，正文加大
FONT_TITLE = ("Microsoft YaHei", 14, "bold")
FONT_HEAD = ("Microsoft YaHei", 12, "bold")
FONT_BODY = ("Microsoft YaHei", 12)
FONT_BTN = ("Microsoft YaHei", 12, "bold")
RESULT_FG = "#0f766e"
RESULT_FONT = ("Microsoft YaHei", 13, "bold")
PAD_X = 32
PAD_Y = 8

# --- 初始数据备份 (仅在第一次运行时使用) ---
DEFAULT_DATA = [
    {"name": "文康", "dist": 10, "rating": 4, "explored": 1},
    {"name": "ugarden", "dist": 10, "rating": 4, "explored": 1},
    {"name": "十三姨", "dist": 8, "rating": 6, "explored": 1},
    {"name": "和民", "dist": 8, "rating": 8, "explored": 1},
    {"name": "红茶", "dist": 6, "rating": 8, "explored": 1},
    {"name": "尖东桥下酒吧日料", "dist": 8, "rating": 7, "explored": 1},
    {"name": "太兴", "dist": 8, "rating": 7, "explored": 1},
    {"name": "尖东Pizza", "dist": 6, "rating": 6, "explored": 1},
    {"name": "泰沾面", "dist": 8, "rating": 7, "explored": 1},
    {"name": "元气寿司", "dist": 8, "rating": 7, "explored": 1},
    {"name": "原记", "dist": 8, "rating": 7, "explored": 1},
    {"name": "Number 9", "dist": 8, "rating": 6, "explored": 1},
    {"name": "致富食堂", "dist": 8, "rating": 6, "explored": 1},
    {"name": "谭仔米线", "dist": 7, "rating": 7, "explored": 1},
    {"name": "k11 台湾面", "dist": 4, "rating": 7, "explored": 0},
    {"name": "韩式炸鸡", "dist": 4, "rating": 6, "explored": 0},
    {"name": "鬼金棒拉面", "dist": 6, "rating": 6, "explored": 1},
    {"name": "奥运日料", "dist": 2, "rating": 8, "explored": 0},
    {"name": "启德烤鸭", "dist": 2, "rating": 8, "explored": 0},
    {"name": "启德-老碗会", "dist": 2, "rating": 6, "explored": 0},
    {"name": "港岛-究极堂", "dist": 1, "rating": 8, "explored": 0}
]

CACHE_FILE = os.path.join(_get_base_dir(), "cache.json")

class FoodPickerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("美食决策助手 v1.0")
        self.root.geometry("520x780")
        self.root.configure(bg=BG_MAIN)

        self.load_data()
        self.rating_threshold = 6

        # --- 标题 ---
        tk.Label(
            root, text="🍴 吃饭决策器 (含探索模式)",
            font=FONT_TITLE, fg=FG_TEXT, bg=BG_MAIN
        ).pack(pady=(20, 12))

        # --- 范围选择区 ---
        range_frame = tk.LabelFrame(
            root, text="  选择筛选条件  ",
            padx=PAD_X, pady=PAD_Y * 2,
            bg=BG_CARD, fg=FG_LABEL, font=FONT_HEAD,
            highlightbackground=BORDER, highlightthickness=1
        )
        range_frame.pack(fill="x", padx=40, pady=6)

        self.choice_var = tk.StringVar(value="near")
        modes = [
            ("学校里 (Dist > 9)", "school"),
            ("学校附近 (Dist > 7)", "near"),
            ("周围 (Dist > 5)", "around"),
            ("不限 (默认好评优先)", "all"),
            ("✨ 探索新店 (未去过)", "explore_new"),
        ]
        for text, m in modes:
            tk.Radiobutton(
                range_frame, text=text, variable=self.choice_var, value=m,
                bg=BG_CARD, fg=RADIO_FG, font=FONT_BODY,
                selectcolor=BG_MAIN, activebackground=BG_CARD, activeforeground=FG_TEXT
            ).pack(anchor="w", pady=2)

        # --- 主按钮 ---
        btn_frame = tk.Frame(root, bg=BG_MAIN)
        btn_frame.pack(fill="x", padx=50, pady=18)
        self.btn_pick = tk.Button(
            btn_frame, text="就吃这家了！", command=self.pick_food,
            bg=ACCENT, fg=ACCENT_FG, font=FONT_BTN,
            relief="flat", cursor="hand2", borderwidth=0,
            highlightthickness=0,
            activebackground=ACCENT_HOVER, activeforeground=ACCENT_FG
        )
        self.btn_pick.pack(fill="x", ipady=10, ipadx=20)

        self.result_label = tk.Label(
            root, text="准备好出发了吗？",
            font=RESULT_FONT, fg=RESULT_FG, bg=BG_MAIN
        )
        self.result_label.pack(pady=10)

        ttk.Separator(root, orient="horizontal").pack(fill="x", padx=24, pady=16)

        # --- 添加新店区 ---
        add_frame = tk.LabelFrame(
            root, text="  添加/更新店铺  ",
            padx=PAD_X, pady=PAD_Y * 2,
            bg=BG_CARD, fg=FG_LABEL, font=FONT_HEAD,
            highlightbackground=BORDER, highlightthickness=1
        )
        add_frame.pack(fill="x", padx=40, pady=6)

        fields = [("店名:", "name"), ("距离 (0–10):", "dist"), ("好评 (0–10):", "rate")]
        self.entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(
                add_frame, text=label, bg=BG_CARD, fg=FG_LABEL, font=FONT_BODY
            ).grid(row=i, column=0, sticky="e", pady=4, padx=(0, 8))
            ent = tk.Entry(add_frame, font=FONT_BODY, fg=FG_TEXT, bg="white", insertbackground=FG_TEXT)
            ent.grid(row=i, column=1, pady=4, padx=5, sticky="ew")
            self.entries[key] = ent
        add_frame.columnconfigure(1, weight=1)

        self.explored_var = tk.IntVar(value=0)
        tk.Checkbutton(
            add_frame, text="我已经去过了", variable=self.explored_var,
            bg=BG_CARD, fg=RADIO_FG, font=FONT_BODY,
            activebackground=BG_CARD, activeforeground=FG_TEXT, selectcolor=BG_MAIN
        ).grid(row=3, column=1, sticky="w", pady=6)

        tk.Button(
            add_frame, text="保存到数据文件", command=self.add_store,
            bg=SUCCESS, fg=SUCCESS_FG, font=FONT_BTN,
            relief="flat", cursor="hand2", borderwidth=0, highlightthickness=0,
            activebackground=SUCCESS_HOVER, activeforeground=SUCCESS_FG
        ).grid(row=4, column=0, columnspan=2, pady=14, sticky="we", ipady=6, ipadx=12)

    def load_data(self):
        """从 JSON 加载数据"""
        if os.path.exists(CACHE_FILE):
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                self.stores = json.load(f)
        else:
            self.stores = DEFAULT_DATA
            self.save_data()

    def save_data(self):
        """保存数据到 JSON"""
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.stores, f, ensure_ascii=False, indent=4)

    def pick_food(self):
        mode = self.choice_var.get()
        filtered = []

        if mode == "explore_new":
            # 探索新店逻辑：只选 explored == 0 的店
            filtered = [s for s in self.stores if s.get("explored") == 0]
        else:
            # 常规距离筛选
            if mode == "school":
                filtered = [s for s in self.stores if s["dist"] > 9]
            elif mode == "near":
                filtered = [s for s in self.stores if s["dist"] > 7]
            elif mode == "around":
                filtered = [s for s in self.stores if s["dist"] > 5]
            
            # 兜底
            if not filtered or mode == "all":
                filtered = [s for s in self.stores if s["rating"] >= self.rating_threshold]

        if filtered:
            # 按好评加权随机：评分越高越容易被推荐（权重 = rating + 0.5，避免 0 分完全不被选）
            weights = [s.get("rating", 0) + 0.5 for s in filtered]
            res = random.choices(filtered, weights=weights, k=1)[0]
            status = "🆕 新店!" if res.get("explored") == 0 else "✅ 老地方"
            self.result_label.config(text=f"{status} 推荐：【{res['name']}】\n距离:{res['dist']}  评分:{res['rating']}")
        else:
            msg = "没有未探索的新店了！" if mode == "explore_new" else "没找到符合条件的店。"
            messagebox.showinfo("提示", msg)

    def add_store(self):
        try:
            name = self.entries["name"].get().strip()
            dist = float(self.entries["dist"].get())
            rate = float(self.entries["rate"].get())
            exp = self.explored_var.get()

            if not name: raise ValueError

            # 检查是否已存在，存在则更新，不存在则添加
            for s in self.stores:
                if s["name"] == name:
                    s.update({"dist": dist, "rating": rate, "explored": exp})
                    break
            else:
                self.stores.append({"name": name, "dist": dist, "rating": rate, "explored": exp})

            self.save_data()
            messagebox.showinfo("成功", f"数据已更新并同步至 {CACHE_FILE}")
            for ent in self.entries.values(): ent.delete(0, tk.END)
        except:
            messagebox.showerror("错误", "请检查输入：名称不能为空，数值需为数字。")

if __name__ == "__main__":
    root = tk.Tk()
    app = FoodPickerApp(root)
    root.mainloop()
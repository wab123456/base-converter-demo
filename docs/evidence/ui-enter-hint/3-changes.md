# 改动内容（代码 Diff）

> 仓库：`wab123456/base-converter-demo`
> 分支：`feature/ui-enter-hint`
> 提交：`b8c757d` — `ui: 在开始转换按钮下方添加 Enter 快捷键提示`

---

## 修改文件 1：`src/ui.py`（+10 行）

在 `_build_input_card` 方法中，`self.convert_button.pack(fill=tk.X)` 之后添加：

```diff
         self.convert_button.pack(fill=tk.X)
 
+        self.enter_hint_label = tk.Label(
+            inner,
+            text="按 Enter 也可开始转换",
+            bg=COLORS["card"],
+            fg=COLORS["muted"],
+            font=self.font(8),
+            anchor="center",
+        )
+        self.enter_hint_label.pack(fill=tk.X, pady=(self.px(3), 0))
+
         presets_box = tk.Frame(inner, bg=COLORS["card"])
```

**效果：** 在「开始转换 →」按钮下方显示一行灰色居中文字 **"按 Enter 也可开始转换"**

## 修改文件 2：`screenshots/app-main.png`

重新运行程序截图，更新主界面截图（1267×850），包含新增的提示文字。

---

## 未改动（约束确认）

- ✅ `self.root.title("进位制转换可视化演示器 · Base Converter Demo")` — **第 94 行，完全未动**
- ✅ 其他所有代码逻辑无改动

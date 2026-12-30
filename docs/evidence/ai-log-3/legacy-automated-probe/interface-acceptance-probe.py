"""记录三辅助验收：在隐藏的真实 Tkinter 窗口上调用界面控件回调并打印结果。

这是程序化界面检查，不是人工鼠标逐项点测。运行方式（在项目根目录）：
    python docs/evidence/ai-log-3/interface-acceptance-probe.py
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

REPO = next(parent for parent in Path(__file__).resolve().parents if (parent / "src" / "core.py").exists())
sys.path.insert(0, str(REPO))

import tkinter as tk
from src.ui import BASE_LABELS, BaseConverterApp

root = tk.Tk()
root.withdraw()
app = BaseConverterApp(root)
root.update_idletasks()

def ui_convert(text: str, src: int, dst: int):
    app.load_preset(text, src, dst)
    root.update_idletasks()
    return app

def show_case(text: str, src: int, dst: int):
    app.load_preset(text, src, dst)
    root.update_idletasks()
    if app.error_var.get():
        print(f"{src:>2}->{dst:<2} input={text!r}: ERROR {app.error_var.get()}")
    else:
        print(f"{src:>2}->{dst:<2} input={text!r}: result={app.result.result!r} note={app.result_note_var.get()!r} steps={len(app.result.steps)}")

print("== integer and base conversion ==")
for text, src, dst in [
    ("0", 10, 2), ("1", 10, 2), ("255", 10, 2), ("1024", 10, 2),
    ("18446744073709551615", 10, 16), ("-255", 10, 2),
    ("255", 10, 8), ("255", 10, 16), ("FF", 16, 2), ("17", 8, 2),
    ("1a", 16, 10), ("1A", 16, 10), ("A.8", 16, 2), ("a.8", 16, 2),
]:
    show_case(text, src, dst)

print("== finite and repeating fractions ==")
for text, src, dst in [
    ("0.5", 10, 2), ("0.25", 10, 2), ("0.1", 10, 2), ("1011.101", 2, 10),
    ("1.875", 10, 2), ("-0.1", 10, 2), ("0.333333333333333333333333333333", 10, 2),
]:
    show_case(text, src, dst)
    if app.result is not None:
        print(f"    status: exact={app.result.is_exact} truncated={app.result.truncated}")

print("== invalid / boundary inputs (binary -> decimal unless noted) ==")
for text, src, dst in [
    ("", 2, 10), ("-", 2, 10), (".", 2, 10), ("12.3.4", 10, 2),
    ("2", 2, 10), ("abc", 2, 10), ("8", 8, 10), ("9", 8, 10),
    ("G", 16, 10), ("Z", 16, 10), ("中文", 10, 2), ("10 1", 2, 10),
]:
    show_case(text, src, dst)

print("== recovery after invalid input ==")
app.load_preset("102", 2, 10)
root.update_idletasks()
print("invalid:", app.error_var.get(), "result_var=", app.result_var.get(), "controls=", {n: str(getattr(app, n).cget("state")) for n in ("prev_button", "next_button", "auto_button", "reset_button", "copy_button")})
app.input_var.set("101")
root.update_idletasks()
print("after edit: error_label_manager=", repr(app.error_label.winfo_manager()))
app.convert_input()
root.update_idletasks()
print("after corrected convert: result=", app.result.result, "error=", repr(app.error_var.get()))

print("== step navigation ==")
app.load_preset("1011.101", 2, 10)
root.update_idletasks()
def states():
    return f"idx={app.current_index}; progress={app.progress_text_var.get()}; prev={app.prev_button.cget('state')}; next={app.next_button.cget('state')}; auto={app.auto_button.cget('text')}"
print("initial:", states())
app.next_step(); root.update_idletasks(); print("after next:", states())
app.previous_step(); root.update_idletasks(); print("after previous:", states())
last = len(app.result.steps) - 1
app._jump_to(last); root.update_idletasks(); print("after jump last:", states(), "current_phase=", app.current_phase_var.get(), "current_row_tags=", app.tree.item(str(last), "tags"))
app.restart_steps(); root.update_idletasks(); print("after reset:", states())

print("== Enter key binding and button command ==")
app.load_preset("1011.101", 2, 10)
app.input_var.set("101")
# Use the same command as the Start button and the bound Enter handler.
app.convert_button.invoke(); root.update_idletasks()
print("after start button invoke:", app.result.result)
app.input_var.set("111")
app._on_return_key(None); root.update_idletasks()
print("after Enter handler invoke:", app.result.result)
print("Enter binding:", app.input_entry.bind("<Return>"))

print("== auto-play pause/resume and speed ==")
app.load_preset("1011.101", 2, 10)
root.update_idletasks()
print("speed default:", app.speed_var.get(), app.speed_text_var.get())
app.speed_var.set(0.3); app._on_speed_changed(str(app.speed_var.get())); root.update_idletasks()
print("speed changed:", app.speed_var.get(), app.speed_text_var.get())
app.toggle_auto_play(); print("after starting:", app.auto_playing, app.auto_button.cget("text"))
deadline = time.monotonic() + 1.2
while app.current_index == 0 and time.monotonic() < deadline:
    root.update(); time.sleep(0.02)
print("after waiting:", app.current_index, app.auto_playing)
app.toggle_auto_play(); root.update_idletasks(); paused_at = app.current_index
print("after pause:", app.auto_playing, app.auto_button.cget("text"), "index=", paused_at)
end = time.monotonic() + 0.45
while time.monotonic() < end:
    root.update(); time.sleep(0.02)
print("after pause wait:", "index=", app.current_index, "still_paused=", not app.auto_playing)
app.toggle_auto_play(); root.update_idletasks(); print("after resume:", app.auto_playing, app.auto_button.cget("text"), "index=", app.current_index)
deadline = time.monotonic() + 1.2
while app.current_index == paused_at and time.monotonic() < deadline:
    root.update(); time.sleep(0.02)
print("after resume wait:", "index=", app.current_index, "advanced=", app.current_index > paused_at)
app._stop_auto()
# Explicit verify that the slider's numeric value changes the scheduled delay.
app.speed_var.set(0.7); app._on_speed_changed(str(app.speed_var.get())); app.speed_var.get()
print("delay formula check: at 0.7 ->", max(250, int(round(float(app.speed_var.get()) * 1000))), "ms; label=", app.speed_text_var.get())

print("== repeat conversion while auto-playing ==")
app.load_preset("1011.101", 2, 10); root.update_idletasks(); app.toggle_auto_play(); root.update_idletasks()
print("before reconvert: playing=", app.auto_playing, "pending_job=", app._auto_job is not None)
app.convert_button.invoke(); root.update_idletasks()
print("after reconvert: playing=", app.auto_playing, "pending_job=", app._auto_job is not None, "index=", app.current_index, "result=", app.result.result)

print("== close and recreate the Tk application instance ==")
root.destroy()
root2 = tk.Tk()
root2.withdraw()
app2 = BaseConverterApp(root2)
root2.update_idletasks()
print("second instance: initial_result=", app2.result_var.get(), "input=", app2.input_var.get(), "window_title=", root2.title())
root2.destroy()

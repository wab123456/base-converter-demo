from __future__ import annotations

import time
import tkinter as tk
import unittest

from src.ui import BASE_LABELS, BaseConverterApp


class TestUISmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.root = tk.Tk()
        except tk.TclError as exc:
            raise unittest.SkipTest(f"当前环境无法创建图形窗口：{exc}")
        cls.root.withdraw()
        cls.app = BaseConverterApp(cls.root)
        cls.root.update_idletasks()

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "root"):
            try:
                cls.root.destroy()
            except tk.TclError:
                pass

    def setUp(self):
        self.app._stop_auto()
        self.app.load_preset("1011.101", 2, 10)
        self.root.update_idletasks()

    def test_default_conversion_populates_result_and_steps(self):
        self.assertEqual(self.app.result.result, "11.625")
        self.assertEqual(self.app.result_var.get(), "11.625")
        self.assertEqual(self.app.result_note_var.get(), "有限小数 · 精确值")
        self.assertEqual(len(self.app.tree.get_children()), len(self.app.result.steps))
        self.assertEqual(self.app.progress_text_var.get(), "步骤 01 / 11")
        self.assertEqual(self.app.current_title_var.get(), "按权展开 · 数位 1")
        self.assertEqual(str(self.app.prev_button.cget("state")), tk.DISABLED)
        self.assertEqual(str(self.app.next_button.cget("state")), tk.NORMAL)
        self.assertEqual(self.app.tree.item("0", "tags"), ("current",))

    def test_next_previous_and_jump_update_controls(self):
        self.app.next_step()
        self.assertEqual(self.app.current_index, 1)
        self.assertEqual(str(self.app.prev_button.cget("state")), tk.NORMAL)
        self.app.previous_step()
        self.assertEqual(self.app.current_index, 0)
        self.assertEqual(str(self.app.prev_button.cget("state")), tk.DISABLED)

        last = len(self.app.result.steps) - 1
        self.app._jump_to(last)
        self.assertEqual(self.app.current_phase_var.get(), "结果")
        self.assertEqual(self.app.progress_text_var.get(), f"步骤 {last + 1:02d} / {last + 1:02d}")
        self.assertEqual(str(self.app.next_button.cget("state")), tk.DISABLED)
        self.assertEqual(self.app.auto_button.cget("text"), "重新播放")
        self.assertEqual(self.app.tree.item(str(last), "tags"), ("current",))
        self.assertFalse(self.app.tree.item("0", "tags"))

    def test_repeating_decimal_preset_and_cycle_step(self):
        self.app.load_preset("0.1", 10, 2)
        self.assertEqual(self.app.result.result, "0.0(0011)")
        self.assertEqual(self.app.result_note_var.get(), "循环小数 · 括号内为循环节")
        titles = [step.title for step in self.app.result.steps]
        cycle_index = titles.index("发现循环节")
        self.app._jump_to(cycle_index)
        self.assertEqual(self.app.current_phase_var.get(), "小数")
        self.assertIn("循环节 (0011)", self.app.current_formula_var.get())
        self.assertEqual(self.app.phase_labels["小数"].cget("bg"), "#0F766E")

    def test_invalid_input_shows_inline_error_and_disables_controls(self):
        self.app.source_var.set(BASE_LABELS[2])
        self.app.target_var.set(BASE_LABELS[10])
        self.app.input_var.set("102")
        self.app.convert_input()
        self.assertIsNone(self.app.result)
        self.assertIn("不是合法", self.app.error_var.get())
        self.assertEqual(self.app.result_var.get(), "输入有误")
        self.assertEqual(self.app.tree.get_children(), ())
        self.assertEqual(self.app.progress_text_var.get(), "步骤 0 / 0")
        self.assertIn("pack", self.app.error_label.winfo_manager())
        for button in (
            self.app.prev_button,
            self.app.next_button,
            self.app.auto_button,
            self.app.reset_button,
            self.app.copy_button,
        ):
            self.assertEqual(str(button.cget("state")), tk.DISABLED)

        # 修改输入后错误提示自动收起，重新转换可恢复。
        self.app.input_var.set("101")
        self.assertEqual(self.app.error_var.get(), "")
        self.assertEqual(self.app.error_label.winfo_manager(), "")
        self.app.convert_input()
        self.assertEqual(self.app.result.result, "5")
        self.assertEqual(self.app.error_label.winfo_manager(), "")

    def test_swap_bases_keeps_input_and_converts(self):
        self.app.load_preset("101", 2, 10)
        self.app.swap_bases()
        self.assertEqual(self.app.source_var.get(), BASE_LABELS[10])
        self.assertEqual(self.app.target_var.get(), BASE_LABELS[2])
        self.assertEqual(self.app.input_var.get(), "101")
        self.assertEqual(self.app.result.result, "1100101")

    def test_copy_result_sets_clipboard_and_feedback(self):
        self.app.copy_result()
        try:
            clipboard = self.root.clipboard_get()
        except tk.TclError:
            self.skipTest("当前桌面环境不支持剪贴板访问")
        self.assertEqual(clipboard, "11.625")
        self.assertEqual(self.app.copy_button.cget("text"), "已复制")
        self.app._restore_copy_button()
        self.assertEqual(self.app.copy_button.cget("text"), "复制结果")

    def test_copy_feedback_resets_on_error_and_next_success(self):
        self.app.copy_result()
        if self.app.copy_button.cget("text") != "已复制":
            self.skipTest("当前桌面环境不支持剪贴板访问")
        self.app.input_var.set("102")
        self.app.convert_input()
        self.assertEqual(self.app.copy_button.cget("text"), "复制结果")
        self.assertIsNone(self.app._copy_job)
        self.app.input_var.set("101")
        self.app.convert_input()
        self.assertEqual(self.app.result.result, "5")
        self.assertEqual(self.app.copy_button.cget("text"), "复制结果")
        self.assertEqual(str(self.app.copy_button.cget("state")), tk.NORMAL)

    def test_long_exact_decimal_uses_scrollable_single_line_entry(self):
        self.app.load_preset("0." + "F" * 63, 16, 10)
        result = self.app.result
        self.assertIsNotNone(result)
        self.assertFalse(result.truncated)
        self.assertGreater(len(result.decimal_exact), 200)
        self.assertEqual(self.app.decimal_var.get(), result.decimal_exact)
        self.assertEqual(str(self.app.decimal_entry.cget("state")), "readonly")
        self.root.update_idletasks()
        # 精确值栏必须是固定单行高度，不能因 200+ 字符而被撑高或裁切。
        self.assertLess(self.app.decimal_entry.winfo_reqheight(), self.app.px(36))

    def test_auto_play_advances_and_can_pause(self):
        self.app.speed_var.set(0.3)
        self.app.toggle_auto_play()
        self.assertTrue(self.app.auto_playing)
        self.assertEqual(self.app.auto_button.cget("text"), "暂停播放")
        deadline = time.monotonic() + 1.0
        while self.app.current_index == 0 and time.monotonic() < deadline:
            self.root.update()
            time.sleep(0.02)
        self.assertGreaterEqual(self.app.current_index, 1)
        self.app.toggle_auto_play()
        self.assertFalse(self.app.auto_playing)
        self.assertIsNone(self.app._auto_job)

    def test_auto_play_restarts_at_end_and_stops_after_last_step(self):
        self.app.load_preset("0", 2, 10)
        self.app._jump_to(len(self.app.result.steps) - 1)
        self.app.speed_var.set(0.3)
        self.app.toggle_auto_play()
        self.assertTrue(self.app.auto_playing)
        self.assertEqual(self.app.current_index, 0)
        deadline = time.monotonic() + 2.2
        while self.app.auto_playing and time.monotonic() < deadline:
            self.root.update()
            time.sleep(0.02)
        self.assertFalse(self.app.auto_playing)
        self.assertEqual(self.app.current_index, len(self.app.result.steps) - 1)
        self.assertEqual(self.app.auto_button.cget("text"), "重新播放")


if __name__ == "__main__":
    unittest.main(verbosity=2)

#!/usr/bin/env python3
"""
Kalkulator iPhone Style v2 — Python + PyQt6
✓ Mode Standard & Saintifik (sin, cos, tan, log, sqrt, dll)
✓ History perhitungan (panel geser)
✓ Pemisah ribuan: 1.000.000 atau 1,000,000
✓ Desimal: titik (.) atau koma (,) — gaya Indonesia
✓ Keyboard support
"""

import sys
import math
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGridLayout,
    QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QScrollArea, QFrame, QSizePolicy
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QSize
from PyQt6.QtGui import QFont, QColor, QPalette, QIcon

# ─────────────────────── Warna ────────────────────────────────
DARK_BG        = "#1C1C1E"
BTN_DARK       = "#3A3A3C"
BTN_DARK_H     = "#636366"
BTN_LIGHT      = "#D4D4D8"
BTN_LIGHT_H    = "#A1A1AA"
BTN_ORANGE     = "#FF9F0A"
BTN_ORANGE_H   = "#FFBF47"
BTN_SCI        = "#2C2C2E"
BTN_SCI_H      = "#48484A"
TEXT_WHITE     = "#FFFFFF"
TEXT_DARK      = "#18181B"
TEXT_ORANGE    = "#FF9F0A"
TEXT_GRAY      = "#8E8E93"
ACCENT         = "#FF9F0A"
HISTORY_BG     = "#2C2C2E"
HISTORY_LINE   = "#3A3A3C"

GLOBAL_STYLE = f"""
QMainWindow, QWidget#root {{
    background: {DARK_BG};
}}
QScrollArea {{
    background: {HISTORY_BG};
    border: none;
}}
QWidget#hist_inner {{
    background: {HISTORY_BG};
}}
QLabel#hist_item {{
    color: {TEXT_WHITE};
    font-size: 14px;
    padding: 6px 12px;
    border-bottom: 1px solid {HISTORY_LINE};
}}
QLabel#hist_expr {{
    color: {TEXT_GRAY};
    font-size: 11px;
    padding: 4px 12px 0 12px;
}}
QLabel#hist_title {{
    color: {TEXT_GRAY};
    font-size: 12px;
    font-weight: 600;
    padding: 8px 12px 4px 12px;
    letter-spacing: 1px;
}}
QLabel#mode_badge {{
    color: {ACCENT};
    font-size: 11px;
    font-weight: 700;
    padding: 2px 8px;
    border: 1px solid {ACCENT};
    border-radius: 8px;
    background: transparent;
}}
QLabel#sep_badge {{
    color: #A1A1AA;
    font-size: 11px;
    font-weight: 600;
    padding: 2px 8px;
    border: 1px solid #48484A;
    border-radius: 8px;
    background: transparent;
}}
"""


# ──────────────────────── Tombol ──────────────────────────────
class CalcButton(QPushButton):
    def __init__(self, label, btn_type="dark", wide=False, small=False, parent=None):
        super().__init__(label, parent)
        self.btn_type  = btn_type
        self.wide      = wide
        self.small     = small
        self.is_active = False
        self._apply_style()

        # [UBAH] Tinggi lebih proporsional; lebar diatur oleh grid (Expanding)
        h = 54 if small else 80
        self.setFixedHeight(h)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        # Tombol "0" lebar — min-width saja, sisanya grid yang atur
        if wide:
            self.setMinimumWidth(120)

        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def _apply_style(self):
        # [UBAH] Font dan border-radius disesuaikan dengan ukuran tombol baru
        fs   = "15px" if self.small else "26px"
        fw   = "500"
        rad  = "27px" if self.small else "40px"

        if self.btn_type == "dark":
            bg, bgh, col = BTN_DARK, BTN_DARK_H, TEXT_WHITE
        elif self.btn_type == "light":
            bg, bgh, col = BTN_LIGHT, BTN_LIGHT_H, TEXT_DARK
            fw = "600"
        elif self.btn_type == "orange":
            if self.is_active:
                bg, bgh, col = TEXT_WHITE, BTN_LIGHT_H, TEXT_ORANGE
            else:
                bg, bgh, col = BTN_ORANGE, BTN_ORANGE_H, TEXT_WHITE
        elif self.btn_type == "sci":
            bg, bgh, col = BTN_SCI, BTN_SCI_H, TEXT_WHITE
            fw = "400"
        else:
            bg, bgh, col = BTN_DARK, BTN_DARK_H, TEXT_WHITE

        self.setStyleSheet(f"""
            QPushButton {{
                background: {bg};
                color: {col};
                border-radius: {rad};
                font-size: {fs};
                font-weight: {fw};
                border: none;
            }}
            QPushButton:pressed {{
                background: {bgh};
            }}
        """)

    def set_active(self, v):
        self.is_active = v
        self._apply_style()


# ──────────────────────── Panel History ───────────────────────
class HistoryPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(260)
        self.setObjectName("hist_panel")
        self.setStyleSheet(f"background: {HISTORY_BG}; border-left: 1px solid #3A3A3C;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        title = QLabel("RIWAYAT")
        title.setObjectName("hist_title")
        layout.addWidget(title)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {HISTORY_LINE};")
        layout.addWidget(sep)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.inner = QWidget()
        self.inner.setObjectName("hist_inner")
        self.inner_layout = QVBoxLayout(self.inner)
        self.inner_layout.setContentsMargins(0, 0, 0, 0)
        self.inner_layout.setSpacing(0)
        self.inner_layout.addStretch()

        self.scroll.setWidget(self.inner)
        layout.addWidget(self.scroll)

        # Tombol hapus
        clear_btn = QPushButton("Hapus Semua")
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {TEXT_ORANGE};
                font-size: 13px;
                font-weight: 600;
                border: none;
                padding: 10px;
            }}
            QPushButton:pressed {{ color: #FFBF47; }}
        """)
        clear_btn.clicked.connect(self.clear_history)
        layout.addWidget(clear_btn)

        self.entries = []

    def add_entry(self, expr: str, result: str):
        self.entries.append((expr, result))
        lbl_expr = QLabel(expr)
        lbl_expr.setObjectName("hist_expr")
        lbl_expr.setWordWrap(True)
        lbl_expr.setAlignment(Qt.AlignmentFlag.AlignRight)
        lbl_res = QLabel(result)
        lbl_res.setObjectName("hist_item")
        lbl_res.setAlignment(Qt.AlignmentFlag.AlignRight)
        lbl_res.setWordWrap(True)

        idx = self.inner_layout.count() - 1
        self.inner_layout.insertWidget(idx, lbl_expr)
        self.inner_layout.insertWidget(idx + 1, lbl_res)

        self.scroll.verticalScrollBar().setValue(
            self.scroll.verticalScrollBar().maximum()
        )

    def clear_history(self):
        self.entries.clear()
        while self.inner_layout.count() > 1:
            item = self.inner_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()


# ──────────────────────── Main Window ─────────────────────────
class Calculator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kalkulator")
        self.setStyleSheet(GLOBAL_STYLE)

        # ── State ──
        self.decimal_sep    = ","
        self.thousand_sep   = "."
        self.show_thousand  = True
        self.sci_mode       = False
        self.result_str     = "0"
        self.waiting_op     = False
        self.last_op        = None
        self.last_num       = None
        self.just_result    = False
        self.op_buttons     = {}
        self._dot_btn       = None
        self.history_visible= False
        self.angle_deg      = True

        self._build_ui()
        self._set_window_size()

    def _set_window_size(self):
        # [UBAH] Lebar tetap 392px (+ 260px history panel jika terbuka)
        # Tinggi dibedakan: 660px standar, 780px saintifik (9 baris tombol)
        w = 652 if self.history_visible else 392
        h = 780 if self.sci_mode else 660
        self.setFixedSize(w, h)

    # ─── BUILD UI ─────────────────────────────────────────────
    def _build_ui(self):
        central = QWidget()
        central.setObjectName("root")
        self.setCentralWidget(central)

        self.root_hbox = QHBoxLayout(central)
        self.root_hbox.setContentsMargins(0, 0, 0, 0)
        self.root_hbox.setSpacing(0)

        # ── Kiri: kalkulator utama
        self.calc_widget = QWidget()
        self.calc_widget.setObjectName("root")
        # [UBAH] Lebar naik dari 360 → 392px untuk napas lebih lega
        self.calc_widget.setFixedWidth(392)
        calc_vbox = QVBoxLayout(self.calc_widget)
        # [UBAH] Margin lebih longgar; spacing diatur manual per-bagian
        calc_vbox.setContentsMargins(14, 24, 14, 14)
        calc_vbox.setSpacing(0)
        self.root_hbox.addWidget(self.calc_widget)

        # ── Kanan: history panel
        self.hist_panel = HistoryPanel()
        self.hist_panel.setVisible(False)
        self.root_hbox.addWidget(self.hist_panel)

        # ── Baris atas: badge-badge
        top_row = QHBoxLayout()
        # [UBAH] Jarak antar badge lebih rapi
        top_row.setSpacing(8)

        self.sci_badge = QLabel("STD")
        self.sci_badge.setObjectName("mode_badge")
        self.sci_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sci_badge.mousePressEvent = lambda _: self._toggle_sci()
        top_row.addWidget(self.sci_badge)

        self.ang_badge = QLabel("DEG")
        self.ang_badge.setObjectName("sep_badge")
        self.ang_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ang_badge.mousePressEvent = lambda _: self._toggle_angle()
        self.ang_badge.setVisible(False)
        top_row.addWidget(self.ang_badge)

        top_row.addStretch()

        self.sep_badge = QLabel("DES:,  RIB:.")
        self.sep_badge.setObjectName("sep_badge")
        self.sep_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sep_badge.mousePressEvent = lambda _: self._toggle_sep()
        top_row.addWidget(self.sep_badge)

        self.hist_badge = QLabel("⏱ Riwayat")
        self.hist_badge.setObjectName("sep_badge")
        self.hist_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.hist_badge.mousePressEvent = lambda _: self._toggle_history()
        top_row.addWidget(self.hist_badge)

        calc_vbox.addLayout(top_row)
        calc_vbox.addSpacing(10)

        # ── Display ekspresi
        self.expr_label = QLabel("")
        self.expr_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.expr_label.setStyleSheet(f"""
            color: {TEXT_GRAY}; font-size: 18px; font-weight: 400;
            padding: 0 8px; min-height: 32px;
        """)
        calc_vbox.addWidget(self.expr_label)

        # ── Display utama
        self.main_label = QLabel("0")
        self.main_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)
        self.main_label.setWordWrap(False)
        self.main_label.setMinimumHeight(96)
        self._set_main_font(72)
        calc_vbox.addWidget(self.main_label)

        # [UBAH] Jarak display → tombol lebih lapang
        calc_vbox.addSpacing(14)

        # ── Grid tombol
        self.btn_grid = QGridLayout()
        # [UBAH] Kolom sama rata — tombol tidak perlu pakai setFixedWidth lagi
        for col in range(4):
            self.btn_grid.setColumnStretch(col, 1)
        calc_vbox.addLayout(self.btn_grid)

        self._build_buttons()
        self._update_badges()

    # ─── BUILD BUTTONS ────────────────────────────────────────
    def _build_buttons(self):
        while self.btn_grid.count():
            item = self.btn_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.op_buttons.clear()
        self._dot_btn = None

        if self.sci_mode:
            # [UBAH] Mode saintifik: spacing lebih kecil agar 9 baris muat
            self.btn_grid.setSpacing(10)
            self._build_sci_buttons()
        else:
            # [UBAH] Mode standar: spacing lebih longgar untuk 5 baris
            self.btn_grid.setSpacing(12)
            self._build_std_buttons()

    def _build_std_buttons(self):
        sep = self.decimal_sep
        layout = [
            ("AC",   "light", 0, 0, False, 1),
            ("+/−",  "light", 0, 1, False, 1),
            ("%",    "light", 0, 2, False, 1),
            ("÷",    "orange",0, 3, False, 1),
            ("7",    "dark",  1, 0, False, 1),
            ("8",    "dark",  1, 1, False, 1),
            ("9",    "dark",  1, 2, False, 1),
            ("×",    "orange",1, 3, False, 1),
            ("4",    "dark",  2, 0, False, 1),
            ("5",    "dark",  2, 1, False, 1),
            ("6",    "dark",  2, 2, False, 1),
            ("−",    "orange",2, 3, False, 1),
            ("1",    "dark",  3, 0, False, 1),
            ("2",    "dark",  3, 1, False, 1),
            ("3",    "dark",  3, 2, False, 1),
            ("+",    "orange",3, 3, False, 1),
            ("0",    "dark",  4, 0, True,  2),
            (sep,    "dark",  4, 2, False, 1),
            ("=",    "orange",4, 3, False, 1),
        ]
        self._add_buttons(layout, small=False)

    def _build_sci_buttons(self):
        sep = self.decimal_sep
        layout = [
            ("sin",  "sci", 0, 0, False, 1),
            ("cos",  "sci", 0, 1, False, 1),
            ("tan",  "sci", 0, 2, False, 1),
            ("π",    "sci", 0, 3, False, 1),
            ("sin⁻¹","sci", 1, 0, False, 1),
            ("cos⁻¹","sci", 1, 1, False, 1),
            ("tan⁻¹","sci", 1, 2, False, 1),
            ("e",    "sci", 1, 3, False, 1),
            ("√",    "sci", 2, 0, False, 1),
            ("x²",   "sci", 2, 1, False, 1),
            ("xʸ",   "sci", 2, 2, False, 1),
            ("log",  "sci", 2, 3, False, 1),
            ("(",    "sci", 3, 0, False, 1),
            (")",    "sci", 3, 1, False, 1),
            ("1/x",  "sci", 3, 2, False, 1),
            ("ln",   "sci", 3, 3, False, 1),
            ("AC",   "light", 4, 0, False, 1),
            ("+/−",  "light", 4, 1, False, 1),
            ("%",    "light", 4, 2, False, 1),
            ("÷",    "orange",4, 3, False, 1),
            ("7",    "dark",  5, 0, False, 1),
            ("8",    "dark",  5, 1, False, 1),
            ("9",    "dark",  5, 2, False, 1),
            ("×",    "orange",5, 3, False, 1),
            ("4",    "dark",  6, 0, False, 1),
            ("5",    "dark",  6, 1, False, 1),
            ("6",    "dark",  6, 2, False, 1),
            ("−",    "orange",6, 3, False, 1),
            ("1",    "dark",  7, 0, False, 1),
            ("2",    "dark",  7, 1, False, 1),
            ("3",    "dark",  7, 2, False, 1),
            ("+",    "orange",7, 3, False, 1),
            ("0",    "dark",  8, 0, True,  2),
            (sep,    "dark",  8, 2, False, 1),
            ("=",    "orange",8, 3, False, 1),
        ]
        self._add_buttons(layout, small=True)

    def _add_buttons(self, layout, small=False):
        for item in layout:
            label, btype, row, col, wide, span = item
            btn = CalcButton(label, btype, wide, small)
            self.btn_grid.addWidget(btn, row, col, 1, span)
            btn.clicked.connect(lambda checked, l=label: self._on_button(l))
            if btype == "orange" and label != "=":
                self.op_buttons[label] = btn
            if label == self.decimal_sep and btype == "dark":
                self._dot_btn = btn

    # ─── TOGGLE ───────────────────────────────────────────────
    def _toggle_sci(self):
        self.sci_mode = not self.sci_mode
        self._build_buttons()
        self._update_badges()
        self._set_window_size()

    def _toggle_angle(self):
        self.angle_deg = not self.angle_deg
        self._update_badges()

    def _toggle_sep(self):
        if self.decimal_sep == ",":
            self.decimal_sep  = "."
            self.thousand_sep = ","
        else:
            self.decimal_sep  = ","
            self.thousand_sep = "."
        tmp = self.result_str.replace(self.thousand_sep, "")
        if self.decimal_sep == ",":
            tmp = tmp.replace(".", ",")
        else:
            tmp = tmp.replace(",", ".")
        self.result_str = tmp
        if self._dot_btn:
            self._dot_btn.setText(self.decimal_sep)
        self._update_badges()
        self._refresh_display()

    def _toggle_history(self):
        self.history_visible = not self.history_visible
        self.hist_panel.setVisible(self.history_visible)
        self._set_window_size()

    def _update_badges(self):
        self.sci_badge.setText("SCI" if self.sci_mode else "STD")
        self.ang_badge.setVisible(self.sci_mode)
        self.ang_badge.setText("DEG" if self.angle_deg else "RAD")
        self.sep_badge.setText(
            f"DES:{self.decimal_sep}  RIB:{self.thousand_sep}"
        )

    # ─── BUTTON HANDLER ───────────────────────────────────────
    def _on_button(self, label):
        sci_unary = {
            "sin", "cos", "tan", "sin⁻¹", "cos⁻¹", "tan⁻¹",
            "√", "x²", "log", "ln", "1/x"
        }
        if label == "AC":
            self._clear_all()
        elif label == "+/−":
            self._negate()
        elif label == "%":
            self._percent()
        elif label in ("÷", "×", "−", "+", "xʸ"):
            self._set_operator(label)
        elif label == "=":
            self._calculate()
        elif label in (self.decimal_sep, "."):
            self._input_decimal()
        elif label == "π":
            self._input_const(math.pi)
        elif label == "e":
            self._input_const(math.e)
        elif label == "(":
            self._open_paren()
        elif label == ")":
            self._close_paren()
        elif label in sci_unary:
            self._apply_sci(label)
        elif label.isdigit():
            self._input_digit(label)

    # ─── LOGIC ────────────────────────────────────────────────
    def _clear_all(self):
        self.result_str   = "0"
        self.waiting_op   = False
        self.last_op      = None
        self.last_num     = None
        self.just_result  = False
        self._paren_open  = False
        self._deactivate_ops()
        self.expr_label.setText("")
        self._refresh_display()

    def _negate(self):
        val = self._to_float(self.result_str)
        self.result_str = self._fmt(-val)
        self._refresh_display()

    def _percent(self):
        val = self._to_float(self.result_str)
        self.result_str = self._fmt(val / 100)
        self._refresh_display()

    def _input_const(self, val):
        self._deactivate_ops()
        self.result_str  = self._fmt(val)
        self.just_result = False
        self.waiting_op  = False
        self._refresh_display()

    def _open_paren(self):
        pass

    def _close_paren(self):
        pass

    def _apply_sci(self, fn):
        val = self._to_float(self.result_str)
        try:
            if fn == "sin":
                r = math.sin(math.radians(val) if self.angle_deg else val)
            elif fn == "cos":
                r = math.cos(math.radians(val) if self.angle_deg else val)
            elif fn == "tan":
                r = math.tan(math.radians(val) if self.angle_deg else val)
            elif fn == "sin⁻¹":
                r = math.degrees(math.asin(val)) if self.angle_deg else math.asin(val)
            elif fn == "cos⁻¹":
                r = math.degrees(math.acos(val)) if self.angle_deg else math.acos(val)
            elif fn == "tan⁻¹":
                r = math.degrees(math.atan(val)) if self.angle_deg else math.atan(val)
            elif fn == "√":
                r = math.sqrt(val)
            elif fn == "x²":
                r = val ** 2
            elif fn == "log":
                r = math.log10(val)
            elif fn == "ln":
                r = math.log(val)
            elif fn == "1/x":
                r = 1 / val
            else:
                r = val
        except (ValueError, ZeroDivisionError):
            self.result_str = "Error"
            self.expr_label.setText("")
            self._refresh_display()
            return

        expr = f"{fn}({self._display_str(val)})"
        self.expr_label.setText(expr)
        self.result_str  = self._fmt(r)
        self.just_result = True
        self._refresh_display()
        self.hist_panel.add_entry(expr, self.result_str)

    def _input_digit(self, d):
        self._deactivate_ops()
        if self.waiting_op or self.just_result:
            self.result_str  = d
            self.waiting_op  = False
            self.just_result = False
        else:
            raw = self._raw_str(self.result_str)
            if raw == "0":
                self.result_str = d
            else:
                digits = raw.replace("-","").replace(self.decimal_sep,"")
                if len(digits) < 12:
                    self.result_str = self._fmt_raw(raw + d)
        self._refresh_display()

    def _input_decimal(self):
        self._deactivate_ops()
        sep = self.decimal_sep
        raw = self._raw_str(self.result_str)
        if self.waiting_op or self.just_result:
            self.result_str  = "0" + sep
            self.waiting_op  = False
            self.just_result = False
        elif sep not in raw:
            self.result_str = self._fmt_raw(raw + sep)
        self._refresh_display()

    def _set_operator(self, op):
        if self.last_op and self.waiting_op:
            self.last_op = op
            self._deactivate_ops()
            if op in self.op_buttons:
                self.op_buttons[op].set_active(True)
            expr = self._display_str(self.last_num) + f" {op}"
            self.expr_label.setText(expr)
            return

        if self.last_op and not self.waiting_op:
            self._calculate(keep_op=True)

        self.last_num    = self._to_float(self.result_str)
        self.last_op     = op
        self.waiting_op  = True
        self.just_result = False

        self._deactivate_ops()
        if op in self.op_buttons:
            self.op_buttons[op].set_active(True)

        expr = self._display_str(self.last_num) + f" {op}"
        self.expr_label.setText(expr)
        self._refresh_display()

    def _calculate(self, keep_op=False):
        if self.last_op is None:
            return

        a = self.last_num
        b = self._to_float(self.result_str)
        op = self.last_op

        expr_text = f"{self._display_str(a)} {op} {self._display_str(b)} ="
        self.expr_label.setText(expr_text)

        try:
            if op == "+":     result = a + b
            elif op == "−":   result = a - b
            elif op == "×":   result = a * b
            elif op == "xʸ":  result = a ** b
            elif op == "÷":
                if b == 0:
                    self.result_str = "Error"
                    self.expr_label.setText("")
                    self.last_op = self.last_num = None
                    self.waiting_op = False
                    self._deactivate_ops()
                    self._refresh_display()
                    return
                result = a / b
            else:
                result = b
        except Exception:
            result = 0

        res_str = self._fmt(result)

        if not keep_op:
            self.hist_panel.add_entry(expr_text.replace(" =",""), res_str)

        self.result_str  = res_str
        if not keep_op:
            self.last_op = self.last_num = None
            self.waiting_op  = False
            self.just_result = True
            self._deactivate_ops()
        else:
            self.last_num   = result
            self.waiting_op = True
        self._refresh_display()

    def _deactivate_ops(self):
        for btn in self.op_buttons.values():
            btn.set_active(False)

    # ─── FORMAT ───────────────────────────────────────────────
    def _to_float(self, s: str) -> float:
        try:
            clean = s.replace(self.thousand_sep, "").replace(self.decimal_sep, ".")
            return float(clean)
        except ValueError:
            return 0.0

    def _raw_str(self, s: str) -> str:
        return s.replace(self.thousand_sep, "")

    def _fmt(self, val: float) -> str:
        if val != val:
            return "Error"
        if abs(val) == float('inf'):
            return "Error"
        if val == int(val) and abs(val) < 1e13:
            return self._fmt_int(int(val))
        else:
            s = f"{val:.10g}"
            if "." in s:
                int_part, dec_part = s.split(".")
                int_fmt = self._fmt_int_str(int_part)
                dec_part = dec_part.rstrip("0")
                if dec_part:
                    return int_fmt + self.decimal_sep + dec_part
                else:
                    return int_fmt
            else:
                return self._fmt_int_str(s)

    def _fmt_int(self, n: int) -> str:
        return self._fmt_int_str(str(n))

    def _fmt_int_str(self, s: str) -> str:
        if not self.show_thousand:
            return s
        neg = s.startswith("-")
        digits = s.lstrip("-")
        result = ""
        for i, c in enumerate(reversed(digits)):
            if i > 0 and i % 3 == 0:
                result = self.thousand_sep + result
            result = c + result
        return ("-" if neg else "") + result

    def _fmt_raw(self, raw: str) -> str:
        sep = self.decimal_sep
        if sep in raw:
            int_part, dec_part = raw.split(sep, 1)
            return self._fmt_int_str(int_part) + sep + dec_part
        else:
            return self._fmt_int_str(raw)

    def _display_str(self, val: float) -> str:
        return self._fmt(val)

    # ─── DISPLAY ──────────────────────────────────────────────
    def _set_main_font(self, size):
        self.main_label.setStyleSheet(f"""
            QLabel {{
                color: {TEXT_WHITE};
                font-size: {size}px;
                font-weight: 200;
                padding: 0 8px 4px 8px;
            }}
        """)

    def _refresh_display(self):
        txt = self.result_str
        ln  = len(txt.replace("-","").replace(self.thousand_sep,""))
        if ln <= 7:    size = 66
        elif ln <= 9:  size = 52
        elif ln <= 11: size = 40
        else:          size = 30
        self._set_main_font(size)
        self.main_label.setText(txt)

    # ─── KEYBOARD ─────────────────────────────────────────────
    def keyPressEvent(self, event):
        key  = event.key()
        text = event.text()

        if text in "0123456789":
            self._on_button(text)
        elif text in (".", ","):
            self._input_decimal()
        elif text == "+":   self._on_button("+")
        elif text == "-":   self._on_button("−")
        elif text == "*":   self._on_button("×")
        elif text == "/":   self._on_button("÷")
        elif text == "%":   self._on_button("%")
        elif text == "^":   self._on_button("xʸ")
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Equal):
            self._on_button("=")
        elif key in (Qt.Key.Key_Backspace, Qt.Key.Key_Delete):
            raw = self._raw_str(self.result_str)
            if len(raw) > 1:
                self.result_str = self._fmt_raw(raw[:-1])
                self._refresh_display()
            else:
                self._on_button("AC")
        elif key == Qt.Key.Key_Escape:
            self._on_button("AC")


# ──────────────────────── Entry ───────────────────────────────
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Kalkulator")
    pal = QPalette()
    pal.setColor(QPalette.ColorRole.Window, QColor(DARK_BG))
    pal.setColor(QPalette.ColorRole.WindowText, QColor(TEXT_WHITE))
    app.setPalette(pal)
    win = Calculator()
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()

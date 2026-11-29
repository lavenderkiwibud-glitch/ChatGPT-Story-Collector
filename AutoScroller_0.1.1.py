
import sys
import json
import os
from pathlib import Path

from PySide6.QtCore import (
    Qt, QTimer, QObject, Signal, QRect
)
from PySide6.QtGui import QFont, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QComboBox,
    QSlider,
    QCheckBox,
    QFileDialog,
    QMessageBox,
    QScrollArea,
    QDialog,
    QKeySequenceEdit,
)

from pynput import mouse, keyboard


APP_NAME = "Story Collector"
VERSION = "0.1.1"

APP_DIR = Path(
    os.getenv("LOCALAPPDATA") or Path.home()
) / "StoryCollector"

APP_DIR.mkdir(parents=True, exist_ok=True)

SETTINGS_FILE = APP_DIR / "scroller_settings.json"

BASE_DIR = (
    Path(sys.executable).parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)

DEFAULT_HOTKEYS = {
    "pause": "F6",
    "up": "F7",
    "down": "F8",
    "stop": "F9",
    "load_collector": "F10",
    "export_json": "F11",
}

HOTKEY_ACTIONS = {
    "pause": "Pause / resume",
    "up": "Scroll up",
    "down": "Scroll down",
    "stop": "Emergency stop",
    "load_collector": "Copy collector script",
    "export_json": "Copy JSON command",
}

DEFAULT_SETTINGS = {
    "amount": 1,
    "interval": 500,
    "direction": "Down",
    "delay": 3,
    "always_on_top": True,
    "javascript_path": "",
    "window_geometry": None,
    "hotkeys": DEFAULT_HOTKEYS.copy(),
}

PRESETS = {
    "Slow": (1, 1000),
    "Balanced": (1, 500),
    "Fast": (3, 150),
}


STYLESHEET = """
QWidget {
    background-color: #17171c;
    color: #ededf2;
    font-family: "Segoe UI";
    font-size: 13px;
}

QFrame#panel {
    background-color: #222229;
    border: 1px solid #34343e;
    border-radius: 10px;
}

QFrame#panel QLabel,
QFrame#panel QCheckBox {
    background-color: transparent;
}

QLabel#title {
    font-size: 23px;
    font-weight: bold;
}

QLabel#subtitle {
    color: #9999aa;
    font-size: 12px;
}

QLabel#section {
    font-size: 14px;
    font-weight: bold;
}

QLabel#muted {
    color: #9999aa;
}

QLabel#value {
    color: #c4b5fd;
    font-weight: bold;
}

QPushButton {
    background-color: #30303a;
    border: 1px solid #42424e;
    border-radius: 7px;
    padding: 8px 10px;
}

QPushButton:hover {
    background-color: #40404d;
}

QPushButton:pressed {
    background-color: #25252e;
}

QPushButton:disabled {
    color: #666674;
    background-color: #25252c;
    border-color: #34343e;
}

QPushButton#primary {
    background-color: #7054c7;
    border: 1px solid #9275e8;
    color: white;
    font-weight: bold;
}

QPushButton#primary:hover {
    background-color: #8266d9;
}

QPushButton#primary:disabled {
    background-color: #39304d;
    color: #80748f;
    border-color: #4b405f;
}

QPushButton#danger {
    background-color: #65313c;
    border: 1px solid #914655;
    color: #ffd9df;
}

QPushButton#danger:hover {
    background-color: #803c4b;
}

QPushButton#danger:disabled {
    background-color: #39272d;
    color: #80666d;
    border-color: #493139;
}

QComboBox {
    background-color: #30303a;
    border: 1px solid #42424e;
    border-radius: 6px;
    padding: 7px;
}

QComboBox QAbstractItemView {
    background-color: #30303a;
    selection-background-color: #7054c7;
}

QSlider::groove:horizontal {
    background-color: #41414c;
    height: 5px;
    border-radius: 2px;
}

QSlider::sub-page:horizontal {
    background-color: #9275e8;
    border-radius: 2px;
}

QSlider::handle:horizontal {
    background-color: #c4b5fd;
    width: 15px;
    margin: -5px 0;
    border-radius: 7px;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #626273;
    border-radius: 4px;
    background-color: #30303a;
}

QCheckBox::indicator:checked {
    background-color: #9275e8;
    border-color: #c4b5fd;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    background-color: #222229;
    width: 10px;
    margin: 0px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #7760b5;
    min-height: 35px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background-color: #a78bfa;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: transparent;
}

QScrollBar:horizontal {
    background-color: #222229;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #7760b5;
    min-width: 35px;
    border-radius: 5px;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0px;
}

QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    background: transparent;
}

QKeySequenceEdit {
    background-color: #30303a;
    border: 1px solid #626273;
    border-radius: 6px;
    padding: 7px;
}

QKeySequenceEdit:focus {
    border-color: #a78bfa;
}

QLineEdit {
    background-color: #30303a;
    color: #ededf2;
    border: none;
}
"""


# ==========================================
# HOTKEY CONVERSION
# ==========================================

def convert_hotkey(text):
    """
    Converts Qt shortcut text into pynput format.

    Examples:
        F7 -> <f7>
        Ctrl+Alt+Down -> <ctrl>+<alt>+<down>
        Ctrl+Shift+S -> <ctrl>+<shift>+s
    """

    text = text.strip()

    if not text:
        return None

    if "," in text:
        raise ValueError(
            "Multi-stage shortcuts are not supported."
        )

    aliases = {
        "ctrl": "<ctrl>",
        "control": "<ctrl>",
        "alt": "<alt>",
        "shift": "<shift>",
        "meta": "<cmd>",
        "win": "<cmd>",
        "up": "<up>",
        "down": "<down>",
        "left": "<left>",
        "right": "<right>",
        "space": "<space>",
        "enter": "<enter>",
        "return": "<enter>",
        "tab": "<tab>",
        "esc": "<esc>",
        "escape": "<esc>",
        "backspace": "<backspace>",
        "delete": "<delete>",
        "del": "<delete>",
        "insert": "<insert>",
        "ins": "<insert>",
        "home": "<home>",
        "end": "<end>",
        "pgup": "<page_up>",
        "pgdown": "<page_down>",
        "pgdn": "<page_down>",
        "pageup": "<page_up>",
        "pagedown": "<page_down>",
        "pause": "<pause>",
    }

    modifiers = {
        "<ctrl>",
        "<alt>",
        "<shift>",
        "<cmd>",
    }

    parts = text.split("+")
    converted = []

    for part in parts:
        part = part.strip().lower()

        if part in aliases:
            converted.append(aliases[part])

        elif (
            part.startswith("f")
            and part[1:].isdigit()
            and 1 <= int(part[1:]) <= 20
        ):
            converted.append(f"<{part}>")

        elif len(part) == 1 and part.isalnum():
            converted.append(part)

        else:
            raise ValueError(
                f"Unsupported key: {part or '(empty)'}"
            )

    if len(set(converted)) != len(converted):
        raise ValueError(
            "A shortcut cannot contain duplicate keys."
        )

    main_keys = [
        key for key in converted
        if key not in modifiers
    ]

    if len(main_keys) != 1:
        raise ValueError(
            "Use one main key with optional modifiers."
        )

    # Prevent ordinary typing from activating shortcuts.

    if (
        len(main_keys[0]) == 1
        and not any(
            key in converted
            for key in ("<ctrl>", "<alt>", "<cmd>")
        )
    ):
        raise ValueError(
            "Letter and number shortcuts must include "
            "Ctrl, Alt, or Win."
        )

    result = "+".join(converted)

    # Validate with pynput itself.

    keyboard.HotKey.parse(result)

    return result


def validate_hotkeys(hotkeys):
    converted = {}
    used = {}

    for action, text in hotkeys.items():
        if not text.strip():
            continue

        try:
            shortcut = convert_hotkey(text)

            parsed = frozenset(
                keyboard.HotKey.parse(shortcut)
            )

        except (ValueError, TypeError) as error:
            raise ValueError(
                f"{HOTKEY_ACTIONS[action]}:\n{error}"
            )

        if parsed in used:
            previous = used[parsed]

            raise ValueError(
                "Duplicate shortcut:\n\n"
                f"{HOTKEY_ACTIONS[previous]}\n"
                f"{HOTKEY_ACTIONS[action]}\n\n"
                f"Both use {text}."
            )

        used[parsed] = action
        converted[action] = shortcut

    return converted


# ==========================================
# HOTKEY EDITOR
# ==========================================

class HotkeyEditor(QDialog):

    def __init__(self, hotkeys, parent=None):
        super().__init__(parent)

        self.result_hotkeys = hotkeys.copy()
        self.editors = {}

        self.setWindowTitle("Customize hotkeys")
        self.setStyleSheet(STYLESHEET)
        self.setMinimumWidth(320)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(12)

        title = QLabel("Global hotkeys")
        title.setObjectName("title")
        outer.addWidget(title)

        description = QLabel(
            "Click a shortcut field and press your "
            "desired key combination.\n\n"
            "Clear a field to disable its shortcut."
        )
        description.setWordWrap(True)
        description.setObjectName("muted")

        outer.addWidget(description)

        notice = QLabel(
            "Global hotkeys are temporarily suspended "
            "while this editor is open."
        )
        notice.setWordWrap(True)
        notice.setStyleSheet("color: #f1c779;")

        outer.addWidget(notice)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 0, 8, 0)
        layout.setSpacing(10)

        for action, description in HOTKEY_ACTIONS.items():

            panel = QFrame()
            panel.setObjectName("panel")

            panel_layout = QVBoxLayout(panel)
            panel_layout.setContentsMargins(
                12, 10, 12, 10
            )

            label = QLabel(description)
            label.setObjectName("section")

            panel_layout.addWidget(label)

            row = QHBoxLayout()

            editor = QKeySequenceEdit()

            editor.setMaximumSequenceLength(1)

            editor.setKeySequence(
                QKeySequence(
                    hotkeys.get(action, ""),
                    QKeySequence.SequenceFormat.PortableText
                )
            )

            editor.setToolTip(
                "Click and press a key combination."
            )

            self.editors[action] = editor

            clear_button = QPushButton("Clear")
            clear_button.clicked.connect(
                lambda checked=False, e=editor: e.clear()
            )

            reset_button = QPushButton("Reset")
            reset_button.clicked.connect(
                lambda checked=False, a=action:
                self.reset_one(a)
            )

            row.addWidget(editor, 1)
            row.addWidget(clear_button)
            row.addWidget(reset_button)

            panel_layout.addLayout(row)
            layout.addWidget(panel)

        layout.addStretch()

        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

        reset_all = QPushButton(
            "Restore all default hotkeys"
        )
        reset_all.clicked.connect(self.reset_all)

        outer.addWidget(reset_all)

        buttons = QHBoxLayout()

        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)

        save = QPushButton("Save hotkeys")
        save.setObjectName("primary")
        save.clicked.connect(self.save_hotkeys)

        buttons.addWidget(cancel)
        buttons.addWidget(save)

        outer.addLayout(buttons)

        screen = parent.screen() if parent else (
            QApplication.primaryScreen()
        )

        available = screen.availableGeometry()

        self.resize(
            min(490, available.width() - 40),
            min(680, available.height() - 70)
        )

    def reset_one(self, action):
        self.editors[action].setKeySequence(
            QKeySequence(DEFAULT_HOTKEYS[action])
        )

    def reset_all(self):
        for action in self.editors:
            self.reset_one(action)

    def save_hotkeys(self):
        hotkeys = {
            action: editor.keySequence().toString(
                QKeySequence.SequenceFormat.PortableText
            )
            for action, editor in self.editors.items()
        }

        try:
            validate_hotkeys(hotkeys)

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Invalid hotkey",
                str(error)
            )
            return

        if not hotkeys["stop"]:
            answer = QMessageBox.question(
                self,
                "Emergency stop disabled",
                "You have disabled the emergency stop "
                "shortcut.\n\n"
                "You will need to use the Stop button "
                "to halt scrolling.\n\n"
                "Continue?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

        self.result_hotkeys = hotkeys
        self.accept()


# ==========================================
# THREAD-SAFE HOTKEY SIGNALS
# ==========================================

class HotkeySignals(QObject):
    triggered = Signal(str, int)


# ==========================================
# MAIN APPLICATION
# ==========================================

class AutoScroller(QWidget):

    def __init__(self):
        super().__init__()

        self.initializing = True
        self.settings = self.load_settings()

        self.mouse_controller = mouse.Controller()

        self.state = "idle"
        self.direction = self.settings["direction"]
        self.countdown = 0
        self.scroll_count = 0
        self.updating_preset = False

        self.hotkeys = None
        self.hotkeys_suspended = False
        self.hotkey_generation = 0

        # Scrolling timer

        self.scroll_timer = QTimer(self)
        self.scroll_timer.setTimerType(
            Qt.TimerType.PreciseTimer
        )
        self.scroll_timer.timeout.connect(
            self.perform_scroll
        )

        # Start countdown timer

        self.countdown_timer = QTimer(self)
        self.countdown_timer.setInterval(1000)
        self.countdown_timer.timeout.connect(
            self.update_countdown
        )

        # Delayed settings save

        self.settings_timer = QTimer(self)
        self.settings_timer.setSingleShot(True)
        self.settings_timer.setInterval(350)
        self.settings_timer.timeout.connect(
            self.save_settings
        )

        # Clipboard notification timer

        self.clipboard_timer = QTimer(self)
        self.clipboard_timer.setSingleShot(True)
        self.clipboard_timer.setInterval(4000)
        self.clipboard_timer.timeout.connect(
            self.refresh_script_label
        )

        # Hotkey signals

        self.hotkey_signals = HotkeySignals()

        self.hotkey_signals.triggered.connect(
            self.handle_hotkey,
            Qt.ConnectionType.QueuedConnection
        )

        # Window configuration

        self.setWindowTitle(
            f"{APP_NAME} — Auto Scroller"
        )

        self.setMinimumSize(340, 260)
        self.setStyleSheet(STYLESHEET)

        self.build_ui()

        self.update_rate()
        self.detect_preset()
        self.update_buttons()
        self.refresh_hotkey_labels()

        self.setWindowFlag(
            Qt.WindowType.WindowStaysOnTopHint,
            self.settings["always_on_top"]
        )

        self.restore_window_geometry()

        self.initializing = False

        self.start_hotkeys()

    # ==========================================
    # SETTINGS
    # ==========================================

    def load_settings(self):
        settings = DEFAULT_SETTINGS.copy()
        settings["hotkeys"] = DEFAULT_HOTKEYS.copy()

        try:
            if SETTINGS_FILE.exists():

                loaded = json.loads(
                    SETTINGS_FILE.read_text(
                        encoding="utf-8"
                    )
                )

                if isinstance(loaded, dict):
                    settings.update(loaded)

            settings["amount"] = max(
                1, min(20, int(settings["amount"]))
            )

            settings["interval"] = max(
                50, min(2000, int(settings["interval"]))
            )

            if settings["direction"] not in (
                "Up", "Down"
            ):
                settings["direction"] = "Down"

            if settings["delay"] not in (
                0, 3, 5, 10
            ):
                settings["delay"] = 3

            settings["always_on_top"] = bool(
                settings["always_on_top"]
            )

            if not isinstance(
                settings["javascript_path"], str
            ):
                settings["javascript_path"] = ""

            saved_hotkeys = settings.get("hotkeys")

            hotkeys = DEFAULT_HOTKEYS.copy()

            if isinstance(saved_hotkeys, dict):
                for action in DEFAULT_HOTKEYS:
                    value = saved_hotkeys.get(action)

                    if isinstance(value, str):
                        hotkeys[action] = value

            try:
                validate_hotkeys(hotkeys)

            except ValueError:
                hotkeys = DEFAULT_HOTKEYS.copy()

            settings["hotkeys"] = hotkeys

        except (OSError, ValueError, TypeError):
            settings = DEFAULT_SETTINGS.copy()
            settings["hotkeys"] = (
                DEFAULT_HOTKEYS.copy()
            )

        return settings

    def queue_settings_save(self, *_):
        if not self.initializing:
            self.settings_timer.start()

    def save_settings(self):

        if self.initializing:
            return

        geometry = self.normalGeometry()

        if not geometry.isValid():
            geometry = self.geometry()

        self.settings.update({
            "amount": self.amount_slider.value(),
            "interval": self.interval_slider.value(),
            "direction": (
                self.direction_combo.currentText()
            ),
            "delay": self.delay_combo.currentData(),
            "always_on_top": (
                self.top_checkbox.isChecked()
            ),
            "window_geometry": [
                geometry.x(),
                geometry.y(),
                geometry.width(),
                geometry.height(),
            ],
        })

        try:
            temporary_file = SETTINGS_FILE.with_suffix(
                ".tmp"
            )

            temporary_file.write_text(
                json.dumps(self.settings, indent=4),
                encoding="utf-8"
            )

            temporary_file.replace(SETTINGS_FILE)

        except OSError as error:
            print("Settings save failed:", error)

    # ==========================================
    # WINDOW GEOMETRY
    # ==========================================

    def restore_window_geometry(self):

        saved = self.settings.get("window_geometry")

        screen = QApplication.primaryScreen()

        target = None

        if (
            isinstance(saved, list)
            and len(saved) == 4
            and all(
                isinstance(value, int)
                for value in saved
            )
        ):
            target = QRect(*saved)

            for candidate in QApplication.screens():
                if candidate.availableGeometry().contains(
                    target.center()
                ):
                    screen = candidate
                    break

        available = screen.availableGeometry()

        max_width = max(
            self.minimumWidth(),
            available.width() - 30
        )

        max_height = max(
            self.minimumHeight(),
            available.height() - 70
        )

        if target is not None and target.isValid():

            width = min(
                max(target.width(), self.minimumWidth()),
                max_width
            )

            height = min(
                max(target.height(), self.minimumHeight()),
                max_height
            )

            x = max(
                available.left() + 10,
                min(
                    target.x(),
                    available.right() - width - 10
                )
            )

            y = max(
                available.top() + 30,
                min(
                    target.y(),
                    available.bottom() - height - 10
                )
            )

        else:
            width = min(460, max_width)
            height = min(720, max_height)

            x = available.x() + (
                available.width() - width
            ) // 2

            y = available.y() + (
                available.height() - height
            ) // 2

        self.setGeometry(x, y, width, height)

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, "settings_timer"):
            self.queue_settings_save()

    def moveEvent(self, event):
        super().moveEvent(event)

        if hasattr(self, "settings_timer"):
            self.queue_settings_save()

    # ==========================================
    # INTERFACE HELPERS
    # ==========================================

    def create_panel(self):
        panel = QFrame()
        panel.setObjectName("panel")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        return panel, layout

    def section_label(self, text):
        label = QLabel(text)
        label.setObjectName("section")
        return label

    def muted_label(self, text):
        label = QLabel(text)
        label.setObjectName("muted")
        label.setWordWrap(True)
        return label

    # ==========================================
    # MAIN INTERFACE
    # ==========================================

    def build_ui(self):

        main = QVBoxLayout(self)
        main.setContentsMargins(14, 14, 14, 14)
        main.setSpacing(10)

        # --------------------------------------
        # FIXED HEADER
        # --------------------------------------

        title = QLabel("Story Collector")
        title.setObjectName("title")

        subtitle = QLabel(
            f"Auto Scroller  •  Prototype v{VERSION}"
        )
        subtitle.setObjectName("subtitle")

        main.addWidget(title)
        main.addWidget(subtitle)

        # --------------------------------------
        # FIXED STATUS PANEL
        # --------------------------------------

        status_panel, status_layout = self.create_panel()

        status_layout.setContentsMargins(10, 8, 10, 8)
        status_layout.setSpacing(4)

        self.status_label = QLabel("● Ready")

        self.status_label.setStyleSheet(
            "color: #a6a6b8; font-weight: bold;"
        )

        self.counter_label = self.muted_label(
            "Scroll actions: 0"
        )

        status_layout.addWidget(self.status_label)
        status_layout.addWidget(self.counter_label)

        main.addWidget(status_panel)

        # --------------------------------------
        # SCROLLABLE MIDDLE SECTION
        # --------------------------------------

        self.scroll_area = QScrollArea()

        self.scroll_area.setWidgetResizable(True)

        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.scroll_area.setMinimumHeight(40)

        scroll_content = QWidget()

        content_layout = QVBoxLayout(scroll_content)

        content_layout.setContentsMargins(
            0, 0, 5, 0
        )

        content_layout.setSpacing(10)

        self.scroll_area.setWidget(scroll_content)

        main.addWidget(self.scroll_area, 1)

        # --------------------------------------
        # SCROLLING SETTINGS
        # --------------------------------------

        settings_panel, layout = self.create_panel()

        layout.addWidget(
            self.section_label("Scrolling settings")
        )

        # Preset

        preset_row = QHBoxLayout()

        preset_row.addWidget(QLabel("Preset"))

        self.preset_combo = QComboBox()

        self.preset_combo.addItems([
            "Slow",
            "Balanced",
            "Fast",
            "Custom",
        ])

        preset_row.addWidget(self.preset_combo, 1)
        layout.addLayout(preset_row)

        # Direction

        direction_row = QHBoxLayout()

        direction_row.addWidget(QLabel("Direction"))

        self.direction_combo = QComboBox()

        self.direction_combo.addItems([
            "Up", "Down"
        ])

        self.direction_combo.setCurrentText(
            self.settings["direction"]
        )

        direction_row.addWidget(
            self.direction_combo, 1
        )

        layout.addLayout(direction_row)

        # Scroll amount

        amount_row = QHBoxLayout()

        amount_row.addWidget(QLabel("Scroll amount"))
        amount_row.addStretch()

        self.amount_label = QLabel()
        self.amount_label.setObjectName("value")

        amount_row.addWidget(self.amount_label)

        layout.addLayout(amount_row)

        self.amount_slider = QSlider(
            Qt.Orientation.Horizontal
        )

        self.amount_slider.setRange(1, 20)

        self.amount_slider.setValue(
            self.settings["amount"]
        )

        layout.addWidget(self.amount_slider)

        # Scroll interval

        interval_row = QHBoxLayout()

        interval_row.addWidget(
            QLabel("Scroll interval")
        )

        interval_row.addStretch()

        self.interval_label = QLabel()
        self.interval_label.setObjectName("value")

        interval_row.addWidget(self.interval_label)

        layout.addLayout(interval_row)

        self.interval_slider = QSlider(
            Qt.Orientation.Horizontal
        )

        self.interval_slider.setRange(50, 2000)
        self.interval_slider.setSingleStep(50)
        self.interval_slider.setPageStep(100)

        self.interval_slider.setValue(
            self.settings["interval"]
        )

        layout.addWidget(self.interval_slider)

        # Estimated rate

        self.rate_label = self.muted_label("")

        layout.addWidget(self.rate_label)

        # Start delay

        delay_row = QHBoxLayout()

        delay_row.addWidget(QLabel("Start delay"))

        self.delay_combo = QComboBox()

        for label, seconds in [
            ("None", 0),
            ("3 seconds", 3),
            ("5 seconds", 5),
            ("10 seconds", 10),
        ]:
            self.delay_combo.addItem(label, seconds)

        delay_index = self.delay_combo.findData(
            self.settings["delay"]
        )

        self.delay_combo.setCurrentIndex(
            max(0, delay_index)
        )

        delay_row.addWidget(self.delay_combo, 1)

        layout.addLayout(delay_row)

        # Always on top

        self.top_checkbox = QCheckBox(
            "Always on top"
        )

        self.top_checkbox.setChecked(
            self.settings["always_on_top"]
        )

        layout.addWidget(self.top_checkbox)

        content_layout.addWidget(settings_panel)

        # --------------------------------------
        # JAVASCRIPT COLLECTOR
        # --------------------------------------

        collector_panel, collector_layout = (
            self.create_panel()
        )

        collector_layout.addWidget(
            self.section_label("JavaScript collector")
        )

        self.script_label = self.muted_label("")

        collector_layout.addWidget(self.script_label)

        self.browse_button = QPushButton(
            "Select StoryCollector.js"
        )

        self.copy_script_button = QPushButton(
            "Copy collector script"
        )

        collector_layout.addWidget(self.browse_button)

        collector_layout.addWidget(
            self.copy_script_button
        )

        self.json_button = QPushButton(
            "Copy JSON command"
        )

        self.md_button = QPushButton(
            "Copy Markdown command"
        )

        collector_layout.addWidget(self.json_button)
        collector_layout.addWidget(self.md_button)

        content_layout.addWidget(collector_panel)

        # --------------------------------------
        # HOTKEY SETTINGS
        # --------------------------------------

        hotkey_panel, hotkey_layout = (
            self.create_panel()
        )

        hotkey_layout.addWidget(
            self.section_label("Global shortcuts")
        )

        self.hotkey_status = self.muted_label(
            "Initializing hotkeys..."
        )

        hotkey_layout.addWidget(self.hotkey_status)

        hotkey_grid = QGridLayout()

        hotkey_grid.setHorizontalSpacing(10)
        hotkey_grid.setVerticalSpacing(7)

        self.hotkey_labels = {}

        for row, (action, description) in enumerate(
            HOTKEY_ACTIONS.items()
        ):
            description_label = QLabel(description)
            description_label.setWordWrap(True)

            key_label = QLabel()
            key_label.setObjectName("value")
            key_label.setWordWrap(True)

            key_label.setAlignment(
                Qt.AlignmentFlag.AlignRight
                | Qt.AlignmentFlag.AlignVCenter
            )

            self.hotkey_labels[action] = key_label

            hotkey_grid.addWidget(
                description_label, row, 0
            )

            hotkey_grid.addWidget(
                key_label, row, 1
            )

        hotkey_grid.setColumnStretch(0, 1)
        hotkey_grid.setColumnStretch(1, 1)

        hotkey_layout.addLayout(hotkey_grid)

        self.edit_hotkeys_button = QPushButton(
            "Customize hotkeys"
        )

        hotkey_layout.addWidget(
            self.edit_hotkeys_button
        )

        content_layout.addWidget(hotkey_panel)

        # --------------------------------------
        # HELP AND FOOTER
        # --------------------------------------

        self.help_button = QPushButton(
            "Setup instructions"
        )

        content_layout.addWidget(self.help_button)

        footer = self.muted_label(
            "Unofficial ChatGPT archiving companion"
        )

        footer.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        content_layout.addWidget(footer)
        content_layout.addStretch()

        # --------------------------------------
        # FIXED BOTTOM CONTROLS
        # --------------------------------------

        separator = QFrame()

        separator.setFrameShape(
            QFrame.Shape.HLine
        )

        separator.setStyleSheet(
            "color: #34343e;"
        )

        main.addWidget(separator)

        controls = QHBoxLayout()
        controls.setSpacing(8)

        self.start_button = QPushButton("Start")
        self.start_button.setObjectName("primary")

        self.pause_button = QPushButton("Pause")

        self.stop_button = QPushButton("Stop")
        self.stop_button.setObjectName("danger")

        controls.addWidget(self.start_button, 1)
        controls.addWidget(self.pause_button, 1)
        controls.addWidget(self.stop_button, 1)

        main.addLayout(controls)

        # --------------------------------------
        # CONNECT INTERFACE CONTROLS
        # --------------------------------------

        self.start_button.clicked.connect(
            lambda: self.start_scrolling()
        )

        self.pause_button.clicked.connect(
            self.toggle_pause
        )

        self.stop_button.clicked.connect(
            self.stop_scrolling
        )

        self.amount_slider.valueChanged.connect(
            self.settings_changed
        )

        self.interval_slider.valueChanged.connect(
            self.settings_changed
        )

        self.direction_combo.currentTextChanged.connect(
            self.change_direction
        )

        self.preset_combo.currentTextChanged.connect(
            self.apply_preset
        )

        self.delay_combo.currentIndexChanged.connect(
            self.queue_settings_save
        )

        self.top_checkbox.toggled.connect(
            self.apply_always_on_top
        )

        self.browse_button.clicked.connect(
            self.select_javascript
        )

        self.copy_script_button.clicked.connect(
            self.copy_collector_script
        )

        self.json_button.clicked.connect(
            self.copy_json_command
        )

        self.md_button.clicked.connect(
            self.copy_markdown_command
        )

        self.edit_hotkeys_button.clicked.connect(
            self.open_hotkey_editor
        )

        self.help_button.clicked.connect(
            self.show_instructions
        )

        self.refresh_script_label()

    # ==========================================
    # GLOBAL HOTKEYS
    # ==========================================

    def start_hotkeys(self):

        self.stop_hotkeys()

        self.hotkeys_suspended = False

        try:
            converted = validate_hotkeys(
                self.settings["hotkeys"]
            )

            if not converted:
                self.hotkey_status.setText(
                    "All global shortcuts are disabled."
                )
                return

            generation = self.hotkey_generation

            bindings = {
                shortcut: (
                    lambda a=action, g=generation:
                    self.hotkey_signals.triggered.emit(
                        a, g
                    )
                )
                for action, shortcut in converted.items()
            }

            self.hotkeys = keyboard.GlobalHotKeys(
                bindings
            )

            self.hotkeys.start()

            self.hotkey_status.setText(
                f"{len(bindings)} shortcuts enabled."
            )

            self.hotkey_status.setStyleSheet(
                "color: #81d6a3;"
            )

        except Exception as error:
            self.hotkeys = None

            self.hotkey_status.setText(
                "Global hotkeys unavailable."
            )

            self.hotkey_status.setStyleSheet(
                "color: #f08a98;"
            )

            QMessageBox.warning(
                self,
                "Hotkeys unavailable",
                f"Could not start global hotkeys:\n{error}"
                "\n\nWindow controls remain available."
            )

    def stop_hotkeys(self):

        self.hotkeys_suspended = True
        self.hotkey_generation += 1

        if self.hotkeys is not None:

            try:
                self.hotkeys.stop()

            except Exception as error:
                print("Hotkey shutdown error:", error)

            self.hotkeys = None

    def handle_hotkey(self, action, generation):

        if self.hotkeys_suspended:
            return

        if generation != self.hotkey_generation:
            return

        actions = {
            "pause": self.toggle_pause,
            "up": lambda: self.start_scrolling("Up"),
            "down": lambda: self.start_scrolling("Down"),
            "stop": self.stop_scrolling,
            "load_collector": self.copy_collector_script,
            "export_json": self.copy_json_command,
        }

        callback = actions.get(action)

        if callback:
            callback()

    def refresh_hotkey_labels(self):

        for action, label in self.hotkey_labels.items():

            shortcut = self.settings["hotkeys"].get(
                action, ""
            )

            label.setText(
                shortcut if shortcut else "Disabled"
            )

            label.setStyleSheet(
                "color: #c4b5fd;"
                if shortcut
                else "color: #777787;"
            )

    def open_hotkey_editor(self):

        # Stop scrolling before recording shortcuts.

        if self.state != "idle":
            self.stop_scrolling()

        # Prevent old shortcuts from triggering.

        self.stop_hotkeys()

        self.hotkey_status.setText(
            "Hotkeys temporarily suspended."
        )

        self.hotkey_status.setStyleSheet(
            "color: #f1c779;"
        )

        try:
            editor = HotkeyEditor(
                self.settings["hotkeys"],
                self
            )

            if editor.exec() == QDialog.DialogCode.Accepted:

                self.settings["hotkeys"] = (
                    editor.result_hotkeys.copy()
                )

                self.refresh_hotkey_labels()
                self.save_settings()

        finally:
            self.start_hotkeys()

    # ==========================================
    # SCROLLING
    # ==========================================

    def start_scrolling(self, direction=None):

        self.scroll_timer.stop()
        self.countdown_timer.stop()

        if direction is not None:
            self.direction_combo.setCurrentText(
                direction
            )

        self.direction = (
            self.direction_combo.currentText()
        )

        self.countdown = self.delay_combo.currentData()

        if self.countdown > 0:

            self.state = "countdown"

            self.set_status(
                f"Starting in {self.countdown}s...",
                "#f1c779"
            )

            self.countdown_timer.start()

        else:
            self.begin_scrolling()

        self.update_buttons()

    def update_countdown(self):

        self.countdown -= 1

        if self.countdown <= 0:

            self.countdown_timer.stop()
            self.begin_scrolling()

        else:
            self.set_status(
                f"Starting in {self.countdown}s...",
                "#f1c779"
            )

    def begin_scrolling(self):

        self.state = "running"

        self.scroll_timer.start(
            self.interval_slider.value()
        )

        self.set_status(
            f"Scrolling {self.direction.lower()}",
            "#81d6a3"
        )

        self.update_buttons()

    def perform_scroll(self):

        if self.state != "running":
            return

        # Avoid scrolling the scroller itself.

        pointer = self.mouse_controller.position

        if sys.platform == "win32":
            from PySide6.QtGui import QCursor
            cursor_position = QCursor.pos()

            if (
                self.isVisible()
                and not self.isMinimized()
                and self.frameGeometry().contains(
                    cursor_position
                )
            ):
                return

        amount = self.amount_slider.value()

        if self.direction == "Down":
            amount = -amount

        try:
            self.mouse_controller.scroll(0, amount)

            self.scroll_count += 1

            self.counter_label.setText(
                f"Scroll actions: {self.scroll_count:,}"
            )

        except Exception as error:

            self.stop_scrolling()

            self.set_status(
                "Scrolling error",
                "#f08a98"
            )

            print("Scrolling failed:", error)

    def toggle_pause(self):

        if self.state in ("running", "countdown"):

            self.scroll_timer.stop()
            self.countdown_timer.stop()

            self.state = "paused"

            self.set_status(
                "Paused",
                "#f1c779"
            )

        elif self.state == "paused":
            self.start_scrolling()

        self.update_buttons()

    def stop_scrolling(self):

        self.scroll_timer.stop()
        self.countdown_timer.stop()

        self.state = "idle"
        self.countdown = 0

        self.set_status(
            "Stopped",
            "#a6a6b8"
        )

        self.update_buttons()

    def change_direction(self, direction):

        self.direction = direction

        if self.state == "running":
            self.set_status(
                f"Scrolling {direction.lower()}",
                "#81d6a3"
            )

        self.queue_settings_save()

    def update_buttons(self):

        active = self.state != "idle"

        self.start_button.setEnabled(not active)
        self.pause_button.setEnabled(active)
        self.stop_button.setEnabled(active)

        self.pause_button.setText(
            "Resume"
            if self.state == "paused"
            else "Pause"
        )

    def set_status(self, text, color):

        self.status_label.setText(f"● {text}")

        self.status_label.setStyleSheet(
            f"color: {color}; font-weight: bold;"
        )

    # ==========================================
    # PRESETS
    # ==========================================

    def update_rate(self):

        amount = self.amount_slider.value()
        interval = self.interval_slider.value()

        self.amount_label.setText(
            f"{amount} wheel "
            f"{'step' if amount == 1 else 'steps'}"
        )

        self.interval_label.setText(
            f"{interval} ms"
        )

        rate = amount * 1000 / interval

        self.rate_label.setText(
            f"Estimated input rate: "
            f"{rate:.1f} wheel steps/sec"
        )

    def settings_changed(self, *_):

        self.update_rate()

        if self.state == "running":
            self.scroll_timer.setInterval(
                self.interval_slider.value()
            )

        if not self.updating_preset:
            self.detect_preset()

        self.queue_settings_save()

    def detect_preset(self):

        current = (
            self.amount_slider.value(),
            self.interval_slider.value()
        )

        selected = "Custom"

        for name, values in PRESETS.items():

            if current == values:
                selected = name
                break

        self.preset_combo.blockSignals(True)
        self.preset_combo.setCurrentText(selected)
        self.preset_combo.blockSignals(False)

    def apply_preset(self, name):

        if name not in PRESETS:
            return

        self.updating_preset = True

        amount, interval = PRESETS[name]

        self.amount_slider.setValue(amount)
        self.interval_slider.setValue(interval)

        self.updating_preset = False

        self.update_rate()
        self.queue_settings_save()

    def apply_always_on_top(self, *_):

        enabled = self.top_checkbox.isChecked()

        geometry = self.geometry()
        was_maximized = self.isMaximized()

        self.setWindowFlag(
            Qt.WindowType.WindowStaysOnTopHint,
            enabled
        )

        if was_maximized:
            self.showMaximized()

        else:
            self.setGeometry(geometry)
            self.show()

        self.queue_settings_save()

    # ==========================================
    # JAVASCRIPT COMPANION
    # ==========================================

    def find_javascript(self):

        saved_path = self.settings.get(
            "javascript_path", ""
        )

        candidates = []

        if saved_path:
            candidates.append(Path(saved_path))

        candidates.extend([
            BASE_DIR / "StoryCollector.js",
            BASE_DIR / "Collector" / "StoryCollector.js",
            BASE_DIR.parent / "Collector" / "StoryCollector.js",
        ])

        for path in candidates:

            if path.is_file():
                return path

        return None

    def refresh_script_label(self):

        path = self.find_javascript()

        if path:
            self.script_label.setText(
                f"Script: {path.name}"
            )

            self.script_label.setToolTip(str(path))

        else:
            self.script_label.setText(
                "No collector script found."
            )

            self.script_label.setToolTip("")

    def select_javascript(self):

        if self.state != "idle":
            self.stop_scrolling()

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Select StoryCollector.js",
            str(BASE_DIR),
            "JavaScript files (*.js)"
        )

        if filename:

            self.settings["javascript_path"] = filename

            self.refresh_script_label()
            self.save_settings()

    def copy_collector_script(self):

        path = self.find_javascript()

        if path is None:

            QMessageBox.warning(
                self,
                "Script not found",
                "Please select your StoryCollector.js file."
            )

            return

        try:
            script = path.read_text(
                encoding="utf-8-sig"
            )

            QApplication.clipboard().setText(script)

            self.show_clipboard_notice(
                "Collector script copied"
            )

        except (OSError, UnicodeError) as error:

            QMessageBox.warning(
                self,
                "Unable to read script",
                str(error)
            )

    def copy_json_command(self):

        QApplication.clipboard().setText(
            "storyCollector.download();"
        )

        self.show_clipboard_notice(
            "JSON export command copied"
        )

    def copy_markdown_command(self):

        QApplication.clipboard().setText(
            "storyCollector.downloadMarkdown();"
        )

        self.show_clipboard_notice(
            "Markdown export command copied"
        )

    def show_clipboard_notice(self, message):

        self.script_label.setText(
            f"{message}. Paste into DevTools."
        )

        self.clipboard_timer.start()

    # ==========================================
    # SETUP INSTRUCTIONS
    # ==========================================

    def show_instructions(self):

        if self.state != "idle":
            self.stop_scrolling()

        hotkeys = self.settings["hotkeys"]

        load_key = hotkeys["load_collector"]
        down_key = hotkeys["down"]
        stop_key = hotkeys["stop"]
        export_key = hotkeys["export_json"]

        load_instruction = (
            f"Press {load_key}"
            if load_key
            else "Click Copy collector script"
        )

        down_instruction = (
            f"Press {down_key}"
            if down_key
            else "Select Down and click Start"
        )

        stop_instruction = (
            f"Press {stop_key}"
            if stop_key
            else "Click Stop"
        )

        export_instruction = (
            f"Press {export_key}"
            if export_key
            else "Click Copy JSON command"
        )

        QMessageBox.information(
            self,
            "Story Collector — Setup",

            "1. Open your ChatGPT conversation.\n\n"

            "2. Scroll to the intended starting point.\n\n"

            "3. Open DevTools and select Console.\n\n"

            f"4. {load_instruction} to copy "
            "StoryCollector.js.\n\n"

            "5. Paste the script into the Console "
            "and press Enter.\n\n"

            "6. Move your mouse over the conversation "
            "area, away from DevTools.\n\n"

            f"7. {down_instruction} to start scrolling.\n\n"

            f"8. {stop_instruction} when collection "
            "is finished.\n\n"

            f"9. {export_instruction} to copy the JSON "
            "export command, then paste and run it "
            "in the Console.\n\n"

            "Use Copy Markdown command for Markdown "
            "exports.\n\n"

            "Scrolling does not automatically stop "
            "at the bottom of the conversation.\n\n"

            "Always verify your exported files."
        )

    # ==========================================
    # SHUTDOWN
    # ==========================================

    def closeEvent(self, event):

        self.scroll_timer.stop()
        self.countdown_timer.stop()
        self.settings_timer.stop()
        self.clipboard_timer.stop()

        self.stop_hotkeys()
        self.save_settings()

        event.accept()


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(VERSION)
    app.setFont(QFont("Segoe UI", 10))

    window = AutoScroller()
    window.show()

    sys.exit(app.exec())

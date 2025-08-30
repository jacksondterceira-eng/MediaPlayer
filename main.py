import sys, json, os
from PyQt6.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel, QVBoxLayout, QHBoxLayout,
    QFileDialog, QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit, QStackedLayout,
    QGraphicsOpacityEffect, QAbstractItemView, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QPalette, QColor, QFont, QPixmap, QKeyEvent

class NoahsArkMedia(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Noah's Ark Media")
        self.showFullScreen()
        self.setAutoFillBackground(True)

        # Modern minimal color scheme
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor('#0f0f0f'))
        self.setPalette(palette)
        self.setFont(QFont('Inter', 10))

        self.media_items = []
        self.play_index = 0
        self.is_transitioning = False
        self.is_paused = False
        self.session_file_path = "last_session.MediaSession"
        self.playback_timer = QTimer()
        self.playback_timer.setSingleShot(True)
        self.playback_timer.timeout.connect(self.next_image)

        self.stack = QStackedLayout()
        self.setLayout(self.stack)

        self.init_startup()
        self.init_editor()
        self.init_player()

        # Load last session
        if os.path.exists(self.session_file_path):
            self.load_session(self.session_file_path)
            self.stack.setCurrentWidget(self.editor_widget)
        else:
            self.stack.setCurrentWidget(self.startup_widget)

    # --- Startup ---
    def init_startup(self):
        self.startup_widget = QWidget()
        self.startup_widget.setStyleSheet("background: #0f0f0f;")
        layout = QVBoxLayout()
        layout.setContentsMargins(60, 60, 60, 60)
        layout.setSpacing(30)

        title_label = QLabel("Noah's Ark Media")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont('Inter', 36, QFont.Weight.ExtraLight))
        title_label.setStyleSheet("color: #ffffff; letter-spacing: 2px;")
        layout.addWidget(title_label)

        subtitle = QLabel("No session found. Create new session?")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont('Inter', 14))
        subtitle.setStyleSheet("color: #888888; margin-bottom: 40px;")
        layout.addWidget(subtitle)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(20)

        create_btn = QPushButton("Create")
        exit_btn = QPushButton("Exit")

        for btn in (create_btn, exit_btn):
            btn.setMinimumSize(120, 45)
            btn.setFont(QFont('Inter', 12))

        create_btn.setStyleSheet("""
            QPushButton { background: #ffffff; color: #000000; border: none; border-radius: 4px; font-weight: 500; }
            QPushButton:hover { background: #f0f0f0; }
            QPushButton:pressed { background: #e0e0e0; }
        """)
        exit_btn.setStyleSheet("""
            QPushButton { background: transparent; color: #ffffff; border: 1px solid #333333; border-radius: 4px; font-weight: 500; }
            QPushButton:hover { background: #1a1a1a; border-color: #555555; }
            QPushButton:pressed { background: #2a2a2a; }
        """)

        create_btn.clicked.connect(lambda: self.stack.setCurrentWidget(self.editor_widget))
        exit_btn.clicked.connect(self.close)

        btn_layout.addStretch()
        btn_layout.addWidget(create_btn)
        btn_layout.addWidget(exit_btn)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)
        layout.addStretch()
        self.startup_widget.setLayout(layout)
        self.stack.addWidget(self.startup_widget)

    # --- Editor ---
    def init_editor(self):
        self.editor_widget = QWidget()
        self.editor_widget.setStyleSheet("background: #0f0f0f;")
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(30)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(20)

        session_label = QLabel("Session:")
        session_label.setFont(QFont('Inter', 13))
        session_label.setStyleSheet("color: #ffffff;")
        header_layout.addWidget(session_label)

        self.session_name = QLineEdit("Untitled Session")
        self.session_name.setFont(QFont('Inter', 13))
        self.session_name.setMinimumHeight(36)
        self.session_name.setStyleSheet("""
            QLineEdit { background: #1a1a1a; color: #ffffff; border: 1px solid #333333; border-radius: 4px; padding: 0 12px; font-weight: 400; }
            QLineEdit:focus { border: 1px solid #ffffff; }
        """)
        header_layout.addWidget(self.session_name)
        header_layout.addStretch()

        self.play_btn = QPushButton("Play")
        self.play_btn.setFont(QFont('Inter', 12, QFont.Weight.Medium))
        self.play_btn.setMinimumSize(80, 36)
        self.play_btn.setStyleSheet("""
            QPushButton { background: #ffffff; color: #000000; border: none; border-radius: 4px; font-weight: 500; }
            QPushButton:hover { background: #f0f0f0; }
        """)
        self.play_btn.clicked.connect(self.start_playback)
        header_layout.addWidget(self.play_btn)

        save_btn = QPushButton("Save")
        save_btn.setFont(QFont('Inter', 12, QFont.Weight.Medium))
        save_btn.setMinimumSize(80, 36)
        save_btn.setStyleSheet("""
            QPushButton { background: transparent; color: #ffffff; border: 1px solid #333333; border-radius: 4px; font-weight: 500; }
            QPushButton:hover { background: #1a1a1a; border-color: #555555; }
        """)
        save_btn.clicked.connect(self.save_session)
        header_layout.addWidget(save_btn)

        layout.addLayout(header_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Name", "File", "Duration", "Actions"])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(2, 100)
        self.table.setColumnWidth(3, 160)
        self.table.setStyleSheet("""
            QTableWidget { background: #1a1a1a; color: #ffffff; border: 1px solid #333333; border-radius: 6px; gridline-color: #2a2a2a; font-size: 12px; }
            QTableWidget::item { padding: 12px 8px; border-bottom: 1px solid #2a2a2a; }
            QTableWidget::item:selected { background: #333333; }
            QHeaderView::section { background: #2a2a2a; color: #ffffff; padding: 12px 8px; border: none; font-weight: 600; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; }
        """)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

        add_btn = QPushButton("Add Item")
        add_btn.setFont(QFont('Inter', 12))
        add_btn.setMinimumHeight(40)
        add_btn.setStyleSheet("""
            QPushButton { background: transparent; color: #ffffff; border: 1px dashed #555555; border-radius: 4px; font-weight: 400; }
            QPushButton:hover { background: #1a1a1a; border-color: #777777; }
        """)
        add_btn.clicked.connect(self.add_row)
        layout.addWidget(add_btn)

        warning_label = QLabel("⚠ Warning: Images are scaled to fill the screen and may appear pixelated when viewed up close. Use images at least 1920×1080 (recommended: 2560×1440 or higher)")
        warning_label.setFont(QFont('Inter', 10))
        warning_label.setStyleSheet("color: #ff6b6b; background: transparent; padding: 8px 0px; margin-top: 10px;")
        warning_label.setWordWrap(True)
        layout.addWidget(warning_label)

        instructions_label = QLabel("💡 Tip: Press ESC to return to editor • SPACE to pause/resume • Arrow keys to navigate")
        instructions_label.setFont(QFont('Inter', 10))
        instructions_label.setStyleSheet("color: #888888; background: transparent; padding: 6px 0px; margin-top: 5px;")
        instructions_label.setWordWrap(True)
        layout.addWidget(instructions_label)

        self.editor_widget.setLayout(layout)
        self.stack.addWidget(self.editor_widget)

    # --- Table functions ---
    def add_row(self):
        row = self.table.rowCount()
        self.table.insertRow(row)

        name_item = QTableWidgetItem("Untitled")
        name_item.setFont(QFont('Inter', 11))
        self.table.setItem(row, 0, name_item)

        file_item = QTableWidgetItem("")
        file_item.setFont(QFont('Inter', 11))
        self.table.setItem(row, 1, file_item)

        duration_item = QTableWidgetItem("5")
        duration_item.setFont(QFont('Inter', 11))
        self.table.setItem(row, 2, duration_item)

        action_widget = QWidget()
        action_layout = QHBoxLayout(action_widget)
        action_layout.setContentsMargins(8, 6, 8, 6)
        action_layout.setSpacing(8)

        select_btn = QPushButton("Browse")
        select_btn.setFont(QFont('Inter', 10))
        select_btn.setMinimumSize(60, 28)
        select_btn.setStyleSheet("""
            QPushButton { background: #2a2a2a; color: #ffffff; border: none; border-radius: 3px; font-weight: 400; }
            QPushButton:hover { background: #3a3a3a; }
        """)
        select_btn.clicked.connect(lambda _, r=row: self.select_file(r))

        delete_btn = QPushButton("Delete")
        delete_btn.setFont(QFont('Inter', 10))
        delete_btn.setMinimumSize(60, 28)
        delete_btn.setStyleSheet("""
            QPushButton { background: #ff4444; color: #ffffff; border: none; border-radius: 3px; font-weight: 400; }
            QPushButton:hover { background: #ff6666; }
        """)
        delete_btn.clicked.connect(lambda _, r=row: self.delete_row(r))

        action_layout.addWidget(select_btn)
        action_layout.addWidget(delete_btn)
        self.table.setCellWidget(row, 3, action_widget)
        self.table.setRowHeight(row, 65)

    def delete_row(self, row):
        self.table.removeRow(row)

    def select_file(self, row):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Image",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif *.webp)"
        )
        if file_path:
            self.table.setItem(row, 1, QTableWidgetItem(file_path))
            if not self.table.item(row, 0).text() or self.table.item(row, 0).text() == "Untitled":
                filename = os.path.splitext(os.path.basename(file_path))[0]
                self.table.setItem(row, 0, QTableWidgetItem(filename))

    def save_session(self):
        session_data = []
        for row in range(self.table.rowCount()):
            name = self.table.item(row, 0).text() if self.table.item(row, 0) else ""
            file = self.table.item(row, 1).text() if self.table.item(row, 1) else ""
            duration = self.table.item(row, 2).text() if self.table.item(row, 2) else "5"
            try:
                duration_float = float(duration)
            except ValueError:
                duration_float = 5.0
            session_data.append({"name": name, "file": file, "duration": duration_float})

        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Session",
            f"{self.session_name.text()}.MediaSession",
            "MediaSession Files (*.MediaSession)"
        )
        if save_path:
            if not save_path.endswith(".MediaSession"):
                save_path += ".MediaSession"
            session_content = {"session_name": self.session_name.text(), "media_items": session_data}
            with open(save_path, "w") as f:
                json.dump(session_content, f, indent=2)
            with open(self.session_file_path, "w") as f:
                json.dump(session_content, f, indent=2)
            print(f"Session saved: {save_path}")

    def load_session(self, path):
        try:
            with open(path, "r") as f:
                data = json.load(f)
            if "media_items" in data:
                session_name = data.get("session_name", "Loaded Session")
                media_items = data["media_items"]
            else:
                session_name = "Legacy Session"
                media_items = data
            self.session_name.setText(session_name)
            self.table.setRowCount(0)
            for item in media_items:
                self.add_row()
                row = self.table.rowCount() - 1
                self.table.setItem(row, 0, QTableWidgetItem(item.get("name", "")))
                self.table.setItem(row, 1, QTableWidgetItem(item.get("file", "")))
                self.table.setItem(row, 2, QTableWidgetItem(str(item.get("duration", 5))))
        except Exception as e:
            print(f"Error loading session: {e}")

    # --- Player ---
    def init_player(self):
        self.player_widget = QWidget()
        self.player_widget.setStyleSheet("background: #000000;")
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.media_display = QLabel()
        self.media_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.media_display.setStyleSheet("background: #000000; border: none;")
        self.media_display.setScaledContents(False)
        self.media_display.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.media_display)
        self.player_widget.setLayout(layout)
        self.stack.addWidget(self.player_widget)

        self.opacity_effect = QGraphicsOpacityEffect()
        self.media_display.setGraphicsEffect(self.opacity_effect)
        self.fade_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_animation.setDuration(600)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)

    def start_playback(self):
        self.media_items = []
        for row in range(self.table.rowCount()):
            file_item = self.table.item(row, 1)
            duration_item = self.table.item(row, 2)
            if not file_item or not file_item.text():
                continue
            file_path = file_item.text()
            if not os.path.exists(file_path):
                continue
            try:
                duration = float(duration_item.text()) if duration_item else 5.0
            except (ValueError, AttributeError):
                duration = 5.0
            name = self.table.item(row, 0).text() if self.table.item(row, 0) else ""
            self.media_items.append({"name": name, "file": file_path, "duration": duration})
        if not self.media_items:
            print("No valid images found!")
            return
        self.play_index = 0
        self.stack.setCurrentWidget(self.player_widget)
        QTimer.singleShot(50, self.show_current_image)

    def show_current_image(self):
        if not self.media_items or self.is_transitioning or self.is_paused:
            return
        self.is_transitioning = True
        item = self.media_items[self.play_index]
        pixmap = QPixmap(item["file"])
        if pixmap.isNull():
            self.next_image()
            return
        available_size = self.player_widget.size()
        if available_size.width() <= 0 or available_size.height() <= 0:
            available_size = self.size()
        scaled_pixmap = pixmap.scaled(
            available_size,
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation
        )
        x_offset = max((scaled_pixmap.width() - available_size.width()) // 2, 0)
        y_offset = max((scaled_pixmap.height() - available_size.height()) // 2, 0)
        cropped_pixmap = scaled_pixmap.copy(x_offset, y_offset, available_size.width(), available_size.height())
        self.media_display.setPixmap(cropped_pixmap)
        self.opacity_effect.setOpacity(0.0)
        self.fade_animation.stop()
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.start()
        duration_ms = int(item.get("duration", 5) * 1000)
        self.playback_timer.start(duration_ms)
        self.is_transitioning = False

    def next_image(self):
        if not self.media_items or self.is_paused:
            return
        self.play_index = (self.play_index + 1) % len(self.media_items)
        self.show_current_image()

    # --- Keyboard controls ---
    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key.Key_Escape:
            self.stack.setCurrentWidget(self.editor_widget)
        elif event.key() == Qt.Key.Key_Space:
            self.is_paused = not self.is_paused
            if not self.is_paused:
                self.show_current_image()
        elif event.key() == Qt.Key.Key_Right:
            self.next_image()
        elif event.key() == Qt.Key.Key_Left:
            self.play_index = (self.play_index - 1) % len(self.media_items)
            self.show_current_image()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NoahsArkMedia()
    window.show()
    sys.exit(app.exec())

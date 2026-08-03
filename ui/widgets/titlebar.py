from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QFrame, QPushButton, QHBoxLayout

from ui.pixmap import create_pixmap


class Titlebar(QFrame):
    def __init__(self, parent= None, logo_path=None):
        super().__init__(parent)

        self.window_parent = parent
        self.drag_pos = None

        self.setObjectName("Titlebar")
        self.setFixedHeight(45)

        self.lbl_logo = create_pixmap(
            self,
            object_name="logo",
            path=logo_path,
            size=45
        )


        self.btn_minimize = QPushButton("_")
        self.btn_minimize.setObjectName("ButtonMinimize")
        self.btn_minimize.setFixedSize(30, 45)

        self.btn_maximize = QPushButton("□")
        self.btn_maximize.setFixedSize(30, 45)

        self.btn_close = QPushButton("x")
        self.btn_close.setObjectName("ButtonClose")
        self.btn_close.setFixedSize(30, 45)


        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addSpacing(10)
        layout.addWidget(self.lbl_logo)

        layout.addStretch()

        layout.addWidget(self.btn_minimize)
        layout.addWidget(self.btn_maximize)
        layout.addWidget(self.btn_close)

        self.btn_minimize.clicked.connect(self.minimize_window)
        self.btn_maximize.clicked.connect(self.toggle_maximize)
        self.btn_close.clicked.connect(self.close_window)

    def minimize_window(self):
        if self.window_parent:
            self.window_parent.showMinimized()

    def toggle_maximize(self):
        if not self.window_parent:
            return

        if self.window_parent.isMaximized():
            self.window_parent.showNormal()
        else:
            self.window_parent.showMaximized()

    def close_window(self):
        if self.window_parent:
            self.window_parent.close()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle_maximize()

    def mousePressEvent(self, event: QMouseEvent):
        if (
            event.button() == Qt.LeftButton
            and self.window_parent
        ):
            self.drag_pos = (
                event.globalPosition().toPoint()
                - self.window_parent.frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event: QMouseEvent):
        if (
            self.drag_pos is not None
            and event.buttons() & Qt.LeftButton
            and self.window_parent
            and not self.window_parent.isMaximized()
        ):
            self.window_parent.move(
                event.globalPosition().toPoint() - self.drag_pos
            )

    def mouseReleaseEvent(self, event):
        self.drag_pos = None
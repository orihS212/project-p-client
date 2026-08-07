from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt, QEvent, QTimer


class LoadingOverlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground,
            True,
        )

        self.setStyleSheet("""
            QWidget {
                background-color: #0e1015;
            }

            QLabel {
                color: white;
                background: transparent;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.spinner = QLabel()
        self.spinner.setAlignment(Qt.AlignmentFlag.AlignCenter)


        self.text = QLabel("Chargement...")
        self.text.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.spinner)
        layout.addWidget(self.text)

        self.hide()


    def eventFilter(self, obj, event):
        if obj is self.parentWidget() and event.type() == QEvent.Type.Resize:
            self.setGeometry(self.parentWidget().rect())
        return super().eventFilter(obj, event)

    def _sync_geometry(self):
        parent = self.parentWidget()
        if parent:
            self.setGeometry(parent.rect())

    def start(self):
        self.setGeometry(self.parentWidget().rect())
        self.raise_()
        self.show()
        QTimer.singleShot(0, self._sync_geometry)

    def stop(self):
        self.hide()
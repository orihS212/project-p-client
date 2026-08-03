from PySide6.QtWidgets import QLabel
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt


def create_pixmap(self, object_name, path, size=25):
    """Crée un QLabel grâce à une Pixmap depuis le chemin d'un fichier de type image."""
    label = QLabel()
    pixmap = QPixmap(path)
    if not pixmap.isNull():
        label.setPixmap(pixmap.scaled(size,
                                      size,
                                      Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation))
    # else:
    #     label.setStyleSheet("background-color: #808080; border: 1px solid #000;")
    #     label.setFixedSize(size, size)

    label.setObjectName(f"{object_name}")
    setattr(self, f'lbl_{object_name}', label)
    return label

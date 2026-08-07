from PySide6.QtWidgets import QLabel
from PySide6.QtGui import QPixmap, QPainter, QPainterPath
from PySide6.QtCore import Qt


def create_pixmap(path: str, size:int = 25, object_name: str = None):
    """Crée un QLabel grâce à une Pixmap depuis le chemin d'un fichier de type image."""
    label = QLabel()
    pixmap = QPixmap(path)
    if pixmap.isNull():
        print(f"Erreur : Impossible de charger l'image depuis '{path}'.")
    else:
        label.setPixmap(pixmap.scaled(
            size, size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
    if object_name:
        label.setObjectName(object_name)
    return label

def circular_pixmap(pixmap: QPixmap, size: int = 70) -> QPixmap:
    """Crée une Pixmap circulaire."""
    scaled = pixmap.scaled(
        size, size,
        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
        Qt.TransformationMode.SmoothTransformation,
    )
    x = (scaled.width() - size) // 2
    y = (scaled.height() - size) // 2
    scaled = scaled.copy(x, y, size, size)

    result = QPixmap(size, size)
    result.fill(Qt.GlobalColor.transparent)

    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    path = QPainterPath()
    path.addEllipse(0, 0, size, size)
    painter.setClipPath(path)
    painter.drawPixmap(0, 0, scaled)
    painter.end()

    return result
from PySide6.QtCore import QObject, QUrl, QStandardPaths, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkDiskCache
from PySide6.QtGui import QPixmap


class ImageLoader(QObject):
    """Singleton gérant le téléchargement et le cache disque des images distantes via leurs URLs CDN."""
    _instance = None

    # Émis lorsqu'il n'y a plus aucune image en cours de chargement
    idle = Signal()

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


    def __init__(self):
        if getattr(self, "_initialized", False):
            return

        super().__init__()
        self._initialized = True

        self.manager = QNetworkAccessManager()

        cache = QNetworkDiskCache()
        cache_dir = QStandardPaths.writableLocation(QStandardPaths.CacheLocation)
        cache.setCacheDirectory(f"{cache_dir}/images")
        cache.setMaximumCacheSize(200 * 1024 * 1024)
        self.manager.setCache(cache)


        self._pending: dict[str, list] = {}

    @property
    def pending_count(self) -> int:
        """Nombre d'URLs actuellement en cours de chargement."""
        return len(self._pending)


    def load(self, url: str, callback):
        """Demande le chargement d'une image depuis son URL.
        callback(QPixmap) est appelé (dans le thread principal) une fois l'image prête,
        que ce soit depuis le cache disque ou après téléchargement.
        """
        if not url:
            callback(QPixmap())
            return

        if url in self._pending:
            self._pending[url].append(callback)
            return

        self._pending[url] = [callback]

        request = QNetworkRequest(QUrl(url))
        request.setAttribute(QNetworkRequest.Attribute.CacheLoadControlAttribute,
                              QNetworkRequest.CacheLoadControl.PreferCache)
        request.setAttribute(QNetworkRequest.Attribute.CacheSaveControlAttribute, True)

        reply = self.manager.get(request)
        reply.finished.connect(lambda: self._on_finished(reply, url))


    def _on_finished(self, reply, url):
        pixmap = QPixmap()
        if reply.error() == reply.NetworkError.NoError:
            data = reply.readAll()
            pixmap.loadFromData(data)
        else:
            print(f"Erreur chargement image [{url}]: {reply.errorString()}")
        reply.deleteLater()

        callbacks = self._pending.pop(url, [])
        for cb in callbacks:
            cb(pixmap)

        if not self._pending:
            self.idle.emit()
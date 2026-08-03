from PySide6.QtCore import QRunnable, QObject, Signal, QThreadPool
from typing import Callable


class WorkerSignals(QObject):
    finished = Signal(object)   # résultat de la requête
    error = Signal(str)         # message d'erreur


class DBWorker(QRunnable):
    """Lance n'importe quelle fonction bloquante dans un thread séparé."""
    def __init__(self, fn: Callable, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    def run(self):
        try:
            result = self.fn(*self.args, **self.kwargs)
            self.signals.finished.emit(result)
        except Exception as e:
            self.signals.error.emit(str(e))

def _run_worker(fn: Callable, callback: Callable, *args, **kwargs):
    """Lance un DBWorker dans le QThreadPool global."""
    worker = DBWorker(fn, *args, **kwargs)
    worker.signals.finished.connect(callback)
    worker.signals.error.connect(lambda e: print(f"Erreur DB [{fn.__name__}]: {e}"))
    QThreadPool.globalInstance().start(worker)
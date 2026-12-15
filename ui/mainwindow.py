from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, QFrame, QApplication, QMessageBox,
)
from PySide6.QtCore import Qt, QEvent
from PySide6.QtGui import QIcon

from constants.paths import LOGO_PATH, TITLE_LOGO_PATH
from db.queries import (
    get_player, get_match_history, get_random_player,
    get_champion_performance_sr, get_all_players, get_player_ranks, preload_icons, preload_queues,
)
from services.ddragon import get_latest_version
from services.image_loader import ImageLoader
from ui.db_worker import _run_worker
from ui.widgets.champion_performance import ChampionPerformance
from ui.widgets.ranked_solo import RankedSolo
from ui.widgets.loading_overlay import LoadingOverlay
from ui.widgets.scrollbar import AutoHideScrollBar
from ui.widgets.match_card import MatchCard
from ui.widgets.summoner import Summoner
from ui.widgets.titlebar import Titlebar

WIDTH = 1110
BORDER_WIDTH = 4


class MainWindow(QFrame):
    """Conteneur englobant qui n'affiche rien."""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Projet Prupru")
        self.setObjectName("MainWindow")
        self.setMinimumSize(WIDTH+2, 600)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        icon = QIcon(str(LOGO_PATH))
        self.setWindowIcon(icon)

        outer_layout = QHBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self.projet_p = ProjetP(self)
        outer_layout.addWidget(self.projet_p)

        self._enable_mouse_tracking(self)
        QApplication.instance().installEventFilter(self)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        new_width = max(self.width() -2, WIDTH)
        self.projet_p.central_widget.setFixedWidth(new_width)

    def _enable_mouse_tracking(self, widget: QWidget):
        """Active le mouse tracking récursivement."""
        widget.setMouseTracking(True)
        for child in widget.findChildren(QWidget):
            child.setMouseTracking(True)

    def eventFilter(self, obj, event):
        if self.isMaximized():
            return super().eventFilter(obj, event)

        if event.type() in (QEvent.Type.MouseButtonPress, QEvent.Type.MouseMove):
            local_pos = self.mapFromGlobal(event.globalPosition().toPoint())
            edges = self._edge_at(local_pos)

            if (event.type() == QEvent.Type.MouseButtonPress
                    and event.button() == Qt.MouseButton.LeftButton
                    and edges):
                self.windowHandle().startSystemResize(edges)
                return True

            if event.type() == QEvent.Type.MouseMove and not event.buttons():
                self.setCursor(self._cursor_for_edge(edges))

        return super().eventFilter(obj, event)

    def _edge_at(self, pos):
        rect = self.rect()
        edges = Qt.Edge(0)
        if pos.x() <= BORDER_WIDTH:
            edges |= Qt.Edge.LeftEdge
        elif pos.x() >= rect.width() - BORDER_WIDTH:
            edges |= Qt.Edge.RightEdge
        if pos.y() <= BORDER_WIDTH:
            edges |= Qt.Edge.TopEdge
        elif pos.y() >= rect.height() - BORDER_WIDTH:
            edges |= Qt.Edge.BottomEdge
        return edges

    def _cursor_for_edge(self, edges):
        mapping = {
            Qt.Edge.LeftEdge: Qt.CursorShape.SizeHorCursor,
            Qt.Edge.RightEdge: Qt.CursorShape.SizeHorCursor,
            Qt.Edge.TopEdge: Qt.CursorShape.SizeVerCursor,
            Qt.Edge.BottomEdge: Qt.CursorShape.SizeVerCursor,
            Qt.Edge.TopEdge | Qt.Edge.LeftEdge: Qt.CursorShape.SizeFDiagCursor,
            Qt.Edge.BottomEdge | Qt.Edge.RightEdge: Qt.CursorShape.SizeFDiagCursor,
            Qt.Edge.TopEdge | Qt.Edge.RightEdge: Qt.CursorShape.SizeBDiagCursor,
            Qt.Edge.BottomEdge | Qt.Edge.LeftEdge: Qt.CursorShape.SizeBDiagCursor,
        }
        return mapping.get(edges, Qt.CursorShape.ArrowCursor)


class ProjetP(QFrame):
    """Frame interne visible : fond opaque + bordure arrondie (via QSS)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ProjetP")

        outer_layout = QHBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self._loading_db_tasks = 0

        self.central_widget = QWidget()
        self.central_widget.setObjectName("CentralWidget")
        self.central_widget.setMinimumWidth(WIDTH)

        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        self.title_bar = Titlebar(self.window(), str(TITLE_LOGO_PATH))
        self.main_layout.addWidget(self.title_bar)

        outer_layout.addStretch()
        outer_layout.addWidget(self.central_widget)
        outer_layout.addStretch()

        self.create_widget1()
        self.create_widget2()

        self.loading_overlay = LoadingOverlay(self)
        self.image_loader = ImageLoader()
        self.image_loader.idle.connect(self._check_loading_finished)

        self.loading_overlay.start()
        _run_worker(get_random_player, self._on_random_player_loaded, on_error=self._on_load_error)

    def _on_random_player_loaded(self, player: dict):
        # Méthode et non lambda : un signal venant d'un worker n'atteint pas toujours une lambda.
        self.load_player_data(player["gameName"], player["tagLine"])

    def load_player_data(self, game_name: str, tag_line: str):
        """Charge les données d'un joueur et affiche ses dernières parties."""
        self.loading_overlay.start()

        self._loading_db_tasks = 1

        _run_worker(self._fetch_player, self.on_player_loaded, game_name, tag_line,
                    on_error=self._on_load_error)

    @staticmethod
    def _fetch_player(game_name: str, tag_line: str) -> tuple[dict | None, list[dict]]:
        """Exécuté dans un worker : le joueur demandé et la liste des joueurs pour le menu."""
        return get_player(game_name, tag_line), get_all_players()

    def on_player_loaded(self, result: tuple[dict | None, list[dict]]):
        player, players = result
        if not player:
            print("Joueur non trouvé en DB.")
            self.loading_overlay.stop()
            return
        self.puuid = player["puuid"]

        if hasattr(self, "summoner_widget"):
            self.summoner_widget.deleteLater()

        self.summoner_widget = Summoner(player, players)
        self.summoner_widget.player_selected.connect(self.load_player_data)
        self.summoner_layout.addWidget(self.summoner_widget)

        self._loading_db_tasks = 3

        _run_worker(self._fetch_match_history, self.on_matches_loaded, self.puuid, 20,
                    on_error=self._on_load_error)
        _run_worker(get_champion_performance_sr, self.on_champion_perf_loaded, self.puuid,
                    on_error=self._on_load_error)
        _run_worker(get_player_ranks, self.on_ranks_loaded, self.puuid,
                    on_error=self._on_load_error)

    def _on_load_error(self, message: str):
        """Arrête le chargement et prévient l'utilisateur, une seule fois par chargement."""
        if not self.loading_overlay.isVisible():
            return
        self.loading_overlay.stop()
        QMessageBox.warning(
            self, "Projet Prupru",
            "Impossible de charger les données.\nVérifie ta connexion internet, puis réessaie.",
        )

    @staticmethod
    def _fetch_match_history(puuid: str, limit: int) -> list[dict]:
        """Exécuté dans un worker : précharge icônes, queues et version du jeu, puis récupère les matchs."""
        preload_icons()
        preload_queues()
        get_latest_version()  # mise en cache, sinon la création des cartes la télécharge dans le thread de l'UI
        return get_match_history(puuid, limit)

    def on_ranks_loaded(self, ranks: dict):
        solo = ranks.get("RANKED_SOLO_5x5")

        if hasattr(self, "ranked_solo_widget"):
            self.ranked_solo_widget.deleteLater()

        self.ranked_solo_widget = RankedSolo(solo)
        self.ranked_layout.addWidget(self.ranked_solo_widget)

        self._db_task_finished()

    def on_champion_perf_loaded(self, data: list[dict]):
        if hasattr(self, "champ_perf_widget"):
            self.champ_perf_widget.deleteLater()

        self.champ_perf_widget = ChampionPerformance(data)
        self.champ_frame_layout.addWidget(self.champ_perf_widget)

        self._db_task_finished()

    def on_matches_loaded(self, matches: list[dict]):
        while self.scroll_area_layout.count():
            item = self.scroll_area_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for match_data in matches:
            widget = MatchCard(match_data)
            self.scroll_area_layout.addWidget(widget)

        self._db_task_finished()

    def _db_task_finished(self):
        self._loading_db_tasks -= 1

        if self._loading_db_tasks <= 0:
            self._check_loading_finished()


    def _check_loading_finished(self):
        if self._loading_db_tasks > 0:
            return

        if self.image_loader.pending_count > 0:
            return

        self.loading_overlay.stop()

    def create_widget1(self):
        widget1 = QWidget()
        widget1.setObjectName("Widget1")
        widget1.setMinimumWidth(WIDTH)
        widget1.setFixedHeight(120)
        self.main_layout.addWidget(widget1)

        self.widget1_layout = QHBoxLayout(widget1)
        self.widget1_layout.setContentsMargins(10, 10, 10, 10)
        self.widget1_layout.setSpacing(10)

        summoner_frame = QFrame()
        summoner_frame.setObjectName("SummonerFrame")
        self.widget1_layout.addWidget(summoner_frame)
        self.widget1_layout.addStretch()

        self.summoner_layout = QHBoxLayout(summoner_frame)

    def create_widget2(self):
        self.scr_history = QScrollArea()
        self.scr_history.setObjectName("ScrollAreaHistory")
        self.scr_history.setWidgetResizable(True)
        self.scr_history.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)

        custom_scrollbar = AutoHideScrollBar()
        self.scr_history.setVerticalScrollBar(custom_scrollbar)
        custom_scrollbar.setSingleStep(25)

        widget2 = QWidget()
        widget2.setObjectName("Widget2")

        widget2_layout = QHBoxLayout(widget2)
        widget2_layout.setContentsMargins(10, 10, 10, 10)
        widget2_layout.setSpacing(10)

        left_frame = QFrame()
        left_frame.setObjectName("Widget2LeftFrame")
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(10)
        left_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        rank_frame = QFrame()
        rank_frame.setFixedSize(260, 130)
        rank_frame.setObjectName("RankFrame")
        self.ranked_layout = QHBoxLayout(rank_frame)
        self.ranked_layout.setContentsMargins(10, 0, 10, 0)
        self.ranked_layout.setSpacing(0)
        left_layout.addWidget(rank_frame)

        champ_frame = QFrame()
        champ_frame.setFixedSize(260, 180)
        champ_frame.setObjectName("ChampFrame")
        self.champ_frame_layout = QVBoxLayout(champ_frame)
        left_layout.addWidget(champ_frame)

        matches_container = QWidget()
        matches_container.setObjectName("MatchesContainer")
        self.scroll_area_layout = QVBoxLayout(matches_container)
        self.scroll_area_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_area_layout.setSpacing(10)
        self.scroll_area_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        widget2_layout.addStretch()
        widget2_layout.addWidget(left_frame)
        widget2_layout.addWidget(matches_container)
        widget2_layout.addStretch()

        self.scr_history.setWidget(widget2)
        self.main_layout.addWidget(self.scr_history)

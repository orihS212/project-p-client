
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

from constants.paths import LOGO_PATH, TITLE_LOGO_PATH
from db.queries import (
    get_player, get_match_history, get_random_player,
    get_champion_performance_sr, get_all_players, get_player_ranks,
)
from ui.db_worker import _run_worker
from ui.widgets.champion_performance import ChampionPerformance
from ui.widgets.ranked_solo import RankedSolo
from ui.widgets.scrollbar import AutoHideScrollBar
from ui.widgets.match_card import MatchCard
from ui.widgets.summoner import Summoner
from ui.widgets.titlebar import Titlebar


class MainWindow(QFrame):
    """Conteneur englobant qui n'affiche rien."""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Projet Prupru")
        self.setObjectName("MainWindow")
        self.setMinimumSize(1100, 600)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        icon = QIcon(str(LOGO_PATH))
        self.setWindowIcon(icon)

        outer_layout = QHBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self.projet_p = ProjetP(self)
        outer_layout.addWidget(self.projet_p)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.isMaximized():
            self.projet_p.central_widget.setFixedWidth(self.width())
        else:
            self.projet_p.central_widget.setFixedWidth(1100)


class ProjetP(QFrame):
    """Frame interne visible : fond opaque + bordure arrondie (via QSS)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ProjetP")

        outer_layout = QHBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        self.central_widget = QWidget()
        self.central_widget.setObjectName("CentralWidget")
        self.central_widget.setMinimumWidth(1100)

        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        self.title_bar = Titlebar(self.window(), str(TITLE_LOGO_PATH))
        self.main_layout.addWidget(self.title_bar)

        outer_layout.addStretch()
        outer_layout.addWidget(self.central_widget)
        outer_layout.addStretch()

        self.create_widget1()
        self.create_widget2()

        r = get_random_player()
        self.load_player_data(r["gameName"], r["tagLine"])

    def load_player_data(self, game_name: str, tag_line: str):
        """Charge les données d'un joueur et affiche ses dernières parties."""
        _run_worker(get_player, self.on_player_loaded, game_name, tag_line)

    def on_player_loaded(self, player: dict):
        if not player:
            print("Joueur non trouvé en DB.")
            return
        self.puuid = player["puuid"]

        if hasattr(self, "summoner_widget"):
            self.summoner_widget.deleteLater()

        players = get_all_players()
        self.summoner_widget = Summoner(player, players)
        self.summoner_widget.player_selected.connect(self.load_player_data)
        self.summoner_layout.addWidget(self.summoner_widget)

        _run_worker(get_match_history, self.on_matches_loaded, self.puuid, 20)
        _run_worker(get_champion_performance_sr, self.on_champion_perf_loaded, self.puuid)
        _run_worker(get_player_ranks, self.on_ranks_loaded, self.puuid)

    def on_ranks_loaded(self, ranks: dict):
        solo = ranks.get("RANKED_SOLO_5x5")

        if hasattr(self, "ranked_solo_widget"):
            self.ranked_solo_widget.deleteLater()

        self.ranked_solo_widget = RankedSolo(solo)
        self.ranked_layout.addWidget(self.ranked_solo_widget)

    def on_champion_perf_loaded(self, data: list[dict]):
        if hasattr(self, "champ_perf_widget"):
            self.champ_perf_widget.deleteLater()

        self.champ_perf_widget = ChampionPerformance(data)
        self.champ_frame_layout.addWidget(self.champ_perf_widget)

    def on_matches_loaded(self, matches: list[dict]):
        while self.scroll_area_layout.count():
            item = self.scroll_area_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for match_data in matches:
            widget = MatchCard(match_data)
            self.scroll_area_layout.addWidget(widget)

    def create_widget1(self):
        widget1 = QWidget()
        widget1.setObjectName("Widget1")
        widget1.setFixedHeight(180)
        widget1.setFixedWidth(1100)
        self.main_layout.addWidget(widget1, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.widget1_layout = QHBoxLayout(widget1)
        self.widget1_layout.setContentsMargins(10, 10, 10, 0)
        self.widget1_layout.setSpacing(10)

        summoner_frame = QFrame()
        summoner_frame.setFixedWidth(350)
        summoner_frame.setObjectName("SummonerFrame")
        self.widget1_layout.addWidget(summoner_frame)

        self.summoner_layout = QHBoxLayout(summoner_frame)
        self.summoner_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        rank_frame = QFrame()
        rank_frame.setFixedWidth(260)
        rank_frame.setObjectName("RankFrame")
        self.widget1_layout.addWidget(rank_frame)

        self.ranked_layout = QHBoxLayout(rank_frame)
        self.ranked_layout.setContentsMargins(10, 0, 10, 0)
        self.ranked_layout.setSpacing(0)

        champ_frame = QFrame()
        champ_frame.setFixedWidth(300)
        champ_frame.setObjectName("ChampFrame")
        self.widget1_layout.addWidget(champ_frame)

        self.champ_frame_layout = QVBoxLayout(champ_frame)

    def create_widget2(self):
        self.scr_history = QScrollArea()
        self.scr_history.setObjectName("ScrollAreaHistory")
        self.scr_history.setWidgetResizable(True)

        custom_scrollbar = AutoHideScrollBar()
        self.scr_history.setVerticalScrollBar(custom_scrollbar)
        custom_scrollbar.setSingleStep(25)

        container_widget = QWidget()
        container_widget.setObjectName("Widget2Container")
        self.scroll_area_layout = QVBoxLayout(container_widget)
        self.scroll_area_layout.setContentsMargins(10, 20, 0, 0)
        self.scroll_area_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.scr_history.setWidget(container_widget)
        self.main_layout.addWidget(self.scr_history)
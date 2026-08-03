import arrow
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout, QVBoxLayout, QGridLayout, QFrame, QLabel, QWidget
)


from db.queries import (
    get_mode_from_queue, get_match_participants, get_summoner_spell_icon, get_rune_icon, get_augment_icon
)
from ui.db_worker import _run_worker
from services.ddragon import champion_icon, item_icon
from services.image_loader import ImageLoader


def convert_game_duration(game_duration: int) -> str:
    """Convertit une durée en secondes en format mm:ss."""
    minutes, seconds = divmod(game_duration, 60)
    return f"{minutes:02d}:{seconds:02d}"


def game_result_as_player(result):
    """Convertit le placement en victoire ou défaite."""
    victory = ["victory", "1st", "2nd", "3rd", "4th"]
    defeat = ["defeat", "5th", "6th", "7th", "8th"]
    if result.lower() in victory:
        return "Victory"
    elif result.lower() in defeat:
        return "Defeat"
    else:
        return "Unknown"


class MatchCard(QFrame):
    def __init__(self, data: dict):
        super().__init__()

        data = data or {}
        self.match_id = data.get("matchId")
        self.game_result = 'Victory' if data.get("win") else "Defeat"
        self.champion_name = data.get("championName", "MonkeyKing")
        self.kills = data.get("kills", 0)
        self.deaths = data.get("deaths", 0)
        self.assists = data.get("assists", 0)
        self.kda_ratio = data.get("kda", 0.0)
        self.damage = data.get("totalDamageDealtToChampions", 0)
        self.dpm = data.get("damagePerMinute", 0.0)
        self.game_duration = data.get("gameDuration", 0)
        self.game_endtime = data.get("gameEndTimestamp", 0)
        self.queue_id = data.get("queueId", 0)
        self.game_mode = get_mode_from_queue(self.queue_id)
        self.items = [data.get(f"item{i}", 0) for i in range(7)]
        self.augments = [data.get(f"playerAugment{i}", 0) for i in range(1, 5)]
        self.summoner_spells_id = [data.get(f"summoner{i}Id", 0) for i in range(1, 3)]
        self.keystone = data.get("keystone", 0)
        self.sub_style = data.get("subStyle", 0)
        self.game_version = data.get("gameVersion", 0)
        self.setup_ui()

        self.setBaseSize(860, 150)
        self.setFixedWidth(800)

    def _load_participants(self):
        if not self.match_id:
            return
        _run_worker(get_match_participants, self.on_participants_loaded, self.match_id, self.queue_id)

    def on_participants_loaded(self, participants: list[dict]):
        # Vide les deux layouts d'équipe
        for layout in (self.team1_layout, self.team2_layout):
            while layout.count():
                item = layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

        if self.queue_id == 1700:
            self._setup_arena_composition(participants)
        else:
            self._setup_standard_composition(participants)


    def _setup_standard_composition(self, participants: list[dict]):
        position_order = {"TOP": 0, "JUNGLE": 1, "MIDDLE": 2, "BOTTOM": 3, "UTILITY": 4, "": 5}
        participants.sort(key=lambda p: (p["teamId"], position_order.get(p.get("teamPosition", ""), 5)))
        team1 = participants[:5]
        team2 = participants[5:10]

        for row, participant in enumerate(team1):
            self.create_player_widgets(
                self.team1_layout, participant.get("championName", ""),
                participant.get("displayName", "Unknown"), row, 0
            )
        for row, participant in enumerate(team2):
            self.create_player_widgets(
                self.team2_layout, participant.get("championName", ""),
                participant.get("displayName", "Unknown"), row, 0
            )

    def _setup_arena_composition(self, participants: list[dict]):
        duo_counter = {}
        for participant in participants:
            placement = participant["placement"]
            if placement > 4:
                continue

            row = placement - 1
            duo_counter[placement] = duo_counter.get(placement, 0)
            layout = self.team1_layout if duo_counter[placement] == 0 else self.team2_layout
            duo_counter[placement] += 1
            self.create_player_widgets(
                layout, participant.get("championName", ""),
                participant.get("displayName", "Unknown"), row, 0
            )

    def create_player_widgets(self, layout, champion_name, summoner_name, row, col):
        """Crée les widgets pour un joueur et les ajoute au layout."""
        icon_label = QLabel()
        icon_label.setObjectName("PlayerPix")
        layout.addWidget(icon_label, row, col)
        ImageLoader().load(champion_icon(champion_name), lambda pm, lbl=icon_label: lbl.setPixmap(
            pm.scaled(25, 25, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        ))
        lbl_summoner_name = QLabel(summoner_name)
        lbl_summoner_name.setObjectName("SummonerName")
        layout.addWidget(lbl_summoner_name, row, col + 1)


    def create_item_widgets(self, layout, item_id, row, col):
        """Crée les widgets des items de fin de partie."""
        if item_id == 0:
            item_id = 7050  # slot vide

        icon_label = QLabel()
        icon_label.setObjectName("item")
        layout.addWidget(icon_label, row, col)
        ImageLoader().load(item_icon(item_id), lambda pm, lbl=icon_label: lbl.setPixmap(
            pm.scaled(25, 25, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        ))

    def setup_player_item_display(self, layout):
        positions = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3)]
        for i, item_id in enumerate(self.items):
            row, col = positions[i]
            self.create_item_widgets(layout, item_id, row, col)


    def setup_spells_and_augments_display(self):
        """Modifie l'affichage à envoyer selon le type de partie."""
        if self.queue_id in (400, 420, 440, 700, 450, 720):
            self.display_sr_summoner_spells_and_runes(self.runes_layout)
        elif self.queue_id == 1700:
            self.display_arena_augments(self.runes_layout)


    def add_summoner_spell_widget(self, layout, summoner_spell_id, row, col):
        """Ajoute les widgets des sorts d'invocateurs sélectionnés au début de la partie."""
        icon_label = QLabel()
        icon_label.setObjectName("SummonerSpell")
        layout.addWidget(icon_label, row, col)
        ImageLoader().load(get_summoner_spell_icon(summoner_spell_id), lambda pm, lbl=icon_label: lbl.setPixmap(
            pm.scaled(25, 25, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        ))


    def add_rune_widget(self, layout, rune_id, row, col):
        """Ajoute les widgets des runes sélectionnées au début de la partie."""
        icon_label = QLabel()
        icon_label.setObjectName("Runes")
        layout.addWidget(icon_label, row, col)
        ImageLoader().load(get_rune_icon(rune_id), lambda pm, lbl=icon_label: lbl.setPixmap(
            pm.scaled(25, 25, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        ))

    def display_sr_summoner_spells_and_runes(self, layout):
        """Affiche les sorts d'invocateur et runes utilisés au cours de la partie."""
        for i, summoner_spell_id in enumerate(self.summoner_spells_id):
            self.add_summoner_spell_widget(layout, summoner_spell_id, row=i, col=0)

        self.add_rune_widget(layout, self.keystone, row=0, col=1)
        self.add_rune_widget(layout, self.sub_style, row=1, col=1)

    def add_augments_widget(self, layout, augment_id, row, col):
        """Ajoute les widgets des augmentations choisies lors d'une partie d'arène."""
        icon_label = QLabel()
        icon_label.setObjectName("Augments")
        layout.addWidget(icon_label, row, col)
        ImageLoader().load(get_augment_icon(augment_id), lambda pm, lbl=icon_label: lbl.setPixmap(
            pm.scaled(25, 25, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        ))

    def display_arena_augments(self, layout):
        """Affiche les augmentations choisies lors d'une partie d'arène."""
        positions = [(0, 0), (0, 1), (1, 0), (1, 1), (0, 2), (1, 2)]
        for i, augment_id in enumerate(self.augments):
            row, col = positions[i]
            self.add_augments_widget(layout, augment_id, row, col)


    def setup_ui(self):
        self.match_widget_full_layout = QHBoxLayout()
        self.match_widget_full_layout.setContentsMargins(0, 0, 0, 0)
        self.match_widget_full_layout.setSpacing(0)
        self.setLayout(self.match_widget_full_layout)

        self.match_widget_main_layout = QVBoxLayout()
        self.match_widget_main_layout.setContentsMargins(0, 0, 0, 0)
        self.match_widget_main_layout.setSpacing(0)
        self.match_widget_full_layout.addLayout(self.match_widget_main_layout)

        self.match_widget_top_frame = QFrame()
        self.match_widget_top_frame.setObjectName(f"MatchWidget{game_result_as_player(self.game_result)}")
        self.match_widget_top_frame.setFixedHeight(148)
        self.match_widget_top_layout = QHBoxLayout(self.match_widget_top_frame)
        self.match_widget_top_layout.setContentsMargins(0, 0, 0, 0)
        self.match_widget_top_layout.setSpacing(0)
        self.match_widget_main_layout.addWidget(self.match_widget_top_frame)
        # self.match_widget_main_layout.addLayout(self.match_widget_top_layout)

        # --- Section champion joué ---
        self.champion_played_layout = QVBoxLayout()
        self.champion_played_layout.setContentsMargins(20, 20, 20, 20)

        # Champion Icon
        self.champion_played_icon = QLabel()

        ImageLoader().load(champion_icon(self.champion_name), lambda pixmap, lbl=self.champion_played_icon: lbl.setPixmap(
            pixmap.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        ))


        # try:
        #     pixmap = QPixmap(os.path.join(CHAMPIONS_ICONS_DIR, f"{self.champion_name}.png"))
        #     if pixmap.isNull():
        #         raise FileNotFoundError
        #     scaled_pixmap = pixmap.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio,
        #                                   Qt.TransformationMode.SmoothTransformation)
        #
        #     self.champion_played_icon.setPixmap(scaled_pixmap)
        #     self.champion_played_icon.setFixedSize(scaled_pixmap.size())
        # except FileNotFoundError:
        #     self.champion_played_icon.setStyleSheet("background-color: #880000; border-radius: 5px;")
        #     self.champion_played_icon.setFixedSize(50, 50)
        self.champion_played_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.champion_played_icon.setObjectName(f"ChampionPlayed{game_result_as_player(self.game_result)}")
        self.champion_played_layout.addWidget(self.champion_played_icon)

        self.champion_played_layout.addStretch()

        self.match_widget_top_layout.addLayout(self.champion_played_layout)

        # --- Section stats fin de partie ---
        self.match_end_stats_layout = QVBoxLayout()

        # -- Section résumé de la partie --
        self.match_resume_layout = QHBoxLayout()
        self.match_resume_layout.setContentsMargins(0, 10, 0, 20)
        self.match_resume_layout.setSpacing(0)

        self.lbl_game_result = QLabel(self.game_result)
        self.lbl_game_result.setObjectName(f"GameResult{game_result_as_player(self.game_result)}")

        self.match_resume_layout.addWidget(self.lbl_game_result)
        self.match_resume_layout.addSpacing(10)

        self.lbl_game_mode = QLabel(f"•   {self.game_mode}")
        self.lbl_game_mode.setObjectName("GameMode")
        self.match_resume_layout.addWidget(self.lbl_game_mode)
        self.match_resume_layout.addSpacing(10)

        game_duration_display = convert_game_duration(self.game_duration)
        self.lbl_game_duration = QLabel(f"•   {game_duration_display}")
        self.lbl_game_duration.setObjectName("GameDuration")
        self.match_resume_layout.addWidget(self.lbl_game_duration)
        self.match_resume_layout.addSpacing(10)

        game_date_display = arrow.get(self.game_endtime).humanize(locale='fr')
        self.lbl_game_date = QLabel(f"•   {game_date_display}")
        self.lbl_game_date.setObjectName("GameEndTime")
        self.match_resume_layout.addWidget(self.lbl_game_date)

        self.match_resume_layout.addStretch()

        self.match_end_stats_layout.addLayout(self.match_resume_layout)

        # -- Section détail fin de partie --
        self.match_end_detail_layout = QHBoxLayout()
        self.match_end_detail_layout.setContentsMargins(0, 0, 0, 25)

        # - Section KDA -
        self.kda_layout = QVBoxLayout()

        self.lbl_kda = QLabel(f"{self.kda_ratio:.1f} KDA")
        self.lbl_kda.setObjectName("KDA")
        self.kda_layout.addWidget(self.lbl_kda)

        self.lbl_kda_details = QLabel(f"{self.kills}/{self.deaths}/{self.assists}")
        self.lbl_kda_details.setObjectName("KdaDetails")
        self.kda_layout.addWidget(self.lbl_kda_details)

        self.match_end_detail_layout.addLayout(self.kda_layout)
        self.match_end_detail_layout.addSpacing(30)

        # - Section DPM -
        self.damage_per_minute_layout = QVBoxLayout()

        self.lbl_damage_per_minute = QLabel(f"{self.dpm:.0f} DPM")
        self.lbl_damage_per_minute.setObjectName("DamagePerMinute")
        self.damage_per_minute_layout.addWidget(self.lbl_damage_per_minute)

        damage_display = f"{self.damage:,}".replace(",", " ")
        self.lbl_damage_dealt = QLabel(damage_display)
        self.lbl_damage_dealt.setObjectName("DamageDealt")
        self.damage_per_minute_layout.addWidget(self.lbl_damage_dealt)

        self.match_end_detail_layout.addLayout(self.damage_per_minute_layout)
        self.match_end_detail_layout.addSpacing(30)

        # - Section Runes -
        self.runes_layout = QGridLayout()
        self.runes_layout.setSpacing(1)

        self.setup_spells_and_augments_display()

        self.match_end_detail_layout.addLayout(self.runes_layout)
        self.match_end_detail_layout.addSpacing(30)

        # - Section Items -
        self.items_layout = QGridLayout()
        self.items_layout.setSpacing(3)

        self.setup_player_item_display(self.items_layout)

        self.match_end_detail_layout.addLayout(self.items_layout)
        self.match_end_detail_layout.addStretch()

        self.match_end_stats_layout.addLayout(self.match_end_detail_layout)

        self.match_widget_top_layout.addLayout(self.match_end_stats_layout)

        # --- Section Compositions d'équipe ---

        TEAM_WIDGET_WIDTH = 130

        self.team_composition_container = QHBoxLayout()
        self.team_composition_container.setContentsMargins(10, 5, 10, 5)
        self.team_composition_container.setSpacing(8)

        # Équipe 1
        self.team1_widget = QWidget()
        self.team1_widget.setObjectName("TeamWidget")
        self.team1_widget.setFixedWidth(TEAM_WIDGET_WIDTH)
        self.team1_layout = QGridLayout(self.team1_widget)
        self.team1_layout.setContentsMargins(0, 0, 0, 0)
        self.team1_layout.setHorizontalSpacing(3)
        self.team1_layout.setVerticalSpacing(1)
        self.team1_layout.setColumnStretch(1, 1)

        # Équipe 2
        self.team2_widget = QWidget()
        self.team2_widget.setObjectName("TeamWidget")
        self.team2_widget.setFixedWidth(TEAM_WIDGET_WIDTH)
        self.team2_layout = QGridLayout(self.team2_widget)
        self.team2_layout.setContentsMargins(0, 0, 0, 0)
        self.team2_layout.setHorizontalSpacing(3)
        self.team2_layout.setVerticalSpacing(1)
        self.team2_layout.setColumnStretch(1, 1)

        self.team_composition_container.addWidget(self.team1_widget)
        self.team_composition_container.addWidget(self.team2_widget)

        self._load_participants()

        self.match_widget_top_layout.addLayout(self.team_composition_container)





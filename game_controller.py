from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QFrame, QStackedWidget,
                             QSpacerItem, QSizePolicy, QGraphicsDropShadowEffect,
                             QMessageBox, QScrollArea)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt5.QtGui import QFont, QColor
from typing import Optional

from game_model import GameState, LevelConfig
from game_view import GameView
from data_manager import DataManager

class ResultWidget(QFrame):
    play_again = pyqtSignal()
    back_to_menu = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data_manager = DataManager()
        
        self.setMinimumSize(600, 500)
        self._setup_ui()
    
    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)
        
        title_frame = QFrame()
        title_layout = QVBoxLayout(title_frame)
        
        self.result_icon = QLabel()
        self.result_icon.setAlignment(Qt.AlignCenter)
        self.result_icon.setStyleSheet("font-size: 60px;")
        self.result_icon.setText("🏆")
        title_layout.addWidget(self.result_icon)
        
        self.result_title = QLabel()
        self.result_title.setAlignment(Qt.AlignCenter)
        self.result_title.setStyleSheet("""
            color: #f1c40f;
            font-size: 32px;
            font-weight: bold;
        """)
        self.result_title.setText("游戏结束")
        title_layout.addWidget(self.result_title)
        
        main_layout.addWidget(title_frame)
        
        stats_scroll = QScrollArea()
        stats_scroll.setWidgetResizable(True)
        stats_scroll.setStyleSheet("""
            QScrollArea {
                background-color: rgba(255, 255, 255, 0.05);
                border-radius: 15px;
                border: none;
            }
            QScrollBar:vertical {
                background-color: rgba(255, 255, 255, 0.1);
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: rgba(255, 255, 255, 0.3);
                border-radius: 5px;
            }
        """)
        
        stats_container = QFrame()
        stats_layout = QVBoxLayout(stats_container)
        stats_layout.setContentsMargins(20, 20, 20, 20)
        stats_layout.setSpacing(15)
        
        self.score_row = self._create_stat_row("总分", "0", "#e67e22")
        stats_layout.addWidget(self.score_row)
        
        self.level_row = self._create_stat_row("到达关卡", "1", "#9b59b6")
        stats_layout.addWidget(self.level_row)
        
        self.combo_row = self._create_stat_row("最高连击", "0", "#e74c3c")
        stats_layout.addWidget(self.combo_row)
        
        self.sorted_row = self._create_stat_row("分拣包裹数", "0", "#3498db")
        stats_layout.addWidget(self.sorted_row)
        
        self.errors_row = self._create_stat_row("错误次数", "0", "#95a5a6")
        stats_layout.addWidget(self.errors_row)
        
        self.high_score_row = self._create_stat_row("历史最高", "0", "#f1c40f")
        stats_layout.addWidget(self.high_score_row)
        
        stats_scroll.setWidget(stats_container)
        main_layout.addWidget(stats_scroll, 1)
        
        self.new_record_label = QLabel()
        self.new_record_label.setAlignment(Qt.AlignCenter)
        self.new_record_label.setStyleSheet("""
            color: #f1c40f;
            font-size: 20px;
            font-weight: bold;
        """)
        self.new_record_label.setText("🎉 新纪录!")
        self.new_record_label.hide()
        main_layout.addWidget(self.new_record_label)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(20)
        
        buttons_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        self.play_again_btn = self._create_button("🔄 再来一局", "#27ae60", "#2ecc71")
        self.play_again_btn.clicked.connect(self.play_again.emit)
        buttons_layout.addWidget(self.play_again_btn)
        
        self.menu_btn = self._create_button("🏠 返回菜单", "#3498db", "#2980b9")
        self.menu_btn.clicked.connect(self.back_to_menu.emit)
        buttons_layout.addWidget(self.menu_btn)
        
        buttons_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        main_layout.addLayout(buttons_layout)
        
        self.setStyleSheet("""
            ResultWidget {
                background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2c3e50, stop:1 #1a252f);
                border-radius: 20px;
            }
        """)
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 5)
        self.setGraphicsEffect(shadow)
    
    def _create_stat_row(self, label: str, value: str, color: str) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(255, 255, 255, 0.08);
                border-radius: 10px;
                padding: 10px;
            }}
        """)
        
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(20, 15, 20, 15)
        
        label_widget = QLabel(label)
        label_widget.setStyleSheet("""
            color: #bdc3c7;
            font-size: 16px;
            font-weight: bold;
        """)
        layout.addWidget(label_widget)
        
        layout.addItem(QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        value_widget = QLabel(value)
        value_widget.setObjectName("value")
        value_widget.setStyleSheet(f"""
            color: {color};
            font-size: 24px;
            font-weight: bold;
        """)
        layout.addWidget(value_widget)
        
        return frame
    
    def _create_button(self, text: str, color: str, hover_color: str) -> QPushButton:
        btn = QPushButton(text)
        btn.setFixedSize(160, 50)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 12px;
                font-size: 15px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:pressed {{
                background-color: {color};
            }}
        """)
        return btn
    
    def set_results(self, score: int, level: int, max_combo: int, 
                    packages_sorted: int, errors: int):
        value_widget = self.score_row.findChild(QLabel, "value")
        value_widget.setText(str(score))
        
        value_widget = self.level_row.findChild(QLabel, "value")
        value_widget.setText(str(level))
        
        value_widget = self.combo_row.findChild(QLabel, "value")
        value_widget.setText(f"{max_combo}x")
        
        value_widget = self.sorted_row.findChild(QLabel, "value")
        value_widget.setText(str(packages_sorted))
        
        value_widget = self.errors_row.findChild(QLabel, "value")
        value_widget.setText(str(errors))
        
        high_score = self._data_manager.get_high_score()
        value_widget = self.high_score_row.findChild(QLabel, "value")
        value_widget.setText(str(high_score))
        
        is_new_record = score > high_score
        self.new_record_label.setVisible(is_new_record)
        
        if score >= 2000:
            self.result_icon.setText("🏆")
            self.result_title.setText("大师级表现!")
        elif score >= 1000:
            self.result_icon.setText("🌟")
            self.result_title.setText("出色表现!")
        elif score >= 500:
            self.result_icon.setText("⭐")
            self.result_title.setText("不错的成绩!")
        else:
            self.result_icon.setText("📦")
            self.result_title.setText("继续加油!")

class RecordsWidget(QFrame):
    back_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data_manager = DataManager()
        
        self.setMinimumSize(600, 500)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        title_label = QLabel("📊 历史记录")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            color: #f1c40f;
            font-size: 28px;
            font-weight: bold;
        """)
        layout.addWidget(title_label)
        
        stats_frame = QFrame()
        stats_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.08);
                border-radius: 15px;
            }
        """)
        stats_layout = QHBoxLayout(stats_frame)
        stats_layout.setContentsMargins(20, 15, 20, 15)
        stats_layout.setSpacing(30)
        
        stats = self._data_manager.get_statistics()
        
        games_stat = self._create_stat_item("游戏次数", str(stats['total_games']), "#3498db")
        stats_layout.addWidget(games_stat)
        
        avg_stat = self._create_stat_item("平均得分", str(stats['average_score']), "#9b59b6")
        stats_layout.addWidget(avg_stat)
        
        best_stat = self._create_stat_item("最高得分", str(stats['best_score']), "#f1c40f")
        stats_layout.addWidget(best_stat)
        
        layout.addWidget(stats_frame)
        
        records_label = QLabel("最近游戏记录")
        records_label.setStyleSheet("""
            color: #ecf0f1;
            font-size: 18px;
            font-weight: bold;
        """)
        layout.addWidget(records_label)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background-color: rgba(255, 255, 255, 0.1);
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: rgba(255, 255, 255, 0.3);
                border-radius: 5px;
            }
        """)
        
        records_container = QFrame()
        records_layout = QVBoxLayout(records_container)
        records_layout.setContentsMargins(0, 0, 0, 0)
        records_layout.setSpacing(10)
        
        records = self._data_manager.get_top_records(10)
        
        if not records:
            empty_label = QLabel("暂无游戏记录")
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setStyleSheet("""
                color: rgba(255, 255, 255, 0.5);
                font-size: 16px;
                padding: 40px;
            """)
            records_layout.addWidget(empty_label)
        else:
            for i, record in enumerate(records):
                record_frame = self._create_record_row(i + 1, record)
                records_layout.addWidget(record_frame)
        
        records_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))
        scroll.setWidget(records_container)
        layout.addWidget(scroll, 1)
        
        back_btn = self._create_button("← 返回", "#95a5a6", "#7f8c8d")
        back_btn.clicked.connect(self.back_requested.emit)
        
        btn_layout = QHBoxLayout()
        btn_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        btn_layout.addWidget(back_btn)
        btn_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        layout.addLayout(btn_layout)
        
        self.setStyleSheet("""
            RecordsWidget {
                background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2c3e50, stop:1 #1a252f);
                border-radius: 20px;
            }
        """)
    
    def _create_stat_item(self, label: str, value: str, color: str) -> QFrame:
        frame = QFrame()
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        
        label_widget = QLabel(label)
        label_widget.setAlignment(Qt.AlignCenter)
        label_widget.setStyleSheet("""
            color: #bdc3c7;
            font-size: 12px;
        """)
        layout.addWidget(label_widget)
        
        value_widget = QLabel(value)
        value_widget.setAlignment(Qt.AlignCenter)
        value_widget.setStyleSheet(f"""
            color: {color};
            font-size: 24px;
            font-weight: bold;
        """)
        layout.addWidget(value_widget)
        
        return frame
    
    def _create_record_row(self, rank: int, record) -> QFrame:
        frame = QFrame()
        
        if rank == 1:
            frame.setStyleSheet("""
                QFrame {
                    background-color: rgba(241, 196, 15, 0.2);
                    border: 2px solid rgba(241, 196, 15, 0.5);
                    border-radius: 10px;
                }
            """)
        elif rank == 2:
            frame.setStyleSheet("""
                QFrame {
                    background-color: rgba(189, 195, 199, 0.2);
                    border: 2px solid rgba(189, 195, 199, 0.5);
                    border-radius: 10px;
                }
            """)
        elif rank == 3:
            frame.setStyleSheet("""
                QFrame {
                    background-color: rgba(211, 84, 0, 0.2);
                    border: 2px solid rgba(211, 84, 0, 0.5);
                    border-radius: 10px;
                }
            """)
        else:
            frame.setStyleSheet("""
                QFrame {
                    background-color: rgba(255, 255, 255, 0.05);
                    border-radius: 10px;
                }
            """)
        
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(15)
        
        rank_label = QLabel(f"#{rank}")
        if rank == 1:
            rank_label.setStyleSheet("color: #f1c40f; font-size: 18px; font-weight: bold;")
        elif rank == 2:
            rank_label.setStyleSheet("color: #bdc3c7; font-size: 18px; font-weight: bold;")
        elif rank == 3:
            rank_label.setStyleSheet("color: #d35400; font-size: 18px; font-weight: bold;")
        else:
            rank_label.setStyleSheet("color: #7f8c8d; font-size: 16px; font-weight: bold;")
        layout.addWidget(rank_label)
        
        score_label = QLabel(f"{record.score}分")
        score_label.setStyleSheet("color: #e67e22; font-size: 16px; font-weight: bold;")
        layout.addWidget(score_label)
        
        level_label = QLabel(f"关卡{record.level}")
        level_label.setStyleSheet("color: #9b59b6; font-size: 14px;")
        layout.addWidget(level_label)
        
        combo_label = QLabel(f"最高{record.max_combo}连击")
        combo_label.setStyleSheet("color: #e74c3c; font-size: 14px;")
        layout.addWidget(combo_label)
        
        layout.addItem(QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        date_label = QLabel(record.date)
        date_label.setStyleSheet("color: rgba(255, 255, 255, 0.5); font-size: 12px;")
        layout.addWidget(date_label)
        
        return frame
    
    def _create_button(self, text: str, color: str, hover_color: str) -> QPushButton:
        btn = QPushButton(text)
        btn.setFixedSize(120, 45)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {hover_color};
            }}
            QPushButton:pressed {{
                background-color: {color};
            }}
        """)
        return btn
    
    def refresh(self):
        for i in reversed(range(self.layout().count())):
            item = self.layout().itemAt(i)
            if item.widget() and isinstance(item.widget(), QScrollArea):
                self.layout().removeItem(item)
                item.widget().deleteLater()
                break
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background-color: rgba(255, 255, 255, 0.1);
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: rgba(255, 255, 255, 0.3);
                border-radius: 5px;
            }
        """)
        
        records_container = QFrame()
        records_layout = QVBoxLayout(records_container)
        records_layout.setContentsMargins(0, 0, 0, 0)
        records_layout.setSpacing(10)
        
        records = self._data_manager.get_top_records(10)
        
        if not records:
            empty_label = QLabel("暂无游戏记录")
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setStyleSheet("""
                color: rgba(255, 255, 255, 0.5);
                font-size: 16px;
                padding: 40px;
            """)
            records_layout.addWidget(empty_label)
        else:
            for i, record in enumerate(records):
                record_frame = self._create_record_row(i + 1, record)
                records_layout.addWidget(record_frame)
        
        records_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Minimum, QSizePolicy.Expanding))
        scroll.setWidget(records_container)
        
        for i in range(self.layout().count()):
            item = self.layout().itemAt(i)
            if item.widget() and isinstance(item.widget(), QPushButton):
                self.layout().insertWidget(i, scroll, 1)
                break

class GameController(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data_manager = DataManager()
        self._game_state = GameState()
        self._game_state.high_score = self._data_manager.get_high_score()
        
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)
        
        self._spawn_timer = QTimer(self)
        self._spawn_timer.timeout.connect(self._spawn_package)
        
        self._setup_ui()
        self._connect_signals()
        
        self.setWindowTitle("快递分拣大师")
        self.setMinimumSize(1200, 800)
        self.showMaximized()
        
        self._update_high_score()
    
    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self._stacked_widget = QStackedWidget()
        
        self._game_view = GameView()
        self._result_view = ResultWidget()
        self._records_view = RecordsWidget()
        
        self._stacked_widget.addWidget(self._game_view)
        self._stacked_widget.addWidget(self._result_view)
        self._stacked_widget.addWidget(self._records_view)
        
        main_layout.addWidget(self._stacked_widget)
        
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1a252f;
            }
        """)
    
    def _connect_signals(self):
        self._game_view.control_bar.start_game.connect(self._start_game)
        self._game_view.control_bar.pause_game.connect(self._pause_game)
        self._game_view.control_bar.resume_game.connect(self._resume_game)
        self._game_view.control_bar.restart_game.connect(self._restart_game)
        self._game_view.control_bar.show_records.connect(self._show_records)
        
        self._result_view.play_again.connect(self._play_again)
        self._result_view.back_to_menu.connect(self._back_to_game_view)
        
        self._records_view.back_requested.connect(self._back_to_game_view)
    
    def _update_high_score(self):
        high_score = self._data_manager.get_high_score()
        self._game_view.status_bar.set_high_score(high_score)
    
    def _setup_level(self, level: int):
        config = LevelConfig.get_config(level)
        criteria = config["criteria"]
        
        self._game_view.setup_sorting_slots(criteria)
        self._game_view.connect_game_controller(self)
        
        self._spawn_timer.setInterval(config["package_spawn_rate"])
    
    def _start_game(self):
        self._game_state.reset()
        self._setup_level(1)
        self._game_view.clear_all_packages()
        self._game_view.reset_slots()
        
        self._game_state.is_playing = True
        self._game_state.is_paused = False
        
        self._game_view.status_bar.reset()
        self._update_high_score()
        
        self._timer.start(1000)
        self._spawn_timer.start()
        self._game_view.start_conveyor_animation()
        
        self._spawn_package()
    
    def _pause_game(self):
        self._game_state.is_paused = True
        self._timer.stop()
        self._spawn_timer.stop()
        self._game_view.stop_conveyor_animation()
    
    def _resume_game(self):
        self._game_state.is_paused = False
        self._timer.start(1000)
        
        config = LevelConfig.get_config(self._game_state.level)
        self._spawn_timer.start(config["package_spawn_rate"])
        self._game_view.start_conveyor_animation()
    
    def _restart_game(self):
        self._timer.stop()
        self._spawn_timer.stop()
        self._game_view.stop_conveyor_animation()
        
        self._game_state.reset()
        self._game_view.clear_all_packages()
        self._game_view.reset_slots()
        self._game_view.status_bar.reset()
        self._game_view.control_bar.reset()
        self._update_high_score()
    
    def _on_tick(self):
        self._game_state.time_remaining -= 1
        self._game_view.status_bar.set_time(self._game_state.time_remaining)
        
        if self._game_state.time_remaining <= 0:
            self._end_game()
    
    def _spawn_package(self):
        if not self._game_state.is_playing or self._game_state.is_paused:
            return
        
        config = LevelConfig.get_config(self._game_state.level)
        max_packages = config["max_packages"]
        
        if self._game_view.get_package_count() >= max_packages:
            return
        
        criteria = config["criteria"]
        package = self._game_view.create_package(criteria)
        self._game_view.add_package_to_conveyor(package)
    
    def on_package_accepted(self, package_id: int, slot_id: int):
        package = self._game_view.get_package(package_id)
        if not package:
            return
        
        self._game_state.add_combo()
        self._game_state.packages_sorted += 1
        
        base_score = 100
        earned_score = self._game_state.calculate_score(base_score)
        self._game_state.score += earned_score
        
        leveled_up = self._game_state.check_level_up()
        if leveled_up:
            self._setup_level(self._game_state.level)
            
            config = LevelConfig.get_config(self._game_state.level)
            if config["time_bonus"] > 0:
                self._game_state.time_remaining += config["time_bonus"]
                self._show_message(f"🎉 升级到关卡 {self._game_state.level}! 获得 {config['time_bonus']} 秒奖励时间!")
            else:
                self._show_message(f"🎉 升级到关卡 {self._game_state.level}!")
        
        self._game_view.status_bar.set_score(self._game_state.score)
        self._game_view.status_bar.set_combo(self._game_state.combo)
        self._game_view.status_bar.set_level(self._game_state.level)
        self._game_view.status_bar.set_time(self._game_state.time_remaining)
        
        self._game_view.remove_package(package_id)
    
    def on_package_rejected(self, package_id: int, slot_id: int):
        package = self._game_view.get_package(package_id)
        if not package:
            return
        
        self._game_state.reset_combo()
        self._game_state.errors += 1
        
        penalty = 50
        self._game_state.score = max(0, self._game_state.score - penalty)
        
        self._game_state.time_remaining = max(0, self._game_state.time_remaining - 3)
        
        self._game_view.status_bar.set_score(self._game_state.score)
        self._game_view.status_bar.set_combo(self._game_state.combo)
        self._game_view.status_bar.set_time(self._game_state.time_remaining)
        
        self._show_message(f"✗ 分拣错误! 扣除 {penalty} 分和 3 秒时间")
    
    def _show_message(self, message: str):
        pass
    
    def _end_game(self):
        self._timer.stop()
        self._spawn_timer.stop()
        self._game_view.stop_conveyor_animation()
        
        self._game_state.is_playing = False
        
        self._data_manager.add_game_record(
            score=self._game_state.score,
            level=self._game_state.level,
            max_combo=self._game_state.max_combo,
            packages_sorted=self._game_state.packages_sorted,
            errors=self._game_state.errors
        )
        
        self._result_view.set_results(
            score=self._game_state.score,
            level=self._game_state.level,
            max_combo=self._game_state.max_combo,
            packages_sorted=self._game_state.packages_sorted,
            errors=self._game_state.errors
        )
        
        self._stacked_widget.setCurrentWidget(self._result_view)
        
        self._update_high_score()
        self._game_view.control_bar.set_game_over()
    
    def _play_again(self):
        self._stacked_widget.setCurrentWidget(self._game_view)
        self._restart_game()
    
    def _back_to_game_view(self):
        self._stacked_widget.setCurrentWidget(self._game_view)
    
    def _show_records(self):
        self._records_view.refresh()
        self._stacked_widget.setCurrentWidget(self._records_view)
    
    def get_package(self, package_id: int) -> Optional[object]:
        return self._game_view.get_package(package_id)
    
    def closeEvent(self, event):
        self._timer.stop()
        self._spawn_timer.stop()
        super().closeEvent(event)

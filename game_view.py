from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QFrame, QStackedWidget,
                             QSpacerItem, QSizePolicy, QGraphicsDropShadowEffect,
                             QMessageBox, QProgressBar)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt5.QtGui import (QFont, QColor, QPainter, QLinearGradient, 
                         QBrush, QPen, QPixmap)
import random
from typing import List, Dict, Optional

from game_model import (Package, SortingSlot, GameState, ColorType, 
                        WeightType, DestinationType, COLOR_CONFIG, 
                        WEIGHT_CONFIG, DESTINATION_CONFIG, LevelConfig)
from ui_components import PackageWidget, ConveyorWidget, SortingSlotWidget
from data_manager import DataManager

class StatusBarWidget(QFrame):
    score_changed = pyqtSignal(int)
    combo_changed = pyqtSignal(int)
    time_changed = pyqtSignal(int)
    level_changed = pyqtSignal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._score = 0
        self._combo = 0
        self._time_remaining = 60
        self._level = 1
        self._high_score = 0
        
        self.setMinimumHeight(80)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(15)
        
        time_frame = self._create_stat_frame("⏱️ 时间", str(self._time_remaining) + "s", "#3498db")
        layout.addWidget(time_frame)
        
        score_frame = self._create_stat_frame("⭐ 分数", str(self._score), "#e67e22")
        self.score_label = score_frame.findChild(QLabel, "value")
        layout.addWidget(score_frame)
        
        combo_frame = self._create_stat_frame("🔥 连击", f"{self._combo}x", "#e74c3c")
        self.combo_label = combo_frame.findChild(QLabel, "value")
        layout.addWidget(combo_frame)
        
        level_frame = self._create_stat_frame("🎯 关卡", str(self._level), "#9b59b6")
        self.level_label = level_frame.findChild(QLabel, "value")
        layout.addWidget(level_frame)
        
        high_frame = self._create_stat_frame("🏆 最高分", str(self._high_score), "#f1c40f")
        self.high_label = high_frame.findChild(QLabel, "value")
        layout.addWidget(high_frame)
        
        self.setStyleSheet("""
            StatusBarWidget {
                background-color: rgba(44, 62, 80, 0.95);
                border-radius: 15px;
            }
        """)
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)
    
    def _create_stat_frame(self, title: str, value: str, color: str) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(255, 255, 255, 0.08);
                border-radius: 10px;
                padding: 5px;
            }}
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(2)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {color};
            font-size: 11px;
            font-weight: bold;
        """)
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setObjectName("value")
        value_label.setStyleSheet("""
            color: white;
            font-size: 20px;
            font-weight: bold;
        """)
        value_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_label)
        
        return frame
    
    def set_score(self, score: int):
        self._score = score
        self.score_label.setText(str(score))
        self.score_changed.emit(score)
    
    def set_combo(self, combo: int):
        self._combo = combo
        self.combo_label.setText(f"{combo}x")
        
        if combo >= 5:
            self.combo_label.setStyleSheet("""
                color: #e74c3c;
                font-size: 20px;
                font-weight: bold;
            """)
        elif combo >= 3:
            self.combo_label.setStyleSheet("""
                color: #f39c12;
                font-size: 20px;
                font-weight: bold;
            """)
        else:
            self.combo_label.setStyleSheet("""
                color: white;
                font-size: 20px;
                font-weight: bold;
            """)
        
        self.combo_changed.emit(combo)
    
    def set_time(self, time: int):
        self._time_remaining = time
        self.score_label.parent().findChildren(QLabel)[0].setText("⏱️ 时间")
        
        time_frame = self.layout().itemAt(0).widget()
        value_label = time_frame.findChild(QLabel, "value")
        value_label.setText(f"{time}s")
        
        if time <= 10:
            value_label.setStyleSheet("""
                color: #e74c3c;
                font-size: 20px;
                font-weight: bold;
            """)
        elif time <= 20:
            value_label.setStyleSheet("""
                color: #f39c12;
                font-size: 20px;
                font-weight: bold;
            """)
        else:
            value_label.setStyleSheet("""
                color: white;
                font-size: 20px;
                font-weight: bold;
            """)
        
        self.time_changed.emit(time)
    
    def set_level(self, level: int):
        self._level = level
        self.level_label.setText(str(level))
        self.level_changed.emit(level)
    
    def set_high_score(self, high_score: int):
        self._high_score = high_score
        self.high_label.setText(str(high_score))
    
    def reset(self):
        self.set_score(0)
        self.set_combo(0)
        self.set_time(60)
        self.set_level(1)

class ControlWidget(QFrame):
    start_game = pyqtSignal()
    pause_game = pyqtSignal()
    resume_game = pyqtSignal()
    restart_game = pyqtSignal()
    show_records = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_playing = False
        self._is_paused = False
        
        self.setMinimumHeight(70)
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(15)
        
        layout.addItem(QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        self.start_btn = self._create_button("▶ 开始", "#27ae60", "#2ecc71")
        self.start_btn.clicked.connect(self._on_start_clicked)
        layout.addWidget(self.start_btn)
        
        self.pause_btn = self._create_button("⏸ 暂停", "#f39c12", "#e67e22")
        self.pause_btn.clicked.connect(self._on_pause_clicked)
        self.pause_btn.setEnabled(False)
        layout.addWidget(self.pause_btn)
        
        self.restart_btn = self._create_button("🔄 重新开始", "#3498db", "#2980b9")
        self.restart_btn.clicked.connect(self._on_restart_clicked)
        layout.addWidget(self.restart_btn)
        
        self.records_btn = self._create_button("📊 历史记录", "#9b59b6", "#8e44ad")
        self.records_btn.clicked.connect(self.show_records.emit)
        layout.addWidget(self.records_btn)
        
        layout.addItem(QSpacerItem(20, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        
        self.setStyleSheet("""
            ControlWidget {
                background-color: rgba(44, 62, 80, 0.9);
                border-radius: 15px;
            }
        """)
    
    def _create_button(self, text: str, color: str, hover_color: str) -> QPushButton:
        btn = QPushButton(text)
        btn.setFixedSize(130, 45)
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
            QPushButton:disabled {{
                background-color: #7f8c8d;
                color: #bdc3c7;
            }}
        """)
        return btn
    
    def _on_start_clicked(self):
        if not self._is_playing:
            self._is_playing = True
            self._is_paused = False
            self.start_btn.setText("▶ 游戏中")
            self.start_btn.setEnabled(False)
            self.pause_btn.setEnabled(True)
            self.start_game.emit()
        elif self._is_paused:
            self._on_pause_clicked()
    
    def _on_pause_clicked(self):
        if self._is_paused:
            self._is_paused = False
            self.pause_btn.setText("⏸ 暂停")
            self.resume_game.emit()
        else:
            self._is_paused = True
            self.pause_btn.setText("▶ 继续")
            self.pause_game.emit()
    
    def _on_restart_clicked(self):
        self._is_playing = False
        self._is_paused = False
        self.start_btn.setText("▶ 开始")
        self.start_btn.setEnabled(True)
        self.pause_btn.setText("⏸ 暂停")
        self.pause_btn.setEnabled(False)
        self.restart_game.emit()
    
    def reset(self):
        self._is_playing = False
        self._is_paused = False
        self.start_btn.setText("▶ 开始")
        self.start_btn.setEnabled(True)
        self.pause_btn.setText("⏸ 暂停")
        self.pause_btn.setEnabled(False)
    
    def set_game_over(self):
        self._is_playing = False
        self._is_paused = False
        self.start_btn.setText("▶ 开始")
        self.start_btn.setEnabled(True)
        self.pause_btn.setEnabled(False)

class GameView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._package_id_counter = 0
        self._packages: Dict[int, Package] = {}
        self._package_widgets: Dict[int, PackageWidget] = {}
        self._sorting_slots: List[SortingSlotWidget] = []
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        self.status_bar = StatusBarWidget()
        layout.addWidget(self.status_bar)
        
        self.conveyor = ConveyorWidget()
        layout.addWidget(self.conveyor)
        
        self.slots_container = QFrame()
        self.slots_layout = QHBoxLayout(self.slots_container)
        self.slots_layout.setContentsMargins(10, 10, 10, 10)
        self.slots_layout.setSpacing(15)
        self.slots_layout.setAlignment(Qt.AlignCenter)
        
        self.slots_container.setStyleSheet("""
            QFrame {
                background-color: rgba(44, 62, 80, 0.85);
                border-radius: 15px;
            }
        """)
        
        shadow = QGraphicsDropShadowEffect(self.slots_container)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 3)
        self.slots_container.setGraphicsEffect(shadow)
        
        layout.addWidget(self.slots_container)
        
        self.control_bar = ControlWidget()
        layout.addWidget(self.control_bar)
        
        self.setStyleSheet("""
            GameView {
                background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #2c3e50, stop:1 #1a252f);
            }
        """)
    
    def setup_sorting_slots(self, criteria: List[str]):
        for slot in self._sorting_slots:
            slot.hide()
            self.slots_layout.removeWidget(slot)
            slot.deleteLater()
        self._sorting_slots.clear()
        
        slot_id = 0
        
        if "color" in criteria:
            for color_type in list(ColorType)[:3]:
                slot = SortingSlot(
                    id=slot_id,
                    color_type=color_type,
                    slot_type="color"
                )
                widget = SortingSlotWidget(slot)
                self._sorting_slots.append(widget)
                self.slots_layout.addWidget(widget)
                slot_id += 1
        
        if "weight" in criteria:
            for weight_type in WeightType:
                slot = SortingSlot(
                    id=slot_id,
                    weight_type=weight_type,
                    slot_type="weight"
                )
                widget = SortingSlotWidget(slot)
                self._sorting_slots.append(widget)
                self.slots_layout.addWidget(widget)
                slot_id += 1
        
        if "destination" in criteria:
            for dest_type in DestinationType:
                slot = SortingSlot(
                    id=slot_id,
                    destination_type=dest_type,
                    slot_type="destination"
                )
                widget = SortingSlotWidget(slot)
                self._sorting_slots.append(widget)
                self.slots_layout.addWidget(widget)
                slot_id += 1
    
    def create_package(self, criteria: List[str]) -> Package:
        self._package_id_counter += 1
        
        color_type = random.choice(list(ColorType))
        weight_type = random.choice(list(WeightType))
        dest_type = random.choice(list(DestinationType))
        
        weight_config = WEIGHT_CONFIG[weight_type]
        weight = random.randint(weight_config["weight_range"][0], weight_config["weight_range"][1])
        
        package = Package(
            id=self._package_id_counter,
            color_type=color_type,
            weight_type=weight_type,
            destination_type=dest_type,
            weight=weight
        )
        
        self._packages[package.id] = package
        return package
    
    def add_package_to_conveyor(self, package: Package) -> PackageWidget:
        widget = PackageWidget(package)
        self._package_widgets[package.id] = widget
        self.conveyor.add_package(widget)
        return widget
    
    def remove_package(self, package_id: int):
        if package_id in self._packages:
            del self._packages[package_id]
        if package_id in self._package_widgets:
            self.conveyor.remove_package(package_id)
            del self._package_widgets[package_id]
    
    def get_package(self, package_id: int) -> Optional[Package]:
        return self._packages.get(package_id)
    
    def clear_all_packages(self):
        self.conveyor.clear_packages()
        self._packages.clear()
        self._package_widgets.clear()
        self._package_id_counter = 0
    
    def reset_slots(self):
        for slot in self._sorting_slots:
            slot.reset()
    
    def start_conveyor_animation(self):
        self.conveyor.start_animation()
    
    def stop_conveyor_animation(self):
        self.conveyor.stop_animation()
    
    def get_package_count(self) -> int:
        return self.conveyor.get_package_count()
    
    def connect_game_controller(self, controller):
        for slot_widget in self._sorting_slots:
            slot_widget.set_game_controller(controller)
            slot_widget.package_accepted.connect(controller.on_package_accepted)
            slot_widget.package_rejected.connect(controller.on_package_rejected)

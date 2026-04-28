from PyQt5.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
                             QFrame, QGraphicsDropShadowEffect, QSizePolicy,
                             QApplication)
from PyQt5.QtCore import Qt, QPoint, QMimeData, QTimer, pyqtSignal, QSize
from PyQt5.QtGui import (QPainter, QColor, QPen, QBrush, QDrag, 
                         QPixmap, QLinearGradient, QFont, QFontMetrics,
                         QCursor)
from game_model import Package, COLOR_CONFIG, WEIGHT_CONFIG, DESTINATION_CONFIG

class PackageWidget(QFrame):
    package_dropped = pyqtSignal(int, QPoint)
    
    def __init__(self, package: Package, parent=None):
        super().__init__(parent)
        self.package = package
        self._drag_start_position = None
        self._is_hovered = False
        
        self.setFixedSize(100, 120)
        self.setCursor(Qt.OpenHandCursor)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self._setup_ui()
        self._setup_shadow()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)
        
        self.color_indicator = QFrame()
        self.color_indicator.setFixedHeight(8)
        self.color_indicator.setStyleSheet(f"""
            background-color: {self.package.get_color().name()};
            border-radius: 4px;
        """)
        layout.addWidget(self.color_indicator)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        self.weight_label = QLabel()
        self.weight_label.setAlignment(Qt.AlignCenter)
        self.weight_label.setFont(QFont("Arial", 16, QFont.Bold))
        weight_icon = WEIGHT_CONFIG[self.package.weight_type]["icon"]
        self.weight_label.setText(f"{weight_icon} {self.package.weight}kg")
        self.weight_label.setStyleSheet("color: #2c3e50;")
        info_layout.addWidget(self.weight_label)
        
        self.dest_label = QLabel()
        self.dest_label.setAlignment(Qt.AlignCenter)
        dest_color = self.package.get_destination_color()
        self.dest_label.setStyleSheet(f"""
            background-color: {dest_color.name()};
            color: white;
            border-radius: 8px;
            padding: 4px;
            font-weight: bold;
            font-size: 14px;
        """)
        self.dest_label.setText(f"→ {self.package.get_destination_abbrev()}")
        info_layout.addWidget(self.dest_label)
        
        self.color_name_label = QLabel()
        self.color_name_label.setAlignment(Qt.AlignCenter)
        self.color_name_label.setStyleSheet(f"""
            color: {self.package.get_border_color().name()};
            font-size: 11px;
            font-weight: bold;
        """)
        self.color_name_label.setText(self.package.get_color_name())
        info_layout.addWidget(self.color_name_label)
        
        layout.addLayout(info_layout)
    
    def _setup_shadow(self):
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(3, 3)
        self.setGraphicsEffect(shadow)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        base_color = self.package.get_color()
        if self._is_hovered:
            base_color = base_color.lighter(115)
        
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, base_color.lighter(120))
        gradient.setColorAt(0.3, base_color)
        gradient.setColorAt(1, base_color.darker(110))
        
        painter.setBrush(QBrush(gradient))
        
        border_color = self.package.get_border_color()
        if self._is_hovered:
            border_color = border_color.lighter(110)
        painter.setPen(QPen(border_color, 2))
        
        radius = 10
        painter.drawRoundedRect(1, 1, self.width() - 2, self.height() - 2, radius, radius)
        
        super().paintEvent(event)
    
    def enterEvent(self, event):
        self._is_hovered = True
        self.setCursor(Qt.OpenHandCursor)
        self.update()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self._is_hovered = False
        self.update()
        super().leaveEvent(event)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_start_position = event.pos()
            self.setCursor(Qt.ClosedHandCursor)
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            if self._drag_start_position:
                distance = (event.pos() - self._drag_start_position).manhattanLength()
                if distance >= QApplication.startDragDistance():
                    self._start_drag()
        super().mouseMoveEvent(event)
    
    def _start_drag(self):
        drag = QDrag(self)
        mime_data = QMimeData()
        mime_data.setText(str(self.package.id))
        mime_data.setProperty("package_id", self.package.id)
        drag.setMimeData(mime_data)
        
        pixmap = QPixmap(self.size())
        self.render(pixmap)
        drag.setPixmap(pixmap)
        drag.setHotSpot(self._drag_start_position)
        
        self.hide()
        result = drag.exec_(Qt.MoveAction | Qt.CopyAction)
        self.setCursor(Qt.OpenHandCursor)
        
        if result != Qt.MoveAction:
            self.show()
    
    def mouseReleaseEvent(self, event):
        self.setCursor(Qt.OpenHandCursor)
        super().mouseReleaseEvent(event)

class ConveyorWidget(QFrame):
    package_spawned = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._packages = {}
        self._animation_timer = QTimer(self)
        self._animation_timer.timeout.connect(self._update_animation)
        self._offset = 0
        self._is_animating = False
        
        self.setMinimumHeight(150)
        self.setAcceptDrops(True)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(15)
        layout.setAlignment(Qt.AlignCenter)
        
        self.setLayout(layout)
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 30))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        bg_gradient = QLinearGradient(0, 0, 0, self.height())
        bg_gradient.setColorAt(0, QColor(52, 73, 94))
        bg_gradient.setColorAt(1, QColor(44, 62, 80))
        
        painter.setBrush(QBrush(bg_gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)
        
        painter.setBrush(QBrush(QColor(236, 240, 241)))
        painter.drawRoundedRect(15, 20, self.width() - 30, self.height() - 40, 8, 8)
        
        if self._is_animating:
            painter.setPen(QPen(QColor(189, 195, 199), 2))
            for i in range(-1, 10):
                x = self._offset + (i * 40)
                if 15 <= x <= self.width() - 15:
                    painter.drawLine(x, 30, x, self.height() - 30)
        
        super().paintEvent(event)
    
    def _update_animation(self):
        self._offset = (self._offset + 2) % 40
        self.update()
    
    def start_animation(self):
        self._is_animating = True
        self._animation_timer.start(50)
    
    def stop_animation(self):
        self._is_animating = False
        self._animation_timer.stop()
        self.update()
    
    def add_package(self, package_widget: PackageWidget):
        self._packages[package_widget.package.id] = package_widget
        self.layout().addWidget(package_widget)
        package_widget.show()
    
    def remove_package(self, package_id: int):
        if package_id in self._packages:
            widget = self._packages.pop(package_id)
            widget.hide()
            self.layout().removeWidget(widget)
            widget.deleteLater()
    
    def clear_packages(self):
        for widget in self._packages.values():
            widget.hide()
            self.layout().removeWidget(widget)
            widget.deleteLater()
        self._packages.clear()
    
    def get_package_count(self) -> int:
        return len(self._packages)
    
    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()
    
    def dropEvent(self, event):
        package_id = int(event.mimeData().text())
        self.package_dropped.emit(package_id, event.pos())
        event.acceptProposedAction()

class SortingSlotWidget(QFrame):
    package_accepted = pyqtSignal(int, int)
    package_rejected = pyqtSignal(int, int)
    
    def __init__(self, slot, parent=None):
        super().__init__(parent)
        self.slot = slot
        self._is_hovered = False
        self._accept_count = 0
        
        self.setFixedSize(140, 180)
        self.setAcceptDrops(True)
        
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)
        
        slot_color = self.slot.get_color()
        
        self.header = QFrame()
        self.header.setFixedHeight(40)
        self.header.setStyleSheet(f"""
            background-color: {slot_color.name()};
            border-radius: 8px;
        """)
        
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(10, 5, 10, 5)
        
        self.icon_label = QLabel()
        self.icon_label.setStyleSheet("font-size: 20px;")
        self.icon_label.setText(self._get_slot_icon())
        header_layout.addWidget(self.icon_label)
        
        self.name_label = QLabel()
        self.name_label.setAlignment(Qt.AlignCenter)
        self.name_label.setStyleSheet("""
            color: white;
            font-weight: bold;
            font-size: 12px;
        """)
        self.name_label.setText(self.slot.get_display_text())
        header_layout.addWidget(self.name_label, 1)
        
        layout.addWidget(self.header)
        
        self.drop_area = QFrame()
        self.drop_area.setStyleSheet("""
            background-color: rgba(255, 255, 255, 0.1);
            border: 2px dashed rgba(255, 255, 255, 0.4);
            border-radius: 8px;
        """)
        
        drop_layout = QVBoxLayout(self.drop_area)
        
        self.hint_label = QLabel()
        self.hint_label.setAlignment(Qt.AlignCenter)
        self.hint_label.setStyleSheet("""
            color: rgba(255, 255, 255, 0.6);
            font-size: 24px;
        """)
        self.hint_label.setText("🗂️")
        drop_layout.addWidget(self.hint_label)
        
        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            color: rgba(255, 255, 255, 0.5);
            font-size: 11px;
        """)
        self.status_label.setText("拖放到这里")
        drop_layout.addWidget(self.status_label)
        
        layout.addWidget(self.drop_area, 1)
        
        self.count_label = QLabel()
        self.count_label.setAlignment(Qt.AlignCenter)
        self.count_label.setStyleSheet("""
            color: rgba(255, 255, 255, 0.7);
            font-size: 11px;
        """)
        self.count_label.setText("已分拣: 0")
        layout.addWidget(self.count_label)
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(3, 3)
        self.setGraphicsEffect(shadow)
    
    def _get_slot_icon(self) -> str:
        if self.slot.slot_type == "color":
            return "🎨"
        elif self.slot.slot_type == "weight":
            return "⚖️"
        elif self.slot.slot_type == "destination":
            return "📍"
        return "📦"
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        slot_color = self.slot.get_color()
        
        if self._is_hovered:
            base_color = slot_color.lighter(130)
        else:
            base_color = slot_color.darker(120)
        
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, base_color.lighter(110))
        gradient.setColorAt(1, base_color.darker(110))
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)
        
        if self._is_hovered:
            painter.setPen(QPen(QColor(255, 255, 255, 80), 3, Qt.DashLine))
            painter.drawRoundedRect(5, 5, self.width() - 10, self.height() - 10, 8, 8)
        
        super().paintEvent(event)
    
    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()
            self._is_hovered = True
            self.update()
    
    def dragLeaveEvent(self, event):
        self._is_hovered = False
        self.update()
        super().dragLeaveEvent(event)
    
    def dropEvent(self, event):
        package_id = int(event.mimeData().text())
        self._is_hovered = False
        self.update()
        
        if hasattr(self, '_game_controller'):
            from game_model import Package
            package = self._game_controller.get_package(package_id)
            if package and self.slot.matches(package):
                self._accept_count += 1
                self.count_label.setText(f"已分拣: {self._accept_count}")
                self._show_success_animation()
                self.package_accepted.emit(package_id, self.slot.id)
                event.acceptProposedAction()
                return
        
        self._show_fail_animation()
        self.package_rejected.emit(package_id, self.slot.id)
        event.ignore()
    
    def _show_success_animation(self):
        self.status_label.setText("✓ 正确!")
        self.status_label.setStyleSheet("""
            color: #2ecc71;
            font-size: 14px;
            font-weight: bold;
        """)
        
        QTimer.singleShot(1000, self._reset_status_label)
    
    def _show_fail_animation(self):
        self.status_label.setText("✗ 错误!")
        self.status_label.setStyleSheet("""
            color: #e74c3c;
            font-size: 14px;
            font-weight: bold;
        """)
        
        QTimer.singleShot(1000, self._reset_status_label)
    
    def _reset_status_label(self):
        self.status_label.setText("拖放到这里")
        self.status_label.setStyleSheet("""
            color: rgba(255, 255, 255, 0.5);
            font-size: 11px;
        """)
    
    def reset(self):
        self._accept_count = 0
        self.count_label.setText("已分拣: 0")
        self._reset_status_label()
    
    def set_game_controller(self, controller):
        self._game_controller = controller

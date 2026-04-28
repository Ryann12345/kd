from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List, Dict, Optional
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor

class ColorType(Enum):
    RED = auto()
    BLUE = auto()
    GREEN = auto()
    YELLOW = auto()
    PURPLE = auto()

class WeightType(Enum):
    LIGHT = auto()
    MEDIUM = auto()
    HEAVY = auto()

class DestinationType(Enum):
    NORTH = auto()
    SOUTH = auto()
    EAST = auto()
    WEST = auto()

COLOR_CONFIG = {
    ColorType.RED: {
        "color": QColor(255, 107, 107),
        "name": "红色",
        "border": QColor(200, 50, 50)
    },
    ColorType.BLUE: {
        "color": QColor(72, 219, 251),
        "name": "蓝色",
        "border": QColor(30, 150, 180)
    },
    ColorType.GREEN: {
        "color": QColor(85, 239, 196),
        "name": "绿色",
        "border": QColor(30, 180, 140)
    },
    ColorType.YELLOW: {
        "color": QColor(255, 234, 167),
        "name": "黄色",
        "border": QColor(200, 170, 100)
    },
    ColorType.PURPLE: {
        "color": QColor(162, 155, 254),
        "name": "紫色",
        "border": QColor(100, 90, 180)
    }
}

WEIGHT_CONFIG = {
    WeightType.LIGHT: {
        "name": "轻",
        "weight_range": (1, 5),
        "icon": "🪶"
    },
    WeightType.MEDIUM: {
        "name": "中",
        "weight_range": (6, 15),
        "icon": "📦"
    },
    WeightType.HEAVY: {
        "name": "重",
        "weight_range": (16, 30),
        "icon": "🏋️"
    }
}

DESTINATION_CONFIG = {
    DestinationType.NORTH: {
        "name": "北方",
        "abbrev": "北",
        "color": QColor(116, 185, 255)
    },
    DestinationType.SOUTH: {
        "name": "南方",
        "abbrev": "南",
        "color": QColor(253, 150, 68)
    },
    DestinationType.EAST: {
        "name": "东方",
        "abbrev": "东",
        "color": QColor(0, 210, 211)
    },
    DestinationType.WEST: {
        "name": "西方",
        "abbrev": "西",
        "color": QColor(255, 118, 117)
    }
}

@dataclass
class Package:
    id: int
    color_type: ColorType
    weight_type: WeightType
    destination_type: DestinationType
    weight: int
    is_dragging: bool = False
    position: tuple = field(default_factory=lambda: (0, 0))
    
    def get_color(self) -> QColor:
        return COLOR_CONFIG[self.color_type]["color"]
    
    def get_border_color(self) -> QColor:
        return COLOR_CONFIG[self.color_type]["border"]
    
    def get_color_name(self) -> str:
        return COLOR_CONFIG[self.color_type]["name"]
    
    def get_weight_icon(self) -> str:
        return WEIGHT_CONFIG[self.weight_type]["icon"]
    
    def get_destination_abbrev(self) -> str:
        return DESTINATION_CONFIG[self.destination_type]["abbrev"]
    
    def get_destination_color(self) -> QColor:
        return DESTINATION_CONFIG[self.destination_type]["color"]

@dataclass
class SortingSlot:
    id: int
    color_type: Optional[ColorType] = None
    weight_type: Optional[WeightType] = None
    destination_type: Optional[DestinationType] = None
    slot_type: str = "color"
    
    def matches(self, package: Package) -> bool:
        if self.slot_type == "color":
            return package.color_type == self.color_type
        elif self.slot_type == "weight":
            return package.weight_type == self.weight_type
        elif self.slot_type == "destination":
            return package.destination_type == self.destination_type
        return False
    
    def get_display_text(self) -> str:
        if self.slot_type == "color" and self.color_type:
            return f"{COLOR_CONFIG[self.color_type]['name']}包裹"
        elif self.slot_type == "weight" and self.weight_type:
            return f"{WEIGHT_CONFIG[self.weight_type]['name']}型包裹"
        elif self.slot_type == "destination" and self.destination_type:
            return f"{DESTINATION_CONFIG[self.destination_type]['name']}地区"
        return "未知"
    
    def get_color(self) -> QColor:
        if self.slot_type == "color" and self.color_type:
            return COLOR_CONFIG[self.color_type]["color"]
        elif self.slot_type == "destination" and self.destination_type:
            return DESTINATION_CONFIG[self.destination_type]["color"]
        return QColor(100, 100, 100)

@dataclass
class GameState:
    score: int = 0
    combo: int = 0
    max_combo: int = 0
    level: int = 1
    time_remaining: int = 60
    is_playing: bool = False
    is_paused: bool = False
    packages_sorted: int = 0
    errors: int = 0
    high_score: int = 0
    
    def reset(self):
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.level = 1
        self.time_remaining = 60
        self.is_playing = False
        self.is_paused = False
        self.packages_sorted = 0
        self.errors = 0
    
    def add_combo(self):
        self.combo += 1
        if self.combo > self.max_combo:
            self.max_combo = self.combo
    
    def reset_combo(self):
        self.combo = 0
    
    def calculate_score(self, base_score: int) -> int:
        combo_multiplier = 1 + (self.combo * 0.1)
        level_multiplier = 1 + ((self.level - 1) * 0.2)
        return int(base_score * combo_multiplier * level_multiplier)
    
    def check_level_up(self) -> bool:
        level_thresholds = [10, 25, 45, 70, 100, 135, 175, 220, 270, 325]
        if self.packages_sorted >= level_thresholds[self.level - 1] if self.level <= len(level_thresholds) else False:
            if self.level < 10:
                self.level += 1
                return True
        return False

class LevelConfig:
    LEVELS = {
        1: {
            "package_spawn_rate": 3000,
            "max_packages": 4,
            "criteria": ["color"],
            "time_bonus": 0,
            "description": "初级：按颜色分拣"
        },
        2: {
            "package_spawn_rate": 2700,
            "max_packages": 5,
            "criteria": ["color"],
            "time_bonus": 0,
            "description": "初级：按颜色分拣（加快速度）"
        },
        3: {
            "package_spawn_rate": 2500,
            "max_packages": 5,
            "criteria": ["color", "weight"],
            "time_bonus": 5,
            "description": "中级：增加重量分拣"
        },
        4: {
            "package_spawn_rate": 2200,
            "max_packages": 6,
            "criteria": ["color", "weight"],
            "time_bonus": 0,
            "description": "中级：速度提升"
        },
        5: {
            "package_spawn_rate": 2000,
            "max_packages": 6,
            "criteria": ["color", "weight", "destination"],
            "time_bonus": 10,
            "description": "高级：增加目的地分拣"
        },
        6: {
            "package_spawn_rate": 1800,
            "max_packages": 7,
            "criteria": ["color", "weight", "destination"],
            "time_bonus": 0,
            "description": "高级：速度提升"
        },
        7: {
            "package_spawn_rate": 1600,
            "max_packages": 7,
            "criteria": ["color", "weight", "destination"],
            "time_bonus": 0,
            "description": "专家级：极快速度"
        },
        8: {
            "package_spawn_rate": 1400,
            "max_packages": 8,
            "criteria": ["color", "weight", "destination"],
            "time_bonus": 0,
            "description": "专家级：更多包裹"
        },
        9: {
            "package_spawn_rate": 1200,
            "max_packages": 8,
            "criteria": ["color", "weight", "destination"],
            "time_bonus": 0,
            "description": "大师级：极限挑战"
        },
        10: {
            "package_spawn_rate": 1000,
            "max_packages": 9,
            "criteria": ["color", "weight", "destination"],
            "time_bonus": 0,
            "description": "大师级：终极考验"
        }
    }
    
    @classmethod
    def get_config(cls, level: int) -> dict:
        return cls.LEVELS.get(min(level, 10), cls.LEVELS[10])

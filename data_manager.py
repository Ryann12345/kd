import os
import json
from dataclasses import dataclass, asdict
from typing import List, Optional
from datetime import datetime

@dataclass
class GameRecord:
    score: int
    level: int
    max_combo: int
    packages_sorted: int
    errors: int
    date: str
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            score=data.get('score', 0),
            level=data.get('level', 1),
            max_combo=data.get('max_combo', 0),
            packages_sorted=data.get('packages_sorted', 0),
            errors=data.get('errors', 0),
            date=data.get('date', '')
        )

class DataManager:
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if DataManager._initialized:
            return
            
        self.app_data_dir = self._get_app_data_dir()
        self.settings_file = os.path.join(self.app_data_dir, "settings.json")
        self.records_file = os.path.join(self.app_data_dir, "records.json")
        self.high_score = 0
        self.game_records: List[GameRecord] = []
        
        self._load_data()
        DataManager._initialized = True
    
    def _get_app_data_dir(self) -> str:
        if os.name == 'nt':
            app_data = os.environ.get('LOCALAPPDATA', os.path.expanduser('~'))
            dir_path = os.path.join(app_data, 'ExpressSortMaster')
        else:
            dir_path = os.path.join(os.path.expanduser('~'), '.express_sort_master')
        
        if not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)
        
        return dir_path
    
    def _load_data(self):
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    self.high_score = settings.get('high_score', 0)
            except (json.JSONDecodeError, IOError):
                self.high_score = 0
        
        if os.path.exists(self.records_file):
            try:
                with open(self.records_file, 'r', encoding='utf-8') as f:
                    records_data = json.load(f)
                    self.game_records = [GameRecord.from_dict(r) for r in records_data]
                    self.game_records.sort(key=lambda x: x.score, reverse=True)
                    self.game_records = self.game_records[:20]
            except (json.JSONDecodeError, IOError):
                self.game_records = []
    
    def _save_settings(self):
        try:
            settings = {
                'high_score': self.high_score,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
        except IOError:
            pass
    
    def _save_records(self):
        try:
            records_data = [asdict(r) for r in self.game_records]
            with open(self.records_file, 'w', encoding='utf-8') as f:
                json.dump(records_data, f, ensure_ascii=False, indent=2)
        except IOError:
            pass
    
    def get_high_score(self) -> int:
        return self.high_score
    
    def update_high_score(self, score: int) -> bool:
        if score > self.high_score:
            self.high_score = score
            self._save_settings()
            return True
        return False
    
    def add_game_record(self, score: int, level: int, max_combo: int, 
                        packages_sorted: int, errors: int) -> GameRecord:
        record = GameRecord(
            score=score,
            level=level,
            max_combo=max_combo,
            packages_sorted=packages_sorted,
            errors=errors,
            date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )
        
        self.game_records.append(record)
        self.game_records.sort(key=lambda x: x.score, reverse=True)
        self.game_records = self.game_records[:20]
        
        self._save_records()
        self.update_high_score(score)
        
        return record
    
    def get_top_records(self, count: int = 10) -> List[GameRecord]:
        return self.game_records[:count]
    
    def clear_all_data(self):
        self.high_score = 0
        self.game_records = []
        self._save_settings()
        self._save_records()
    
    def get_statistics(self) -> dict:
        if not self.game_records:
            return {
                'total_games': 0,
                'total_score': 0,
                'average_score': 0,
                'best_score': self.high_score,
                'best_level': 0,
                'best_combo': 0
            }
        
        total_score = sum(r.score for r in self.game_records)
        best_level = max(r.level for r in self.game_records)
        best_combo = max(r.max_combo for r in self.game_records)
        
        return {
            'total_games': len(self.game_records),
            'total_score': total_score,
            'average_score': round(total_score / len(self.game_records), 1),
            'best_score': self.high_score,
            'best_level': best_level,
            'best_combo': best_combo
        }

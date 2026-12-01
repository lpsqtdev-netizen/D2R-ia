from dataclasses import dataclass
from pathlib import Path

@dataclass
class Config:
    monitor_index: int = 1
    capture_fps: int = 5
    preview_scale: float = 0.75
    learning_sample_seconds: float = 1.0
    mouse_move_sample_seconds: float = 0.10
    database_path: Path = Path("data/observations.sqlite3")
    samples_dir: Path = Path("data/samples")
    target_process_names: tuple = ("d2r.exe",)
    target_title_fragments: tuple = ("diablo ii",)

CONFIG = Config()

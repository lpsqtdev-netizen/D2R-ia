from dataclasses import dataclass
from pathlib import Path

@dataclass
class Config:
    monitor_index: int = 1
    capture_fps: int = 10
    preview_scale: float = 0.75
    learning_sample_seconds: float = 0.25
    mouse_move_sample_seconds: float = 0.05
    database_path: Path = Path("data/observations.sqlite3")
    samples_dir: Path = Path("data/samples")
    target_process_names: tuple = ("d2r.exe",)
    target_title_fragments: tuple = ("diablo ii",)

CONFIG = Config()

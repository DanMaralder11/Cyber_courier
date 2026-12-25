import json
from pathlib import Path
from constants import SAVE_FILE_PATH


def load_high_score() -> int:
    """Загружает рекорд из JSON. Создаёт/перезаписывает файл при ошибке (ERR-04, ERR-05)."""
    path = Path(SAVE_FILE_PATH)

    if not path.exists():
        save_high_score(0)
        return 0

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        score = data.get("high_score", 0)
        if not isinstance(score, int) or score < 0:
            raise ValueError("Некорректное значение high_score")
        return score
    except (json.JSONDecodeError, OSError, AttributeError, ValueError):
        save_high_score(0)
        return 0


def save_high_score(score: int) -> None:
    """Сохраняет новый рекорд в JSON (REQ-11)."""
    path = Path(SAVE_FILE_PATH)
    data = {"high_score": int(score)}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=4), encoding="utf-8")

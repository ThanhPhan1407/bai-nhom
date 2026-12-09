import json
import os
from datetime import datetime
from typing import Any, Dict, List


def xep_loai_nguong_thua(level_stopped: int) -> Tuple[str, str]:
    """
    Xét ngưỡng độ khó tại cấp độ người chơi bị thua để gán danh hiệu & nhóm độ khó.
    """
    if level_stopped <= 2:
        return "Dễ (Cấp 1–2)", "Tân binh Ca-rô"
    if level_stopped <= 5:
        return "Trung bình (Cấp 3–5)", "Kỳ thủ Tập sự"
    if level_stopped <= 9:
        return "Khó (Cấp 6–9)", "Cao thủ Chiến thuật"
    return "Vô hạn (Cấp 10+)", "Huyền thoại Bất bại"


class PlayerRecord:
    """Đối tượng đại diện cho một lượt kỷ lục của người chơi khi kết thúc chuỗi leo cấp."""

    def __init__(
        self,
        player_name: str,
        max_level_reached: int,
        wins: int,
        draws: int,
        difficulty_tier: str,
        rank_title: str,
        total_score: int,
        played_at: str = "",
    ) -> None:
        self.player_name = player_name
        self.max_level_reached = max_level_reached
        self.wins = wins
        self.draws = draws
        self.difficulty_tier = difficulty_tier
        self.rank_title = rank_title
        self.total_score = total_score
        self.played_at = played_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @classmethod
    def from_run_result(
        cls,
        player_name: str,
        level_lost: int,
        wins: int,
        draws: int,
    ) -> "PlayerRecord":
        """Factory method: tính điểm & xét ngưỡng độ khó ngay khi người chơi thua ở `level_lost`."""
        tier, title = xep_loai_nguong_thua(level_lost)
        # Công thức tính điểm tích lũy theo độ khó vượt qua
        total_score = wins * 100 + draws * 30 + (level_lost - 1) * 50
        return cls(
            player_name=player_name,
            max_level_reached=level_lost,
            wins=wins,
            draws=draws,
            difficulty_tier=tier,
            rank_title=title,
            total_score=total_score,
        )

    def to_dict(self) -> Dict[str, Any]:
        """Chuyển đổi đối tượng sang dictionary để lưu JSON."""
        return {
            "player_name": self.player_name,
            "max_level_reached": self.max_level_reached,
            "wins": self.wins,
            "draws": self.draws,
            "difficulty_tier": self.difficulty_tier,
            "rank_title": self.rank_title,
            "total_score": self.total_score,
            "played_at": self.played_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PlayerRecord":
        """Khôi phục đối tượng `PlayerRecord` từ dữ liệu JSON."""
        return cls(
            player_name=str(data.get("player_name", "Ẩn danh")),
            max_level_reached=int(data.get("max_level_reached", 1)),
            wins=int(data.get("wins", 0)),
            draws=int(data.get("draws", 0)),
            difficulty_tier=str(data.get("difficulty_tier", "Dễ (Cấp 1–2)")),
            rank_title=str(data.get("rank_title", "Tân binh Ca-rô")),
            total_score=int(data.get("total_score", 0)),
            played_at=str(data.get("played_at", "")),
        )


class ScoreboardManager:
    """Lớp quản lý đọc/ghi, cập nhật kỷ lục cao nhất và hiển thị bảng điểm."""

    def __init__(self, filepath: str = "data/leaderboard.json") -> None:
        self.filepath = filepath
        self.records: List[PlayerRecord] = self._load()

    def _load(self) -> List[PlayerRecord]:
        if not os.path.exists(self.filepath):
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                raw_list = json.load(f)
                if not isinstance(raw_list, list):
                    return []
                return [PlayerRecord.from_dict(item) for item in raw_list]
        except (OSError, json.JSONDecodeError):
            return []

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump([r.to_dict() for r in self.records], f, ensure_ascii=False, indent=2)

    def add_or_update_record(self, new_record: PlayerRecord) -> bool:
        """
        Lưu thành tích người chơi. Nếu người chơi đã có trên bảng điểm,
        chỉ ghi đè khi đạt điểm số / cấp độ cao hơn kỷ lục cũ.
        Trả về True nếu lập kỷ lục mới.
        """
        for idx, existing in enumerate(self.records):
            if existing.player_name.lower() == new_record.player_name.lower():
                if (new_record.total_score, new_record.max_level_reached) > (
                    existing.total_score,
                    existing.max_level_reached,
                ):
                    self.records[idx] = new_record
                    self.save()
                    return True
                return False

        self.records.append(new_record)
        self.save()
        return True

    def display_leaderboard(self) -> None:
        """Hiển thị bảng xếp hạng sắp xếp theo điểm số & cấp độ giảm dần."""
        if not self.records:
            print("\nBảng điểm hiện chưa có dữ liệu nào!\n")
            return

        sorted_records = sorted(
            self.records,
            key=lambda r: (r.total_score, r.max_level_reached, r.wins),
            reverse=True,
        )

        print("\n" + "=" * 92)
        print(
            f"{'HẠNG':<5} | {'NGƯỜI CHƠI':<16} | {'CẤP DỪNG':<9} | "
            f"{'NGƯỠNG ĐỘ KHÓ':<21} | {'DANH HIỆU':<19} | {'ĐIỂM':<6}"
        )
        print("-" * 92)
        for rank, rec in enumerate(sorted_records, start=1):
            print(
                f"{rank:<5} | {rec.player_name:<16} | Cấp {rec.max_level_reached:<5} | "
                f"{rec.difficulty_tier:<21} | {rec.rank_title:<19} | {rec.total_score:<6}"
            )
        print("=" * 92 + "\n")
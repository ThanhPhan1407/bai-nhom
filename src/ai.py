import random
from typing import List, Optional, Tuple
from src.board import WINNING_LINES, kiem_tra_thang


def xac_dinh_tham_so_cap_do(level: int) -> Tuple[str, float, int]:
    """
    Quy đổi cấp độ từ 1 -> vô hạn thành:
    (tên_ngưỡng_độ_khó, tỉ_lệ_đánh_thông_minh, độ_sâu_minimax)
    - Cấp 1 - 2   : Dễ (ngẫu nhiên hoàn toàn -> chớm ưu tiên)
    - Cấp 3 - 5   : Trung bình (chiến thuật ưu tiên: thắng -> chặn -> giữa -> góc -> cạnh)
    - Cấp 6 - 9   : Khó (Minimax giới hạn độ sâu tăng dần)
    - Cấp 10 -> ∞ : Ác mộng / Vô hạn (Minimax toàn cục 100%, không thể bị đánh bại)
    """
    if level <= 2:
        smart_rate = 0.0 if level == 1 else 0.35
        return "Dễ", smart_rate, 1
    if level <= 5:
        smart_rate = 0.65 + (level - 3) * 0.12  # 0.65 -> 0.89
        return "Trung bình", min(smart_rate, 0.90), 2
    if level <= 9:
        smart_rate = 0.85 + (level - 6) * 0.04  # 0.85 -> 0.97
        depth = 3 + (level - 6)                 # 3 -> 6
        return "Khó", min(smart_rate, 0.98), depth
    return "Vô hạn (Bất bại)", 1.0, 9


def _tim_o_thang_ngay(board: List[str], mark: str) -> Optional[int]:
    """Tìm ô trống giúp `mark` hoàn thành bộ 3 ngay lập tức."""
    for a, b, c in WINNING_LINES:
        cells = [board[a], board[b], board[c]]
        if cells.count(mark) == 2 and cells.count(" ") == 1:
            for idx in (a, b, c):
                if board[idx] == " ":
                    return idx
    return None


def chon_nuoc_ngau_nhien(board: List[str]) -> int:
    """Chọn ngẫu nhiên một ô còn trống."""
    empty_cells = [i for i, cell in enumerate(board) if cell == " "]
    return random.choice(empty_cells)


def chon_nuoc_uu_tien(board: List[str], ai_mark: str) -> int:
    """Chiến thuật Trung bình: Thắng ngay -> Chặn -> Giữa -> Góc -> Cạnh."""
    opp_mark = "O" if ai_mark == "X" else "X"

    win_idx = _tim_o_thang_ngay(board, ai_mark)
    if win_idx is not None:
        return win_idx

    block_idx = _tim_o_thang_ngay(board, opp_mark)
    if block_idx is not None:
        return block_idx

    if board[4] == " ":
        return 4

    corners = [i for i in (0, 2, 6, 8) if board[i] == " "]
    if corners:
        return random.choice(corners)

    edges = [i for i in (1, 3, 5, 7) if board[i] == " "]
    return random.choice(edges)


def minimax(
    board: List[str],
    depth: int,
    max_depth: int,
    is_maximizing: bool,
    ai_mark: str,
    human_mark: str,
) -> int:
    """Thuật toán Minimax đệ quy có hỗ trợ giới hạn độ sâu `max_depth`."""
    winner, _ = kiem_tra_thang(board)
    if winner == ai_mark:
        return 10 - depth
    if winner == human_mark:
        return depth - 10
    if " " not in board or depth >= max_depth:
        return 0

    if is_maximizing:
        best = -100
        for i in range(9):
            if board[i] == " ":
                board[i] = ai_mark
                score = minimax(board, depth + 1, max_depth, False, ai_mark, human_mark)
                board[i] = " "
                best = max(best, score)
        return best
    else:
        best = 100
        for i in range(9):
            if board[i] == " ":
                board[i] = human_mark
                score = minimax(board, depth + 1, max_depth, True, ai_mark, human_mark)
                board[i] = " "
                best = min(best, score)
        return best


def chon_nuoc_minimax(board: List[str], ai_mark: str, max_depth: int = 9) -> int:
    """Chọn nước đi tối ưu theo thuật toán Minimax."""
    if all(cell == " " for cell in board):
        return random.choice([0, 2, 4, 6, 8])

    human_mark = "O" if ai_mark == "X" else "X"
    best_score = -100
    best_moves: List[int] = []

    for i in range(9):
        if board[i] == " ":
            board[i] = ai_mark
            score = minimax(board, 0, max_depth, False, ai_mark, human_mark)
            board[i] = " "
            if score > best_score:
                best_score = score
                best_moves = [i]
            elif score == best_score:
                best_moves.append(i)

    return random.choice(best_moves)


def chon_nuoc_theo_cap_do(board: List[str], ai_mark: str, level: int) -> int:
    """Chọn nước đi của máy tương ứng với bậc độ khó hiện tại (1 -> ∞)."""
    tier_name, smart_rate, max_depth = xac_dinh_tham_so_cap_do(level)

    # Nếu ngẫu nhiên vượt ngưỡng `smart_rate`, máy đi sai sót có chủ đích ở các cấp thấp
    if random.random() > smart_rate:
        return chon_nuoc_ngau_nhien(board)

    if tier_name == "Dễ":
        return chon_nuoc_ngau_nhien(board)
    if tier_name == "Trung bình":
        return chon_nuoc_uu_tien(board, ai_mark)
    return chon_nuoc_minimax(board, ai_mark, max_depth=max_depth)
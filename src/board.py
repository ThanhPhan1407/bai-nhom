from typing import List, Optional, Tuple

WINNING_LINES: List[Tuple[int, int, int]] = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # 3 hàng ngang
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # 3 cột dọc
    (0, 4, 8), (2, 4, 6),             # 2 đường chéo
]


def tao_ban_co_moi() -> List[str]:
    """Khởi tạo bàn cờ 3x3 trống gồm 9 phần tử."""
    return [" "] * 9


def ve_ban_co(board: List[str], show_guide: bool = True) -> None:
    """Vẽ bàn cờ có đường kẻ; kèm bảng đánh số ô 1-9 bên cạnh để dễ chọn."""
    print()
    if show_guide:
        print("  BÀN CỜ HIỆN TẠI          BẢNG SỐ Ô (1-9)")
        for row in range(3):
            i = row * 3
            left = f" {board[i]} | {board[i + 1]} | {board[i + 2]} "
            right = f" {i + 1} | {i + 2} | {i + 3} "
            print(f"{left}          {right}")
            if row < 2:
                print("---+---+---          ---+---+---")
    else:
        for row in range(3):
            i = row * 3
            print(f" {board[i]} | {board[i + 1]} | {board[i + 2]} ")
            if row < 2:
                print("---+---+---")
    print()


def kiem_tra_thang(board: List[str]) -> Tuple[Optional[str], Optional[Tuple[int, int, int]]]:
    """Duyệt danh sách 8 đường thắng; trả về (quân_thắng, bộ_3_chỉ_số)."""
    for line in WINNING_LINES:
        a, b, c = line
        if board[a] != " " and board[a] == board[b] == board[c]:
            return board[a], line
    return None, None


def kiem_tra_hoa(board: List[str]) -> bool:
    """Trả về True nếu bàn đã kín 9 ô và không có người thắng."""
    winner, _ = kiem_tra_thang(board)
    return winner is None and " " not in board


def nhap_nuoc_di_hop_le(board: List[str], player_name: str, mark: str) -> int:
    """Kiểm tra đầu vào chặt chẽ: không crash khi nhập chữ, ngoài 1-9 hoặc ô trùng."""
    while True:
        raw = input(f"{player_name} ({mark}), nhập số ô (1-9): ").strip()
        try:
            pos = int(raw)
        except ValueError:
            print("Lỗi: Vui lòng nhập số nguyên từ 1 đến 9!")
            continue

        if pos < 1 or pos > 9:
            print("Lỗi: Số ô phải nằm trong khoảng 1 đến 9!")
            continue

        idx = pos - 1
        if board[idx] != " ":
            print(f"Lỗi: Ô {pos} đã có quân '{board[idx]}'. Vui lòng chọn ô khác!")
            continue

        return idx
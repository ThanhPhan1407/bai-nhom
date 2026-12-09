from typing import List, Tuple
from src.ai import (
    chon_nuoc_minimax,
    chon_nuoc_ngau_nhien,
    chon_nuoc_theo_cap_do,
    xac_dinh_tham_so_cap_do,
)
from src.board import (
    kiem_tra_hoa,
    kiem_tra_thang,
    nhap_nuoc_di_hop_le,
    tao_ban_co_moi,
    ve_ban_co,
)
from src.models import PlayerRecord, ScoreboardManager


def xem_lai_van_dau(history: List[Tuple[int, str, str]]) -> None:
    if not history:
        print("Không có lịch sử nước đi để xem lại.")
        return

    print("\n--- BẮT ĐẦU XEM LẠI (REPLAY) ---")
    temp_board = tao_ban_co_moi()
    ve_ban_co(temp_board, show_guide=False)

    for step, (idx, mark, actor) in enumerate(history, start=1):
        input(f"Nhấn Enter để xem nước {step}: {actor} đánh '{mark}' vào ô {idx + 1}...")
        temp_board[idx] = mark
        ve_ban_co(temp_board, show_guide=False)
    print("--- KẾT THÚC XEM LẠI ---\n")


def choi_mot_van_pve(
    player_name: str,
    level: int,
    human_mark: str = "X",
    first_mark: str = "X",
) -> Tuple[str, List[Tuple[int, str, str]]]:
    board = tao_ban_co_moi()
    history: List[Tuple[int, str, str]] = []
    ai_mark = "O" if human_mark == "X" else "X"
    current_mark = first_mark
    tier_name, _, _ = xac_dinh_tham_so_cap_do(level)
    ai_label = f"Máy Cấp {level} [{tier_name}]"

    while True:
        ve_ban_co(board, show_guide=True)

        if current_mark == human_mark:
            if len(history) >= 2:
                raw = input(
                    f"{player_name} ({human_mark}), chọn ô (1-9) hoặc gõ 'u' để Undo: "
                ).strip().lower()
                if raw == "u":
                    for _ in range(2):
                        last_idx, _, _ = history.pop()
                        board[last_idx] = " "
                    print("Đã hoàn tác nước đi gần nhất!")
                    continue
                try:
                    pos = int(raw)
                    if 1 <= pos <= 9 and board[pos - 1] == " ":
                        idx = pos - 1
                    else:
                        print("Lỗi: Ô không hợp lệ hoặc đã có quân!")
                        continue
                except ValueError:
                    print("Lỗi: Vui lòng nhập số 1-9 hoặc 'u'!")
                    continue
            else:
                idx = nhap_nuoc_di_hop_le(board, player_name, human_mark)
            actor = player_name
        else:
            print(f"{ai_label} đang tính toán nước đi...")
            idx = chon_nuoc_theo_cap_do(board, ai_mark, level)
            actor = ai_label
            print(f"{ai_label} đánh vào ô {idx + 1}.")

        board[idx] = current_mark
        history.append((idx, current_mark, actor))

        winner, win_line = kiem_tra_thang(board)
        if winner is not None:
            ve_ban_co(board, show_guide=False)
            line_str = ", ".join(str(i + 1) for i in win_line) if win_line else ""
            if winner == human_mark:
                print(f"CHIẾN THẮNG! {player_name} hạ gục {ai_label} theo đường [{line_str}]!")
                return "win", history
            print(f"THẤT BẠI! {ai_label} đã thắng bạn theo đường [{line_str}].")
            return "loss", history

        if kiem_tra_hoa(board):
            ve_ban_co(board, show_guide=False)
            print(f"HÒA CỜ trước {ai_label}!")
            return "draw", history

        current_mark = "O" if current_mark == "X" else "X"


def chay_che_do_leo_cap_vo_han(scoreboard: ScoreboardManager) -> None:
    player_name = input("Nhập tên người chơi của bạn: ").strip() or "Người chơi"
    human_mark = input("Chọn quân cờ của bạn (X đi trước / O đi sau, mặc định X): ").strip().upper()
    if human_mark not in ("X", "O"):
        human_mark = "X"

    level = 1
    wins = 0
    draws = 0

    while True:
        tier_name, smart_rate, _ = xac_dinh_tham_so_cap_do(level)
        print("\n" + "*" * 60)
        print(f"  THỬ THÁCH CẤP {level} | Ngưỡng: {tier_name} (Độ thông minh AI: {int(smart_rate * 100)}%)")
        print("*" * 60)

        # Luân phiên quyền đi trước để tăng tính công bằng qua các cấp
        first_mark = "X" if level % 2 == 1 else "O"
        result, history = choi_mot_van_pve(
            player_name=player_name,
            level=level,
            human_mark=human_mark,
            first_mark=first_mark,
        )

        if input("Bạn có muốn xem lại (replay) ván vừa đấu? (y/n): ").strip().lower() == "y":
            xem_lai_van_dau(history)

        if result == "win":
            wins += 1
            level += 1
            print(f"Chúc mừng {player_name}! Bạn được thăng lên Cấp {level}!")
        elif result == "draw":
            draws += 1
            cont = input(f"Bạn hòa ở Cấp {level}. Đấu lại Cấp {level} để đi tiếp? (y/n): ").strip().lower()
            if cont != "y":
                record = PlayerRecord.from_run_result(player_name, level, wins, draws)
                is_new_best = scoreboard.add_or_update_record(record)
                print(
                    f"\nĐã dừng cuộc chơi tại Cấp {level} | Ngưỡng: {record.difficulty_tier} "
                    f"| Danh hiệu: {record.rank_title} | Điểm: {record.total_score}"
                )
                if is_new_best:
                    print(">>> KỶ LỤC CÁ NHÂN MỚI ĐÃ ĐƯỢC LƯU VÀO BẢNG ĐIỂM! <<<")
                break
        else:
            # Người chơi thua -> xét ngưỡng độ khó tại `level` và lưu bằng OOP
            record = PlayerRecord.from_run_result(player_name, level, wins, draws)
            is_new_best = scoreboard.add_or_update_record(record)
            print("\n" + "=" * 60)
            print(f"HÀNH TRÌNH KẾT THÚC TẠI CẤP {level}")
            print(f"- Người chơi       : {record.player_name}")
            print(f"- Số trận thắng    : {record.wins} | Hòa: {record.draws}")
            print(f"- Ngưỡng độ khó    : {record.difficulty_tier}")
            print(f"- Danh hiệu đạt được: {record.rank_title}")
            print(f"- Tổng điểm lưu trữ : {record.total_score} điểm")
            if is_new_best:
                print(">>> CHÚC MỪNG! BẠN ĐÃ LẬP KỶ LỤC MỚI TRÊN BẢNG XẾP HẠNG! <<<")
            else:
                print("(Thành tích chưa vượt kỷ lục cao nhất trước đó của bạn.)")
            print("=" * 60 + "\n")
            break


def chay_che_do_hai_nguoi() -> None:
    p1 = input("Nhập tên Người chơi 1 (cầm X): ").strip() or "Người chơi 1"
    p2 = input("Nhập tên Người chơi 2 (cầm O): ").strip() or "Người chơi 2"
    scores = {"X": 0, "O": 0, "draw": 0}
    game_num = 0

    while True:
        game_num += 1
        turn = "X" if game_num % 2 == 1 else "O"
        starter = p1 if turn == "X" else p2
        print(f"\n--- VÁN {game_num} ({starter} cầm '{turn}' đi trước) ---")

        board = tao_ban_co_moi()
        history: List[Tuple[int, str, str]] = []

        while True:
            ve_ban_co(board, show_guide=True)
            actor = p1 if turn == "X" else p2
            idx = nhap_nuoc_di_hop_le(board, actor, turn)
            board[idx] = turn
            history.append((idx, turn, actor))

            winner, win_line = kiem_tra_thang(board)
            if winner is not None:
                ve_ban_co(board, show_guide=False)
                line_str = ", ".join(str(i + 1) for i in win_line) if win_line else ""
                print(f"Chúc mừng {actor} ({winner}) thắng theo đường [{line_str}]!")
                scores[winner] += 1
                break

            if kiem_tra_hoa(board):
                ve_ban_co(board, show_guide=False)
                print("Ván đấu HÒA!")
                scores["draw"] += 1
                break

            turn = "O" if turn == "X" else "X"

        print(f"Tỉ số: {p1} (X) {scores['X']} - {scores['O']} {p2} (O) | Hòa: {scores['draw']}")
        if input("Xem lại (replay) ván vừa chơi? (y/n): ").strip().lower() == "y":
            xem_lai_van_dau(history)
        if input("Chơi tiếp ván nữa không? (y/n): ").strip().lower() != "y":
            break


def mo_phong_1000_van() -> None:
    minimax_wins = 0
    easy_wins = 0
    draws = 0

    for g in range(1000):
        board = tao_ban_co_moi()
        hard_mark, easy_mark = ("X", "O") if g % 2 == 0 else ("O", "X")
        turn = "X"

        while True:
            if turn == hard_mark:
                move = chon_nuoc_minimax(board, hard_mark, max_depth=9)
            else:
                move = chon_nuoc_ngau_nhien(board)
            board[move] = turn

            winner, _ = kiem_tra_thang(board)
            if winner is not None:
                if winner == hard_mark:
                    minimax_wins += 1
                else:
                    easy_wins += 1
                break
            if kiem_tra_hoa(board):
                draws += 1
                break
            turn = "O" if turn == "X" else "X"

    print("\n=== KẾT QUẢ MÔ PHỎNG 1.000 VÁN: MINIMAX (KHÓ) VS DỄ ===")
    print(f"- Máy Minimax thắng : {minimax_wins} ván ({minimax_wins / 10:.1f}%)")
    print(f"- Máy Dễ thắng      : {easy_wins} ván ({easy_wins / 10:.1f}%)")
    print(f"- Hòa               : {draws} ván ({draws / 10:.1f}%)\n")

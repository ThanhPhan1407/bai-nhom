from src.game_engine import (
    chay_che_do_hai_nguoi,
    chay_che_do_leo_cap_vo_han,
    mo_phong_1000_van,
)
from src.models import ScoreboardManager


def main() -> None:
    scoreboard = ScoreboardManager("data/leaderboard.json")

    while True:
        print("====================================================")
        print("      GAME CỜ CA-RÔ PYTHON - CHẾ ĐỘ LEO CẤP         ")
        print("====================================================")
        print("1. Chơi với máy (Leo cấp từ 1 -> Vô hạn & Lưu điểm)")
        print("2. Chơi 2 người (Nhiều ván, luân phiên đi trước)")
        print("3. Xem Bảng xếp hạng thành tích (OOP Leaderboard)")
        print("4. Mô phỏng 1.000 ván (Máy Minimax vs Máy Dễ)")
        print("0. Thoát chương trình")
        choice = input("Chọn chức năng (0-4): ").strip()

        if choice == "1":
            chay_che_do_leo_cap_vo_han(scoreboard)
        elif choice == "2":
            chay_che_do_hai_nguoi()
        elif choice == "3":
            scoreboard.display_leaderboard()
        elif choice == "4":
            mo_phong_1000_van()
        elif choice == "0":
            print("Đã thoát chương trình. Hẹn gặp lại!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập từ 0 đến 4!\n")


if __name__ == "__main__":
    main()

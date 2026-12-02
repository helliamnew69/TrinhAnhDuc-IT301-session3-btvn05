"""Chương trình menu dòng lệnh nhật ký quẹt thẻ Viettel Tower. Chạy: python main.py"""
from quet_the import make_logs, to_text, latest, add_swipe, count_card, busiest_hour, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
    print("1. Xem các lượt quẹt gần nhất")
    print("2. Ghi lượt quẹt mới")
    print("3. Tra cứu")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def latest_menu(logs):
    """Chức năng 1: hỏi số lượt k (số nguyên dương), in k lượt gần nhất "<i>. <HH:MM> | <mã thẻ>"."""
    chuoi = input("Số lượt cần xem: ").strip()
    if not chuoi.isdigit() or int(chuoi) == 0:
        print("Lỗi: Số lượt phải là số nguyên dương")
        return
    for thu_tu, log in enumerate(latest(logs, int(chuoi)), start=1):
        print(f"{thu_tu}. {to_text(log[1])} | {log[0]}")


def add_menu(logs):
    """Chức năng 2: hỏi mã thẻ, giờ quẹt; in kết quả hoặc "Lỗi: <thông báo>"."""
    ma = input("Mã thẻ: ")
    gio = input("Giờ quẹt (HH:MM): ")
    try:
        luot_moi = add_swipe(logs, ma, gio)
        print(f"Đã ghi lượt {luot_moi[0]} lúc {to_text(luot_moi[1])}. Tổng {len(logs)} lượt.")
    except ValueError as loi:
        print("Lỗi:", loi)


def search_menu(logs):
    """Chức năng 3, menu phụ: 1 số lượt của một thẻ, 2 giờ đông nhất."""
    print("1. Số lượt của một thẻ  2. Giờ đông nhất")
    lua_chon = input("Chọn tra cứu: ").strip()
    if lua_chon == "1":
        ma = input("Mã thẻ: ")
        print(f"Thẻ {ma.strip().upper()} quẹt {count_card(logs, ma)} lượt.")
    elif lua_chon == "2":
        gio, so_luot = busiest_hour(logs)
        if gio is None:
            print("Chưa có lượt quẹt nào.")
        else:
            print(f"Giờ đông nhất: {gio:02d}:00-{gio:02d}:59 với {so_luot} lượt.")
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian của hai thao tác với n = 20.000, 40.000, 80.000 và tỉ lệ so với n trước đó."""
    print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")
    truoc_dem = truoc_gio = None
    for n, ms_dem, ms_gio in benchmark(SIZES):
        # Tỉ lệ so với n trước đó in ngay sau số đo, như màn hình mẫu của đề.
        dem = f"{ms_dem:.2f}" + ("" if truoc_dem is None else f" (x{ms_dem / truoc_dem:.1f})")
        gio = f"{ms_gio:.2f}" + ("" if truoc_gio is None else f" (x{ms_gio / truoc_gio:.1f})")
        print(f"{n} | {dem} | {gio}")
        truoc_dem, truoc_gio = ms_dem, ms_gio


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    logs = make_logs()
    while True:
        show_menu()
        try:
            lua_chon = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break
        if lua_chon == "1":
            latest_menu(logs)
        elif lua_chon == "2":
            add_menu(logs)
        elif lua_chon == "3":
            search_menu(logs)
        elif lua_chon == "4":
            benchmark_menu()
        elif lua_chon == "5":
            print("Đã lưu nhật ký. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

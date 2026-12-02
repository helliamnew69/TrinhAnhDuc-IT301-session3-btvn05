"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    loi = "Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
    chuoi = text.strip()
    # Bắt buộc đúng 2 chữ số giờ, dấu hai chấm, 2 chữ số phút.
    if len(chuoi) != 5 or chuoi[2] != ":":
        raise ValueError(loi)
    gio, phut = chuoi[:2], chuoi[3:]
    if not (gio.isdigit() and phut.isdigit()):
        raise ValueError(loi)
    gio, phut = int(gio), int(phut)
    if gio > 23 or phut > 59:
        raise ValueError(loi)
    return gio * 60 + phut


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs."""
    if k <= 0:
        return []
    # Lấy k phần tử cuối rồi đảo ngược; sao chép từng lượt để không lộ list gốc ra ngoài.
    return [log[:] for log in logs[-k:]][::-1]


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"."""
    ma = card.strip().upper()
    if len(ma) != 6 or not ma.startswith("VT") or not ma[2:].isdigit():
        raise ValueError("Mã thẻ phải gồm VT và 4 chữ số")
    phut = parse_time(time_text)
    # Chỉ kiểm tra thứ tự sau khi mã và giờ đều hợp lệ.
    if logs and phut < logs[-1][1]:
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({to_text(logs[-1][1])})")
    luot_moi = [ma, phut]
    logs.append(luot_moi)
    return luot_moi


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường)."""
    ma = card.strip().upper()
    dem = 0
    for log in logs:
        if log[0].strip().upper() == ma:
            dem += 1
    return dem


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt."""
    if not logs:
        return None, 0
    dem_theo_gio = [0] * 24
    for log in logs:
        dem_theo_gio[log[1] // 60] += 1
    # Duyệt từ giờ 0 lên và chỉ đổi khi lớn hơn hẳn -> bằng nhau giữ giờ sớm hơn.
    gio_dong_nhat, so_luot_lon_nhat = 0, -1
    for gio in range(24):
        if dem_theo_gio[gio] > so_luot_lon_nhat:
            gio_dong_nhat, so_luot_lon_nhat = gio, dem_theo_gio[gio]
    return gio_dong_nhat, so_luot_lon_nhat


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs))."""
    ket_qua = []
    for n in sizes:
        logs = make_big_logs(n)
        ms_dem = timeit.timeit(lambda: count_card(logs, "VT1000"), number=number) / number * 1000
        ms_gio = timeit.timeit(lambda: busiest_hour(logs), number=number) / number * 1000
        ket_qua.append((n, ms_dem, ms_gio))
    return ket_qua

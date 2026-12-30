"""Bảng thi đua tài xế FUTA: xếp nhiều tiêu chí bằng sorted, key và tính ổn định."""

RULES = ("thi đua", "danh bạ")


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def _sort_drivers(drivers, rule):
    """Sắp xếp danh sách tài xế đã chuẩn hóa quy tắc, không sửa list gốc."""
    if rule == "thi đua":
        # Đổi dấu điểm và số chuyến để giảm dần; giữ nguyên mã để tăng dần
        return sorted(drivers, key=lambda d: (-d[3], -d[2], d[0]))
    # Lượt 1: xếp mã tăng dần để làm tiêu chí phụ khi trùng tên
    by_code = sorted(drivers, key=lambda d: d[0])
    # Lượt 2: xếp tên giảm dần; tính ổn định của sorted giữ nguyên thứ tự mã tăng dần
    return sorted(by_code, key=lambda d: d[1], reverse=True)


def valid_drivers(drivers):
    """Trả (list tài xế hợp lệ, list thông báo bỏ qua); điểm phải từ 0 đến 5, số chuyến không âm."""
    valid = []
    skipped = []
    for driver in drivers:
        code, _name, trips, score = driver
        if not 0 <= score <= 5:
            skipped.append(f"Bỏ qua {code}: điểm {score}")
        elif trips < 0:
            skipped.append(f"Bỏ qua {code}: số chuyến {trips}")
        else:
            valid.append(driver)
    return valid, skipped


def rank_drivers(drivers, rule):
    """List mã tài xế theo quy tắc; quy tắc sai trả thông báo "Quy tắc không hợp lệ: ..."."""
    normalized = normalize(rule)
    if normalized not in RULES:
        return [f"Quy tắc không hợp lệ: {normalized}"]
    return [driver[0] for driver in _sort_drivers(drivers, normalized)]


def board(drivers, rule, k):
    """Bảng k dòng "1. TX098 Hưng 4.9 điểm, 61 chuyến" sau khi bỏ bản ghi lỗi, rồi các dòng "Bỏ qua ..."."""
    normalized = normalize(rule)
    if normalized not in RULES:
        return [f"Quy tắc không hợp lệ: {normalized}"]
    valid, skipped = valid_drivers(drivers)
    ordered = _sort_drivers(valid, normalized)
    limit = max(0, k)
    ranked_lines = [
        f"{index}. {code} {name} {score} điểm, {trips} chuyến"
        for index, (code, name, trips, score) in enumerate(ordered[:limit], start=1)
    ]
    return ranked_lines + skipped


if __name__ == "__main__":
    drivers = [("TX204", "Minh", 52, 4.8), ("TX117", "Khang", 61, 4.9), ("TX309", "Long", 48, 4.8),
               ("TX150", "Minh", 52, 4.8), ("TX221", "Tâm", 40, 4.6), ("TX098", "Hưng", 61, 4.9),
               ("TX999", "Phúc", 30, 5.5)]
    print("\n".join(board(drivers, "Thi đua", 4)))
    print("Danh bạ:", rank_drivers(valid_drivers(drivers)[0], " danh bạ "))
    print(board(drivers, "doanh thu", 3))
    print(len(board(drivers, "thi đua", 0)), len(board(drivers, "thi đua", 99)))

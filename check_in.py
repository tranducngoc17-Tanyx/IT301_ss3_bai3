SAMPLE_PASSENGERS = [
    ["AB123", "Nguyễn Minh An", 15],
    ["BK207", "Trần Thu Bình", 23],
    ["CK310", "Lê Hoàng Cường", 7],
    ["DN452", "Phạm Ngọc Dung", 20],
    ["HV518", "Võ Thanh Hà", 32],
    ["QT609", "Đỗ Quang Tùng", 0],
]
BAGGAGE_LIMIT = 20


def make_passengers():
    return [p[:] for p in SAMPLE_PASSENGERS]


def format_passenger(p):
    return f"{p[0]} | {p[1]} | {p[2]} kg"


def normalize_code(text):
    code = str(text).strip().upper()
    if (len(code) != 5 or not all("A" <= char <= "Z" for char in code[:2])
            or not all("0" <= char <= "9" for char in code[2:])):
        raise ValueError("Mã đặt chỗ phải gồm 2 chữ cái và 3 chữ số")
    return code


def parse_count(text):
    try:
        count = int(str(text).strip())
    except (ValueError, TypeError):
        raise ValueError("Số hành khách phải là số nguyên dương") from None
    if count <= 0:
        raise ValueError("Số hành khách phải là số nguyên dương")
    return count


def first_k(passengers, k):
    return passengers[:k]


def last_k(passengers, k):
    return passengers[-k:]


def find_linear(passengers, code):
    comparisons = 0
    for passenger in passengers:
        comparisons += 1
        if passenger[0] == code:
            return passenger, comparisons
    return None, comparisons


def find_early_stop(passengers, code):
    comparisons = 0
    for passenger in passengers:
        comparisons += 1
        if passenger[0] == code:
            return passenger, comparisons
        if passenger[0] > code:
            return None, comparisons
    return None, comparisons


def check_in(passengers, code_text, name, kg_text):
    code = normalize_code(code_text)
    position = 0
    while position < len(passengers) and passengers[position][0] < code:
        position += 1
    if position < len(passengers) and passengers[position][0] == code:
        raise ValueError(f"Mã đặt chỗ {code} đã check-in")

    clean_name = str(name).strip()
    if not clean_name:
        raise ValueError("Họ tên không được để trống")

    kg_string = str(kg_text).strip()
    if not kg_string or not kg_string.isascii() or not kg_string.isdecimal():
        raise ValueError("Hành lý phải là số nguyên từ 0 đến 40 kg")
    kg = int(kg_string)
    if not 0 <= kg <= 40:
        raise ValueError("Hành lý phải là số nguyên từ 0 đến 40 kg")

    passengers.insert(position, [code, clean_name, kg])
    return position + 1


def baggage_stats(passengers):
    total_kg = 0
    over_limit = 0
    for passenger in passengers:
        total_kg += passenger[2]
        if passenger[2] > BAGGAGE_LIMIT:
            over_limit += 1
    return total_kg, over_limit

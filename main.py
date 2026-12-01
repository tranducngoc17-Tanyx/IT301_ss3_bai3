from check_in import (make_passengers, format_passenger, normalize_code, parse_count, first_k, last_k,
                      find_linear, find_early_stop, check_in, baggage_stats, BAGGAGE_LIMIT)


def show_menu():
    print()
    print("===== VIETJET VJ123 - QUẦY CHECK-IN =====")
    print("1. Xem danh sách hành khách")
    print("2. Check-in hành khách")
    print("3. Tra cứu mã đặt chỗ")
    print("4. Thống kê hành lý")
    print("5. Thoát")


def print_list(passengers):
    for index, passenger in enumerate(passengers, start=1):
        print(f"{index}. {format_passenger(passenger)}")


def view_menu(passengers):
    print("1. Toàn bộ  2. k người đầu  3. k người cuối")
    option = input("Chọn cách xem: ").strip()
    if option == "1":
        print_list(passengers)
        print(f"Tổng: {len(passengers)} hành khách")
    elif option in ("2", "3"):
        try:
            count = parse_count(input("Số hành khách: "))
            selected = first_k(passengers, count) if option == "2" else last_k(passengers, count)
            print_list(selected)
        except ValueError as error:
            print(f"Lỗi: {error}")
    else:
        print("Lựa chọn không hợp lệ.")


def checkin_menu(passengers):
    code = input("Mã đặt chỗ: ")
    name = input("Họ tên: ")
    kg = input("Hành lý ký gửi (kg): ")
    try:
        position = check_in(passengers, code, name, kg)
        print(f"Đã check-in {normalize_code(code)} ở vị trí {position}/{len(passengers)}.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def find_menu(passengers):
    print("1. Tìm tuần tự  2. Tìm có dừng sớm")
    option = input("Chọn cách tìm: ").strip()
    if option not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return

    try:
        code = normalize_code(input("Mã đặt chỗ: "))
    except ValueError as error:
        print(f"Lỗi: {error}")
        return

    if option == "1":
        passenger, comparisons = find_linear(passengers, code)
        method = "Tìm tuần tự"
    else:
        passenger, comparisons = find_early_stop(passengers, code)
        method = "Tìm có dừng sớm"
    result = format_passenger(passenger) if passenger else f"không có {code}"
    print(f"{method}: {result} (so sánh {comparisons} mã).")


def main():
    passengers = make_passengers()
    while True:
        show_menu()
        try:
            option = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            print("Đóng quầy check-in. Chúc chuyến bay tốt đẹp!")
            break

        if option == "1":
            view_menu(passengers)
        elif option == "2":
            checkin_menu(passengers)
        elif option == "3":
            find_menu(passengers)
        elif option == "4":
            total_kg, over_limit = baggage_stats(passengers)
            print(f"Tổng hành lý: {total_kg} kg. Vượt {BAGGAGE_LIMIT} kg: {over_limit} hành khách.")
        elif option == "5":
            print("Đóng quầy check-in. Chúc chuyến bay tốt đẹp!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

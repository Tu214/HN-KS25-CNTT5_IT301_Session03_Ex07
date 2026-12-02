"""Chương trình menu dòng lệnh đối soát VNPAY. Chạy: python main.py"""
from doi_soat import make_books, money, add_tx, summary, reconcile_v1, reconcile_v2, benchmark

SIZES = (1000, 2000, 4000)


def ask(prompt):
    """Đọc một dòng; hết dữ liệu nhập (Ctrl+D/Ctrl+Z) thì coi như chọn Thoát để không bị dừng vì lỗi."""
    try:
        return input(prompt).strip()
    except EOFError:
        return None


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def print_result(result):
    """In ba nhóm kết quả đối soát; nhóm rỗng in "(không có)"."""
    only_system, only_bank, mismatch = result
    print("Chỉ có ở hệ thống:", ", ".join(only_system) or "(không có)")
    print("Chỉ có ở ngân hàng:", ", ".join(only_bank) or "(không có)")
    parts = [f"{code} hệ thống {money(a)}, ngân hàng {money(b)}" for code, a, b in mismatch]
    print("Lệch số tiền:", "; ".join(parts) or "(không có)")


def add_menu(system, bank):
    """Chức năng 2, menu phụ: 1 sổ hệ thống, 2 sao kê ngân hàng; hỏi mã và số tiền."""
    print("1. Sổ hệ thống  2. Sao kê ngân hàng")
    choice = ask("Chọn sổ: ")
    if choice not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return
    book = system if choice == "1" else bank
    code_text = ask("Mã giao dịch: ") or ""
    amount_text = ask("Số tiền (đồng): ") or ""
    try:
        code, amount = add_tx(book, code_text, amount_text)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã thêm {code} {money(amount)}. Sổ có {len(book)} giao dịch.")


def reconcile_menu(system, bank):
    """Chức năng 3, menu phụ: chọn giải pháp 1 hoặc 2 rồi in kết quả."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = ask("Chọn giải pháp: ")
    if choice == "1":
        print_result(reconcile_v1(system, bank))
    elif choice == "2":
        print_result(reconcile_v2(system, bank))
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian hai giải pháp với n = 1.000, 2.000, 4.000."""
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    prev = None
    for n, ms1, ms2 in benchmark(SIZES):
        if prev is None:
            print(f"{n} | {ms1:.1f} | {ms2:.1f}")
        else:
            r1 = ms1 / prev[0] if prev[0] else 0.0
            r2 = ms2 / prev[1] if prev[1] else 0.0
            print(f"{n} | {ms1:.1f} (x{r1:.1f}) | {ms2:.1f} (x{r2:.1f})")
        prev = (ms1, ms2)


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    system, bank = make_books()
    while True:
        show_menu()
        choice = ask("Chọn chức năng (1-5): ")
        if choice is None or choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            return
        if choice == "1":
            for label, book in (("Hệ thống", system), ("Ngân hàng", bank)):
                count, total = summary(book)
                print(f"{label}: {count} giao dịch, tổng {money(total)}")
        elif choice == "2":
            add_menu(system, bank)
        elif choice == "3":
            reconcile_menu(system, bank)
        elif choice == "4":
            benchmark_menu()
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

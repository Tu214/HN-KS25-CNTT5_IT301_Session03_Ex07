"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    code = code_text.strip().upper()
    if not (code.startswith("VP") and len(code) >= 6 and code[2:].isascii() and code[2:].isdigit()):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")
    if any(tx[0] == code for tx in book):
        raise ValueError(f"Mã {code} đã có trong sổ")
    text = amount_text.strip()
    # Số tiền: chuỗi chữ số, giá trị > 0 ("-1", "1.5", "" đều bị loại)
    if not (text.isascii() and text.isdigit() and int(text) > 0):
        raise ValueError("Số tiền phải là số nguyên dương")
    tx = [code, int(text)]
    book.append(tx)
    return tx


def summary(book):
    return len(book), sum(amount for _, amount in book)


def reconcile_v1(system, bank):
    only_system, only_bank, mismatch = [], [], []
    for code, amount in system:
        found = None
        for other_code, other_amount in bank:
            if other_code == code:
                found = other_amount
                break
        if found is None:
            only_system.append(code)
        elif found != amount:
            mismatch.append((code, amount, found))
    for code, _ in bank:
        if not any(other_code == code for other_code, _ in system):
            only_bank.append(code)
    return sorted(only_system), sorted(only_bank), sorted(mismatch)


def reconcile_v2(system, bank):
    system_map = {code: amount for code, amount in system}
    bank_map = {code: amount for code, amount in bank}
    only_system = sorted(code for code in system_map if code not in bank_map)
    only_bank = sorted(code for code in bank_map if code not in system_map)
    mismatch = sorted((code, amount, bank_map[code]) for code, amount in system_map.items()
                      if code in bank_map and bank_map[code] != amount)
    return only_system, only_bank, mismatch


def benchmark(sizes, number=1):
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        ms_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) / number * 1000
        ms_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) / number * 1000
        rows.append((n, ms_v1, ms_v2))
    return rows

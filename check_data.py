#!/usr/bin/env python3
"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанар шалгах скрипт (AI-гүйгээр бичсэн).

Ажиллуулах:  python3 check_data.py users.csv

Шалгах зүйлс:
  1. Мөрийн тоо (толгойг тоолохгүй) ба баганын бүтэц (name,email,age,country,role)
  2. Хоосон талбар (зөвхөн зайтай утгыг ч хоосон гэж тооцно)
  3. И-мэйлийн формат  (локал@домэйн.tld — Лаб 14, Ажил 2-ын спектэй ижил үндэс)
  4. И-мэйлийн давхардал (том/жижиг үсэг, илүү зайг үл харгалзан)
  5. Насны муж: бүхэл тоо ба 0 < age < 120

Мөрийн дугаар: Ажил 5-ын адил толгой мөр = 1, эхний өгөгдөл = 2.
Гаралт: асуудал бүрийг «Мөр N: ...» хэлбэрээр хэвлээд, төгсгөлд нь нийт тоог хэвлэнэ.
Асуудалтай бол exit code 1, цэвэр бол 0.
"""
import csv
import re
import sys
from collections import defaultdict

EXPECTED_COLUMNS = ["name", "email", "age", "country", "role"]
# локал хэсэг: зай ба @-гүй 1+ тэмдэгт; домэйн: цэгээр тусгаарлагдсан хоосон биш хэсгүүд, tld 2+ үсэг
EMAIL_RE = re.compile(r"[^@\s]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}")


def check(path):
    problems = []  # (мөр, мессеж)
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            print("Файл хоосон")
            return 1
        header = [h.strip() for h in header]
        if header != EXPECTED_COLUMNS:
            problems.append((1, f"толгой {header} — хүлээгдэж буй {EXPECTED_COLUMNS}"))

        emails = defaultdict(list)  # хэвийн болгосон и-мэйл -> мөрүүд
        count = 0
        for n, values in enumerate(reader, start=2):
            count += 1
            if len(values) != len(EXPECTED_COLUMNS):
                problems.append((n, f"баганын тоо {len(values)} (хүлээгдэж буй {len(EXPECTED_COLUMNS)})"))
                continue
            row = dict(zip(EXPECTED_COLUMNS, values))

            for col in EXPECTED_COLUMNS:
                if row[col].strip() == "":
                    problems.append((n, f"{col} хоосон"))

            email = row["email"].strip()
            if email:
                if not EMAIL_RE.fullmatch(email):
                    problems.append((n, f"email={row['email']!r} — формат буруу"))
                emails[email.lower()].append(n)

            age = row["age"].strip()
            if age:
                try:
                    a = int(age)
                except ValueError:
                    problems.append((n, f"age={age!r} — бүхэл тоо биш"))
                else:
                    if not 0 < a < 120:
                        problems.append((n, f"age={a} — мужаас гадуур (0<age<120)"))

    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append((lines[1], f"Мөр {', '.join(map(str, lines))}: {email} давхардсан"))

    print(f"Файл: {path}")
    print(f"Мөрийн тоо: {count} (толгойг тоолоогүй)")
    for n, msg in sorted(problems, key=lambda p: p[0]):
        print(msg if msg.startswith("Мөр ") else f"Мөр {n}: {msg}")
    print(f"Нийт асуудал: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py users.csv")
    sys.exit(check(sys.argv[1]))

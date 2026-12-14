#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Туслах дүрэм (DATA_DICTIONARY.md)
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)  # «2 жилээс илүү» = updated_at < 2024-09-01

# Кирилл үсэгтэй адилхан харагддаг латин үсэг -> кирилл (орлуулагч утгыг танихад л ашиглана)
HOMOGLYPHS = str.maketrans("aceopxyvkmhtbACEOPXYKMHTB",
                           "асеорхуүкмнтвАСЕОРХУКМНТВ")
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}

CYR_NAME = re.compile(r"[А-ЯЁӨҮа-яёөү]+(?:-[А-ЯЁӨҮа-яёөү]+)*")
LATIN = re.compile(r"[A-Za-z]")
STAFF_ID = re.compile(r"S\d{5}")
EMAIL = re.compile(r"[^@\s,;]+@[^@\s,;.]+(?:\.[^@\s,;.]+)+")
MULTI_EMAIL = re.compile(r"[,;\s]")
PHONE = re.compile(r"\d{4}")
ROOM = re.compile(r"\d{3}[а-яёөү]?")
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def is_placeholder(value):
    """Хоосон, зөвхөн зайтай, '-', '0', 'мэдээлэл байхгүй' (латин үсгээр алдаатай бичсэн ч) -> True."""
    v = " ".join(value.split()).lower().translate(HOMOGLYPHS)
    return v in PLACEHOLDERS


def parse_date(value):
    """YYYY-MM-DD хэлбэртэй, бодит огноо бол date; эс бөгөөс None."""
    if not ISO_DATE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def present(r, col):
    """Validity/Consistency-ийг утга байгаа үед л шалгана (Completeness-тэй давхар тоолохгүй)."""
    return not is_placeholder(r[col])


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1 — бүх талбараараа өмнөх мөртэй ижил (доод мөр); U2 — нэг staff_id өөр овог/нэртэй хүнд (доод мөр)."""
    found = []
    seen = set()
    first_by_id = {}
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
            continue  # U1 мөрийг U2-оор давхар тоолохгүй
        seen.add(key)
        sid = r["staff_id"]
        name = (r["lastname"].strip(), r["firstname"].strip())
        if sid in first_by_id:
            first_n, first_name = first_by_id[sid]
            if name != first_name:
                found.append((n, f"U2 {sid} мөр {first_n}-д {' '.join(first_name)}, энд {' '.join(name)}"))
        else:
            first_by_id[sid] = (n, name)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1 — заавал талбар хоосон/орлуулагч; C2 — заавал биш талбарт орлуулагч утга бичсэн."""
    found = []
    for n, r in rows:
        for col in REQUIRED:
            if is_placeholder(r[col]):
                found.append((n, f"C1 {col}={r[col]!r} (заавал талбар утгагүй)"))
        for col in OPTIONAL:
            if r[col] != "" and is_placeholder(r[col]):
                found.append((n, f"C2 {col}={r[col]!r} (орлуулагч утга)"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат, төрөл, муж — зөвхөн утга байгаа үед."""
    found = []
    for n, r in rows:
        if present(r, "staff_id") and not STAFF_ID.fullmatch(r["staff_id"]):
            found.append((n, f"V1 staff_id={r['staff_id']!r} (S + 5 орон биш)"))
        if present(r, "email"):
            e = r["email"].strip()
            if MULTI_EMAIL.search(e) and e.count("@") > 1:
                found.append((n, f"V3 email={r['email']!r} (нэг нүдэнд олон хаяг)"))
            elif not EMAIL.fullmatch(r["email"]):
                found.append((n, f"V2 email={r['email']!r} (локал@домэйн.tld биш)"))
        if present(r, "ext_phone") and not PHONE.fullmatch(r["ext_phone"]):
            found.append((n, f"V4 ext_phone={r['ext_phone']!r} (яг 4 орон биш)"))
        if present(r, "room") and not ROOM.fullmatch(r["room"]):
            found.append((n, f"V5 room={r['room']!r} (3 орон + кирилл жижиг үсэг биш)"))
        if present(r, "hire_date"):
            d = parse_date(r["hire_date"])
            if d is None:
                found.append((n, f"V6 hire_date={r['hire_date']!r} (YYYY-MM-DD бодит огноо биш)"))
            elif d > AS_OF:
                found.append((n, f"V7 hire_date={r['hire_date']} (as-of {AS_OF}-аас хойш)"))
        if present(r, "updated_at") and parse_date(r["updated_at"]) is None:
            found.append((n, f"V8 updated_at={r['updated_at']!r} (YYYY-MM-DD бодит огноо биш)"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """Бичиг үсэг, зай, ангилал (толины «Хэмжүүрүүд»: Consistency = бичиг үсэг, ангилал, зай)."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            if not present(r, col):
                continue
            v = r[col]
            if LATIN.search(v):
                bad = "".join(sorted(set(LATIN.findall(v))))
                found.append((n, f"K1 {col}={v!r} (латин үсэг: {bad})"))
            if v != v.strip() or "  " in v:
                found.append((n, f"K2 {col}={v!r} (илүү зай)"))
        if present(r, "education") and r["education"] not in EDUCATION:
            found.append((n, f"K3 education={r['education']!r} (Бакалавр/Магистр/Доктор биш)"))
        if present(r, "job_title") and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K4 job_title={r['job_title']!r} (хяналттай жагсаалтад байхгүй)"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 — unit_id лавлахад байхгүй; A2 — unit_name лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        if not present(r, "unit_id"):
            continue
        if r["unit_id"] not in units:
            found.append((n, f"A1 unit_id={r['unit_id']!r} (units.csv-д байхгүй)"))
        elif present(r, "unit_name") and r["unit_name"] != units[r["unit_id"]]:
            found.append((n, f"A2 {r['unit_id']}: {r['unit_name']!r} ≠ {units[r['unit_id']]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 — updated_at < 2024-09-01 (as-of-оос 2 жилээс илүү шинэчлэгдээгүй)."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"]) if present(r, "updated_at") else None
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at={r['updated_at']} (< {STALE_BEFORE})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combos = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])

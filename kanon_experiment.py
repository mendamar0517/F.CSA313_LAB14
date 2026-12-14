#!/usr/bin/env python3
"""Ажил 5в: (unit_id, job_title, education)-ийг ерөнхийлөхөд k=1 мөр хэд үлдэхийг хэмжинэ.
Ажиллуулах: python3 kanon_experiment.py staff.csv units.csv"""
import csv
import sys
from collections import Counter

from check_staff import load

TEACHING = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш"}


def measure(rows, key):
    cnt = Counter(key(r) for _, r in rows)
    return sum(1 for _, r in rows if cnt[key(r)] == 1), min(cnt.values())


def main(staff, units_path):
    rows = load(staff)
    utype = {r["unit_id"]: r["type"] for r in csv.DictReader(open(units_path, encoding="utf-8"))}
    job = lambda j: "багшлах" if j in TEACHING else "захиргаа/туслах"
    variants = [
        ("(unit_id, job_title, education) — эх", lambda r: (r["unit_id"], r["job_title"], r["education"])),
        ("unit_id → нэгжийн төрөл", lambda r: (utype.get(r["unit_id"]), r["job_title"], r["education"])),
        ("job_title → багшлах/захиргаа", lambda r: (r["unit_id"], job(r["job_title"]), r["education"])),
        ("нэгжийн төрөл + албан тушаалын бүлэг + education", lambda r: (utype.get(r["unit_id"]), job(r["job_title"]), r["education"])),
        ("нэгжийн төрөл + job_title, education хассан", lambda r: (utype.get(r["unit_id"]), r["job_title"])),
    ]
    print(f"Нийт {len(rows)} мөр")
    print(f"{'Хувилбар':<52}{'k=1 мөр':>9}{'хамгийн бага k':>16}")
    for name, key in variants:
        k1, kmin = measure(rows, key)
        print(f"{name:<52}{k1:>9}{kmin:>16}")


if __name__ == "__main__":
    main(*sys.argv[1:3])

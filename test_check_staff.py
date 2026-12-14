"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, is_placeholder, k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []



def codes(found):
    """[(мөр, шалтгаан)] -> [(мөр, дүрмийн код)]"""
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness (U2)
def test_u2_same_id_different_person_is_found_on_lower_row():
    rows = rows_of(row(), row(lastname="Сүх", firstname="Сараа", email="saraa.s@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_person_same_id_with_extra_space_is_not_u2():
    # Ижил хүн (зөвхөн илүү зай) — U2 биш; зай нь Consistency-д K2 болж тоологдоно
    rows = rows_of(row(), row(firstname="Болд ", updated_at="2026-04-01"))
    assert check_uniqueness(rows) == []


def test_u1_duplicate_is_not_double_counted_as_u2():
    rows = rows_of(row(), row(), row(lastname="Сүх", firstname="Сараа"))
    assert codes(check_uniqueness(rows)) == [(3, "U1"), (4, "U2")]


# ------------------------------------------------------------------ Completeness
@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй", "Мэдээлэл  байхгүй "])
def test_c1_required_placeholder_is_found(value):
    assert codes(check_completeness(rows_of(row(email=value)))) == [(2, "C1")]


@pytest.mark.parametrize("value", ["мэдээлэл байхгvй", "-", "0", " "])
def test_c2_optional_placeholder_is_found(value):
    assert codes(check_completeness(rows_of(row(room=value)))) == [(2, "C2")]


def test_c_empty_optional_field_is_not_a_violation():
    assert check_completeness(rows_of(row(ext_phone="", room=""))) == []


def test_c_clean_row_has_no_completeness_violation():
    assert check_completeness(rows_of(row())) == []


def test_placeholder_does_not_match_real_values():
    assert not is_placeholder("304") and not is_placeholder("1234") and not is_placeholder("Бат")


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize(
    "kw, code",
    [
        ({"staff_id": "S1001"}, "V1"),
        ({"staff_id": "X10001"}, "V1"),
        ({"email": "bold.b@example"}, "V2"),
        ({"email": "bold.b@@example.edu"}, "V2"),
        ({"email": "bold.bexample.edu"}, "V2"),
        ({"email": "bold.b@example.edu."}, "V2"),
        ({"email": "bold.b@example.edu; info@example.edu"}, "V3"),
        ({"email": "bold.b@example.edu tenhim@example.edu"}, "V3"),
        ({"ext_phone": "123"}, "V4"),
        ({"ext_phone": "12345"}, "V4"),
        ({"room": "30"}, "V5"),
        ({"room": "304ab"}, "V5"),
        ({"room": "304a"}, "V5"),          # латин a — кирилл жижиг үсэг биш
        ({"hire_date": "2019/03/15"}, "V6"),
        ({"hire_date": "15.03.2019"}, "V6"),
        ({"hire_date": "2026-13-01"}, "V6"),
        ({"hire_date": "2026-09-02"}, "V7"),  # as-of-оос нэг өдрийн дараа
        ({"updated_at": "2025/01/01"}, "V8"),
    ],
)
def test_validity_violations_are_found(kw, code):
    assert codes(check_validity(rows_of(row(**kw)))) == [(2, code)]


@pytest.mark.parametrize(
    "kw",
    [
        {},
        {"room": "321а"},              # кирилл жижиг үсэгтэй өрөө
        {"hire_date": "2026-09-01"},   # зааг: as-of өдөр хүчинтэй
        {"ext_phone": "", "room": ""},  # заавал биш талбар хоосон
        {"email": ""},                  # хоосон -> Completeness, Validity-д давхар тоолохгүй
        {"ext_phone": "0"},             # орлуулагч -> Completeness, Validity-д давхар тоолохгүй
    ],
)
def test_validity_clean_values_are_not_flagged(kw):
    assert check_validity(rows_of(row(**kw))) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize(
    "kw, code",
    [
        ({"firstname": "Тэмүүлэн".replace("Т", "T", 1)}, "K1"),   # латин T
        ({"lastname": "Эрдэнэ".replace("р", "p")}, "K1"),          # латин p
        ({"firstname": " Чинбат"}, "K2"),
        ({"lastname": "Номин  "}, "K2"),
        ({"firstname": "Бат  Эрдэнэ"}, "K2"),
        ({"education": "MSc"}, "K3"),
        ({"education": "магистр"}, "K3"),
        ({"education": "Магистр "}, "K3"),
        ({"education": "Доктор (Ph.D)"}, "K3"),
        ({"job_title": "Ахлах Багш"}, "K4"),
    ],
)
def test_consistency_violations_are_found(kw, code):
    assert codes(check_consistency(rows_of(row(**kw)))) == [(2, code)]


@pytest.mark.parametrize("kw", [{}, {"lastname": "Бат-Эрдэнэ"}, {"education": "Доктор"}, {"job_title": "Ахлах мэргэжилтэн"}])
def test_consistency_clean_values_are_not_flagged(kw):
    assert check_consistency(rows_of(row(**kw))) == []


# ------------------------------------------------------------------ Accuracy
def test_a1_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_a2_unit_name_mismatch_is_found():
    assert codes(check_accuracy(rows_of(row(unit_name="Программ хангамжийн тэнхим")), UNITS)) == [(2, "A2")]


def test_a2_unit_name_with_trailing_space_is_not_exact():
    assert codes(check_accuracy(rows_of(row(unit_name="Компьютерийн ухааны тэнхим ")), UNITS)) == [(2, "A2")]


def test_accuracy_clean_row_is_not_flagged():
    assert check_accuracy(rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим")), UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_stale_record_is_found():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


@pytest.mark.parametrize("updated_at", ["2024-09-01", "2026-03-01"])
def test_t1_boundary_and_fresh_records_are_not_stale(updated_at):
    # Зааг: 2024-09-01 нь «< 2024-09-01» биш тул хуучирсан биш
    assert check_timeliness(rows_of(row(updated_at=updated_at))) == []


def test_t1_invalid_date_is_not_counted_as_stale():
    # Буруу формат нь Validity-д (V8) тоологдоно, Timeliness-д давхар тоолохгүй
    assert check_timeliness(rows_of(row(updated_at="2019/01/01"))) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_finds_unique_combination():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_shared_combination_is_not_k1():
    rows = rows_of(row(), row(staff_id="S10002"))
    assert k_anonymity(rows) == []

# tests_ai/test_validators.py

import pytest
import validators


@pytest.mark.parametrize(
    "email, expected",
    [
        # Дүрэм 1: '@' тэмдэгт яг нэг байх ёстой
        ("user@b.co", True),
        ("userb.co", False),              # '@' байхгүй
        ("user@@b.co", False),            # '@' хоёр байна
        ("u@ser@b.co", False),            # '@' хоёр байна

        # Дүрэм 2: '@'-ийн дараах хэсэгт дор хаяж нэг '.' байх ёстой
        ("user@b.co", True),              # Нэг цэг
        ("user@b.c.o", True),             # Олон цэг
        ("user@bco", False),              # Цэг байхгүй
        ("user@.co", True),               # спек тодорхойгүй: домэйны цэгийн байрлал
        ("user@b.", True),                # спек тодорхойгүй: цэгийн дараах хэсэг хоосон

        # Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш байх ёстой
        ("a@b.co", True),                 # Хамгийн бага нэг тэмдэгт
        ("@b.co", False),                 # Хоосон хэсэг
        ("@@b.co", False),                # Хоосон хэсэг болон олон '@'

        # Дүрэм 4: test.com домэйныг хүлээж авахгүй
        ("user@test.com", False),
        ("user@test.com.example", True),
        ("user@mytest.com", True),
        ("user@test.org", True),
        ("user@TEST.COM", False),         # спек тодорхойгүй: том, жижиг үсгийн ялгаа

        # спек тодорхойгүй: None болон тэмдэгт мөр биш оролт
        (None, False),
    ],
)
def test_is_valid_email(email, expected):
    if email is None:
        with pytest.raises((TypeError, AttributeError)):
            validators.is_valid_email(email)
    else:
        assert validators.is_valid_email(email) is expected


@pytest.mark.parametrize(
    "password, expected",
    [
        # Weak: урт < 8
        ("", "weak"),                     # 0 тэмдэгт
        ("a", "weak"),                    # 1 тэмдэгт
        ("1234567", "weak"),              # 7 тэмдэгт
        ("abcdefg", "weak"),              # 7 тэмдэгт, зөвхөн үсэг

        # Medium: урт >= 8, тоо эсвэл үсэг дутуу
        ("12345678", "medium"),           # Зөвхөн тоо
        ("abcdefgh", "medium"),           # Зөвхөн үсэг
        ("!!!!!!!!!", "medium"),          # Үсэг, тоо хоёулаа байхгүй
        ("abc1234!", "strong"),           # 8 тэмдэгт, үсэг ба тоотой

        # Strong: урт >= 8, дор хаяж нэг тоо ба нэг үсэгтэй
        ("abc12345", "strong"),           # 8 тэмдэгт
        ("a12345678", "strong"),          # 9 тэмдэгт
        ("1234567a", "strong"),           # Тоо эхэнд, үсэг төгсгөлд
        ("Abcdefg1", "strong"),           # Том, жижиг үсэг болон тоо
        ("1234567!", "medium"),           # 8 тэмдэгт, тоо ба үсэг дутуу

        # спек тодорхойгүй: Unicode үсэг, тооны ангилал
        ("монгол123", "strong"),
        ("1234567😊", "medium"),
    ],
)
def test_password_strength(password, expected):
    assert validators.password_strength(password) == expected


@pytest.mark.parametrize(
    "password",
    [
        "1234567",       # 7 тэмдэгт: weak
        "12345678",      # 8 тэмдэгт: medium
    ],
)
def test_password_strength_boundary(password):
    """7 ба 8 тэмдэгтийн зааг утгыг шалгах."""
    expected = "weak" if len(password) < 8 else "medium"
    assert validators.password_strength(password) == expected


@pytest.mark.parametrize(
    "email",
    [
        "user@b.co",
        "a@domain.org",
    ],
)
def test_valid_email_positive_cases(email):
    """Спецификацийн бүх шаардлагыг хангасан имэйл."""
    assert validators.is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        "userb.co",
        "user@@b.co",
        "@b.co",
        "user@bco",
        "user@test.com",
    ],
)
def test_valid_email_negative_cases(email):
    """Спецификацийн дор хаяж нэг шаардлагыг зөрчсөн имэйл."""
    assert validators.is_valid_email(email) is False

import pytest
import validators


@pytest.mark.parametrize(
    ("email", "expected"),
    [
        ("user@example.com", True),
        ("user@gmail.com", True),
        ("user@test.com", False),
        ("admin@test.com", False),
        ("invalid-email", False),
        ("", False),
        ("@", True),
        ("user@", True),
        ("@example.com", True),
        ("user@test.com.extra", True),
        ("user@TEST.COM", True),
    ],
)
def test_is_valid_email(email, expected):
    assert validators.is_valid_email(email) is expected


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("", "weak"),
        ("a", "weak"),
        ("1234567", "weak"),
        ("abcdefg", "weak"),
        ("12345678", "medium"),
        ("abcdefgh", "medium"),
        ("ABCDEFGH", "medium"),
        ("123456789", "medium"),
        ("abcd1234", "strong"),
        ("Abcdef12", "strong"),
        ("1234abcd", "strong"),
        ("Password1", "strong"),
    ],
)
def test_password_strength(password, expected):
    assert validators.password_strength(password) == expected


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("1234567", "weak"),       # Length 7
        ("12345678", "medium"),    # Length 8, digits only
        ("abcdefgh", "medium"),    # Length 8, letters only
        ("abc12345", "strong"),    # Length 8, letters and digits
    ],
)
def test_password_strength_boundary_values(password, expected):
    assert validators.password_strength(password) == expected


def test_is_valid_email_returns_boolean():
    assert isinstance(validators.is_valid_email("user@example.com"), bool)
    assert isinstance(validators.is_valid_email("invalid-email"), bool)


def test_password_strength_returns_expected_string():
    assert validators.password_strength("short") == "weak"
    assert validators.password_strength("abcdefgh") == "medium"
    assert validators.password_strength("abcd1234") == "strong"


@pytest.mark.parametrize(
    "password",
    [
        "        ",
        "!!!!!!!!",
        "абвгдежз",
        "12345678",
    ],
)
def test_password_strength_without_alphanumeric_combination(password):
    assert validators.password_strength(password) == "medium"

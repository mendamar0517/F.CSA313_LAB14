# Ажил 2 — Код → нэгжийн тест (зөрүү илрүүлэлт)

| | |
|---|---|
| AI туслах | ChatGPT (OpenAI), https://chatgpt.com |
| Загвар | Нэвтрээгүй үнэгүй горим — вэб интерфэйс загварын нэрийг харуулаагүй |
| Огноо | 2026-12-13 |

Хоёр prompt-ыг тус тусдаа ШИНЭ харилцан ярианд илгээсэн (нэг нь нөгөөгийнхөө контекстийг харахгүй).
ChatGPT хоёр удаа хоёуланд нь зөвхөн code block буцаасан; кодыг өөрчлөлтгүй хуулсан.

---

## Туршилт: ЗӨВХӨН код (docstring-гүй) → `tests_ai_code_only/test_validators.py`

~~~text
Энэ Python модульд (validators.py) pytest нэгжийн тестүүд бич: зааг утгууд, алдааны замууд, parametrize ашигла. Тест файл нь "import validators" хийж, tests_ai_code_only/test_validators.py нэртэй нэг файл байна. Зөвхөн тестийн кодыг нэг code block-д өг.

```python
def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```
~~~

**AI-ийн хариу:** `tests_ai_code_only/test_validators.py` (өөрчлөлтгүй). Гол хэсэг — кодын одоогийн үр дүнг «зөв» гэж хүлээсэн мөрүүд:

```python
        ("@", True),
        ("user@", True),
        ("@example.com", True),
        ("user@TEST.COM", True),
```

Үр дүн: 33 passed, 0 failed (`results/pytest-ai-code-only.txt`).

---

## Үндсэн: бүтэн файл (спецификаци + код) → `tests_ai/test_validators.py`

~~~text
Доорх Python модульд (validators.py) pytest нэгжийн тестүүд бич. Модулийн толгойн docstring бол СПЕЦИФИКАЦИ (бизнесийн шаардлага), доорх код бол хэрэгжүүлэлт.

ЗААВАР:
- Код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич (кодын одоогийн үр дүнг хуулж бүү бич).
- Спецификацийн дүрэм бүрд (is_valid_email-ийн 1-4, password_strength-ийн 3 ангилал) зааг утга ба сөрөг кейс оруул, parametrize ашигла.
- Спецификацид тодорхой заагаагүй кейсийг тест болгохдоо тайлбарт "спек тодорхойгүй" гэж тэмдэглэ.
- Тест файл нь "import validators" хийж, tests_ai/test_validators.py нэртэй нэг файл байна. Зөвхөн тестийн кодыг нэг code block-д өг.

```python
"""
Лаб 14, Ажил 2-ын бай модуль.

СПЕЦИФИКАЦИ (бизнесийн шаардлага):
  is_valid_email(email):
    1. '@' тэмдэгт яг НЭГ байх ёстой.
    2. '@'-ийн ДАРААХ хэсэгт дор хаяж нэг '.' байх ёстой (домэйн: b.co г.м).
    3. '@'-ийн өмнөх хэсэг хоосон биш байх ёстой.
    4. test.com домэйныг (дотоод тестийн домэйн тул) хүлээж авахгүй.
    Бүгд биелвэл True, эс бөгөөс False.

  password_strength(pw):
    'weak'   — урт < 8
    'medium' — урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу
    'strong' — урт >= 8, дор хаяж нэг тоо БА нэг үсэгтэй

АНХААР: Хэрэгжүүлэлт спецификациас зөрсөн байж болно —
AI-гаар тест бичүүлээд аль нь буруугаа олох нь таны ажил.
"""


def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```
~~~

**AI-ийн хариу:** `tests_ai/test_validators.py` (өөрчлөлтгүй — тестийн засвар хийгдээгүй). Гол хэсэг — спекийн дагуу хүлээлт ба «спек тодорхойгүй» тэмдэглэгээ:

```python
        ("user@@b.co", False),            # '@' хоёр байна
        ("user@bco", False),              # Цэг байхгүй
        ("user@.co", True),               # спек тодорхойгүй: домэйны цэгийн байрлал
        ("@b.co", False),                 # Хоосон хэсэг
        ("user@TEST.COM", False),         # спек тодорхойгүй: том, жижиг үсгийн ялгаа
```

Үр дүн: 42 тестээс 9 failed (`results/pytest-ai-before.txt`) → `validators.py` засварын дараа 42 passed (`results/pytest-ai-after.txt`).

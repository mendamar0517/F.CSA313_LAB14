# Ажил 4 — Synthetic өгөгдөл

| | |
|---|---|
| AI туслах | ChatGPT (OpenAI), https://chatgpt.com |
| Загвар | Нэвтрээгүй үнэгүй горим — вэб интерфэйс загварын нэрийг харуулаагүй |
| Огноо | 2026-12-13 |

Хоёр prompt-ыг нэг харилцан ярианд дараалан илгээсэн. `check_data.py`-г AI-гүйгээр бичсэн (AI-д харуулаагүй).

## Prompt v1

~~~text
Тестийн зориулалттай 20 мөр зохиомол хэрэглэгчийн өгөгдлийг CSV форматаар үүсгэ. Баганууд: name,email,age,country,role. Өгөгдөл PII агуулаагүй, бодит мэт боловч бүрэн зохиомол байх ёстой. Зөвхөн CSV-г нэг code block-д өг.
~~~

**AI-ийн хариу:** `users-v1.csv` (өөрчлөлтгүй хадгалсан; энэ агуулга эхэндээ `users.csv` байсан).

```csv
name,email,age,country,role
Aiden Mercer,aiden.mercer@example.com,28,Canada,Developer
Sofia Bennett,sofia.bennett@example.com,34,Australia,Designer
Liam Carter,liam.carter@example.com,25,United Kingdom,Analyst
Emma Fletcher,emma.fletcher@example.com,31,New Zealand,Manager
Noah Sullivan,noah.sullivan@example.com,42,Ireland,Administrator
Olivia Hayes,olivia.hayes@example.com,29,United States,Marketing Specialist
Ethan Brooks,ethan.brooks@example.com,37,Germany,Engineer
Mia Collins,mia.collins@example.com,26,France,Researcher
Lucas Reed,lucas.reed@example.com,33,Netherlands,Consultant
Isabella Foster,isabella.foster@example.com,30,Sweden,Product Manager
James Parker,james.parker@example.com,45,Japan,Team Lead
Charlotte Morgan,charlotte.morgan@example.com,27,South Korea,UX Designer
Benjamin Ward,benjamin.ward@example.com,39,Singapore,Data Scientist
Amelia Cooper,amelia.cooper@example.com,24,Mongolia,Developer
Henry Mitchell,henry.mitchell@example.com,36,Norway,Project Manager
Grace Turner,grace.turner@example.com,32,Denmark,Accountant
Daniel Evans,daniel.evans@example.com,41,Spain,Operations Specialist
Chloe Richardson,chloe.richardson@example.com,28,Italy,Content Writer
Alexander Cook,alexander.cook@example.com,35,Switzerland,Security Analyst
Lily Edwards,lily.edwards@example.com,23,Finland,Support Specialist
```

**Шалгалт** (`results/check-v1.txt`): `check_data.py` — 0 асуудал (мөр 20, давхардал, формат, муж, хоосон талбар бүгд цэвэр).
**Скрипт барьдаггүй, гараар олсон чанарын асуудал:**
- `role` баганад 20 мөрт **19 өөр утга** (Developer, UX Designer, Team Lead …) — ангилал биш чөлөөт текст; эрхэд суурилсан тестэд ашиглах боломжгүй.
- `age` зөвхөн **23–45** хооронд — 18, 80 зэрэг зааг утга, ахмад хэрэглэгч алга.
- `country=Mongolia` 1 мөр, түүний нэр «Amelia Cooper» — бодит мэт байдал сул.

## Prompt v2 (сайжруулсан)

~~~text
Өмнөх өгөгдлийг шинэчилж, 20 мөр зохиомол хэрэглэгчийн CSV-г ДАХИН үүсгэ. Шаардлага:
1. Баганууд яг: name,email,age,country,role (толгой мөртэй, нийт 20 өгөгдлийн мөр).
2. PII агуулаагүй, бүрэн зохиомол; и-мэйлийн домэйн зөвхөн example.com (RFC 2606-ийн нөөцлөгдсөн домэйн), бүх и-мэйл давтагдашгүй, жижиг үсгээр.
3. role нь зөвхөн admin, editor, viewer, user гэсэн 4 утгын нэг байна; 4 утга бүгд дор хаяж 3 удаа орсон байна.
4. age нь бүхэл тоо, 18-80 хооронд тархсан; зааг утга 18 ба 80 хоёулаа дор хаяж нэг удаа орсон байна.
5. country нь англи нэрээр; Mongolia дор хаяж 5 мөр, тэдгээрийн name нь монгол нэр (латинаар) байна.
6. Хоосон талбар, илүү зай, давхар мөр байхгүй.
Зөвхөн CSV-г нэг code block-д өг.
~~~

**AI-ийн хариу:** `users.csv` (эцсийн хувилбар, өөрчлөлтгүй).

```csv
name,email,age,country,role
Anar Batbayar,anar.batbayar@example.com,18,Mongolia,admin
Nomin Erdene,nomin.erdene@example.com,24,Mongolia,editor
Temuulen Bold,temuulen.bold@example.com,32,Mongolia,viewer
Sarnai Ganbold,sarnai.ganbold@example.com,45,Mongolia,user
Bilguun Munkh,bilguun.munkh@example.com,80,Mongolia,admin
Aiden Mercer,aiden.mercer@example.com,29,Canada,editor
Sofia Bennett,sofia.bennett@example.com,36,Australia,viewer
Liam Carter,liam.carter@example.com,22,United Kingdom,user
Emma Fletcher,emma.fletcher@example.com,51,New Zealand,admin
Noah Sullivan,noah.sullivan@example.com,43,Ireland,editor
Olivia Hayes,olivia.hayes@example.com,27,United States,viewer
Ethan Brooks,ethan.brooks@example.com,39,Germany,user
Mia Collins,mia.collins@example.com,31,France,admin
Lucas Reed,lucas.reed@example.com,56,Netherlands,editor
Isabella Foster,isabella.foster@example.com,25,Sweden,viewer
James Parker,james.parker@example.com,67,Japan,user
Charlotte Morgan,charlotte.morgan@example.com,34,South Korea,admin
Benjamin Ward,benjamin.ward@example.com,48,Singapore,editor
Amelia Cooper,amelia.cooper@example.com,19,Finland,viewer
Henry Mitchell,henry.mitchell@example.com,73,Norway,user
```

**Шалгалт** (`results/check-v2.txt`): 0 асуудал. Нэмэлт гар шалгалт: role — admin/editor/viewer/user тус бүр 5; age 18–80 (18, 80 хоёулаа бий); Mongolia 5 мөр, монгол нэртэй — prompt-ын бүх шаардлага биелсэн.
Үлдсэн сул тал: монгол бус 15 мөрийн нэр v1-ийнхтэй ижил (AI өмнөх хариугаа дахин ашигласан).

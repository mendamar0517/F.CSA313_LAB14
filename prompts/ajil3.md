# Ажил 3 — Self-healing локатор

| | |
|---|---|
| AI туслах | ChatGPT (OpenAI), https://chatgpt.com |
| Загвар | Нэвтрээгүй үнэгүй горим — вэб интерфэйс загварын нэрийг харуулаагүй |
| Огноо | 2026-12-13 |

## Prompt

~~~text
Playwright тестэд self-healing хийх хэрэгтэй. Хуучин UI-д нэвтрэх товчийг page.locator('#loginBtn') локатороор олдог байсан. UI шинэчлэгдсэний дараа тест "TimeoutError: locator.click: Timeout 10000ms exceeded. waiting for locator('#loginBtn')" алдаагаар унаж байна.

Хуучин товч (v1): <button id="loginBtn" type="submit">Нэвтрэх</button>

Шинэ хуудасны DOM (v2):
(demo-v2.html-ийн агуулга бүтнээрээ — репогийн demo-v2.html-тэй ижил)

Эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго. Нэр дэвшигч локатор бүрт итгэлцлийн оноо (0-1) ба үндэслэлээ тайлбарла (хуучин элементийн ямар шинж — текст, төрөл, байрлал, class — таарч байгааг), эцэст нь хамгийн сайн нэгийг сонгож Playwright TypeScript кодоор өг.
~~~

## AI-ийн хариуны гол хэсэг (засваргүй)

Шинэ DOM (v2)-ийг хуучин DOM (v1)-тэй харьцуулахад #loginBtn ID устсан боловч товчны текст, HTML төрөл, зориулалт болон байрлал хадгалагджээ.

Иймээс Playwright-ийн semantic locator ашиглах нь хамгийн найдвартай self-healing шийдэл болно.

### 1. Нэр дэвшигч локаторууд

| № | Нэр дэвшигч локатор | Итгэлцэл | Үндэслэл |
|---|---|---|---|
| 1 | page.getByRole('button', { name: 'Нэвтрэх' }) | 0.99 | Товчны төрөл (button), accessible name буюу текст (Нэвтрэх) таарч байна. |
| 2 | page.locator('button[type="submit"]').filter({ hasText: 'Нэвтрэх' }) | 0.98 | Хуучин товчны button төрөл, submit зориулалт, текст бүгд таарч байна. |
| 3 | page.getByText('Нэвтрэх', { exact: true }) | 0.90 | Текст яг таарч байгаа боловч товчны төрөлд шууд хязгаарлалт тавиагүй. |
| 4 | page.locator('form.auth-form button.btn-primary') | 0.85 | Шинэ UI-ийн form болон товчны class-д тулгуурласан. Гэхдээ хуучин class хадгалагдаагүй. |
| 5 | page.locator('main form button[type="submit"]') | 0.92 | Товчны төрөл, submit зориулалт, DOM байрлал таарч байна. |

Итгэлцлийн оноо нь өгөгдсөн хоёр DOM-ийн харьцуулалтад үндэслэсэн эксперт үнэлгээ бөгөөд бодит гүйцэтгэлийн статистик биш.

### 2. Хамгийн сайн локатор

```
page.getByRole('button', { name: 'Нэвтрэх' });
```

Яагаад хамгийн сайн вэ? Text: хуучин болон шинэ товчны текст ижил. Role: хоёулаа button элемент. Accessibility: accessible name ашигладаг. UI өөрчлөлтөд тэсвэртэй: ID, class, DOM-ийн гүн өөрчлөгдсөн ч ажиллах боломжтой. Maintainability: CSS selector-оос илүү ойлгомжтой.

### 3. Playwright TypeScript код

```ts
import { test, expect } from '@playwright/test';

test('Нэвтрэх товчийг self-healing locator ашиглан дарах', async ({ page }) => {
  await page.goto('/login');

  // Semantic locator: ID болон CSS class-аас хамаарахгүй
  const loginButton = page.getByRole('button', {
    name: 'Нэвтрэх',
    exact: true,
  });

  // Элемент ганцхан байгаа эсэхийг шалгах
  await expect(loginButton).toHaveCount(1);

  // Товч харагдаж, идэвхтэй болсон эсэхийг шалгах
  await expect(loginButton).toBeVisible();
  await expect(loginButton).toBeEnabled();

  // Нэвтрэх
  await loginButton.click();
});
```

### 4. Self-healing стратегийн зөвлөмж (товчилсон)

Локатор сонгох дараалал: getByRole() → getByLabel() → getByPlaceholder() → getByText() → CSS selector → XPath / DOM position.
Жинхэнэ self-healing framework: (1) эхний локатор амжилтгүй болсныг илрүүлэх, (2) DOM болон accessibility мэдээллээс боломжит локаторуудыг гаргах, (3) текст, role, type, байрлал зэргээр оноо тооцох, (4) нэг утгатай, өндөр итгэлцэлтэй локаторыг сонгох, (5) шалгаж тестийг үргэлжлүүлэх, (6) шинэ локаторыг тайлан болон логт бүртгэх.

Эцсийн дүгнэлт: page.getByRole('button', { name: 'Нэвтрэх', exact: true }) хамгийн зөв сонголт; автомат солих системд олон ижил нэртэй товч байж болох тул count === 1 шалгалтыг заавал хийх хэрэгтэй.

---

## Оюутны шийдвэр

- AI-ийн №1 сонголт (getByRole) нь лабын «семантик локатор» тесттэй яг ижил тул self-healing тестэд №2 нэр дэвшигчийг (`button[type="submit"]` + «Нэвтрэх» текст, 0.98) ашиглав — хоёр аргыг тус тусад нь харьцуулахын тулд.
- AI-ийн кодонд `page.goto('/login')` байсан — энэ төсөлд baseURL ч, /login зам ч байхгүй (AI-ийн зохиосон зүйл). `pageUrl(DEMO)`-ээр солив.
- AI-ийн санал болгосон `toHaveCount(1)` шалгалтыг (олон ижил товч байвал буруу элемент дарахаас сэргийлэх) хоёр тестэд үлдээв.

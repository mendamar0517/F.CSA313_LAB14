import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3 — self-healing: ChatGPT-ийн demo-v2 DOM-оос санал болгосон локатор (prompts/ajil3.md).
// AI-ийн №1 сонголт getByRole нь доорх семантик тесттэй давхцах тул №2 нэр дэвшигчийг
// (итгэлцэл 0.98: button төрөл + submit + «Нэвтрэх» текст таарсан) "засагдсан" локатор болгон ашиглав.
// AI-ийн кодонд байсан page.goto('/login') нь энэ төсөлд байхгүй URL тул pageUrl(DEMO)-ээр солив.
test(`self-healing локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const loginButton = page.locator('button[type="submit"]').filter({ hasText: 'Нэвтрэх' });
  await expect(loginButton).toHaveCount(1);
  await loginButton.click();
});

// Ажил 3 — семантик локатор: хэрэглэгчийн харж буй үүрэг (role) ба нэрээр олно.
test(`семантик локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const loginButton = page.getByRole('button', { name: 'Нэвтрэх' });
  await expect(loginButton).toHaveCount(1);
  await loginButton.click();
});

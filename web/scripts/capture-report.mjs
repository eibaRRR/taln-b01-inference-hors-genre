import { chromium } from 'playwright';
import { mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const destination = new URL('../../figures/interface/', import.meta.url);
const site = process.env.B01_PREVIEW_URL || 'http://127.0.0.1:4174/';
const browser = await chromium.launch({ channel: process.env.PW_CHROMIUM ? undefined : 'chrome' });

async function capture(name, route, heading, prepare, mobile = false) {
  const page = await browser.newPage({
    viewport: mobile ? { width: 390, height: 844 } : { width: 1440, height: 1050 },
    deviceScaleFactor: 1.25,
    reducedMotion: 'reduce',
  });
  try {
    const response = await page.goto(new URL(route, site).href);
    if (!response?.ok()) throw new Error('Preview unavailable: ' + route);
    await page.getByRole('heading', { name: heading, level: 1 }).waitFor();
    await page.evaluate(() => document.fonts.ready);
    if (prepare) await prepare(page);
    await page.screenshot({ path: fileURLToPath(new URL(name + '.png', destination)) });
  } finally {
    await page.close();
  }
}

try {
  await mkdir(destination, { recursive: true });
  await capture('comparatif', '#comparatif', /Inférence hors genre/, async page => {
    await page.getByRole('button', { name: 'Mismatched', exact: true }).click();
  });
  await capture('cas', '#cas', 'Cas annotés', async page => {
    await page.getByRole('button', { name: /Les mêmes mots, un autre sens/ }).click();
    await page.getByRole('button', { name: /^eliminate,/i }).click();
  });
  await capture('rejet', '#rejet', 'Seuil de rejet', async page => {
    await page.getByRole('button', { name: 'Mismatched', exact: true }).click();
  });
  await capture('audit', '#audit', 'Audit des données');
  await capture('mobile', '#comparatif', /Inférence hors genre/, null, true);
} finally {
  await browser.close();
}

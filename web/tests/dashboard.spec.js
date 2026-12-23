import { test, expect } from '@playwright/test';

async function navigate(page, isMobile, name) {
  if (isMobile) await page.getByRole('button', { name: 'Ouvrir le menu' }).click();
  await page.getByRole('navigation').getByRole('link', { name, exact: true }).click();
}

test('compare both actual models and switch to mismatched genres', async ({ page, isMobile }) => {
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto('/');
  await expect(page.getByRole('heading', { name: /Inférence hors genre/ })).toBeVisible();
  await expect(page.getByText(/9\s815 paires évaluées/)).toBeVisible();
  await expect(page.getByRole('button', {name:/Administration:/})).toBeVisible();
  await page.getByRole('button', { name: 'Mismatched', exact: true }).click();
  await expect(page.getByText(/9\s832 paires évaluées/)).toBeVisible();
  await page.getByRole('button', { name:/Lettres:/ }).click();
  await expect(page.getByText(/IC 99,5 % de l’écart \(Bonferroni/)).toBeVisible();
  await page.getByRole('button', { name: 'Global', exact: true }).click();
  await expect(page.getByRole('button', {name:/Lettres:/})).not.toBeVisible();
  if(isMobile) expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(await page.evaluate(() => innerWidth));
  expect(errors).toEqual([]);
});

test('case reader shows measured word sensitivity and controlled quantity transitions', async ({ page }) => {
  await page.goto('/#cas');
  await page.getByRole('button', { name: /Les mêmes mots, un autre sens/ }).click();
  await expect(page.getByRole('heading', { name: 'Les mêmes mots, un autre sens' })).toBeVisible();
  await page.locator('.ink-token').first().click();
  await expect(page.getByText(/après retrait, la probabilité/)).toBeVisible();
  await page.getByRole('button', { name:'A · TF-IDF + logistique' }).click();
  await expect(page.getByText(/Sélectionnez un mot souligné/)).toBeVisible();
  await page.getByRole('button', { name:'Quantités', exact:true }).click();
  await expect(page.getByRole('heading', { name:'NUM-01' })).toBeVisible();
  await page.getByRole('button', { name:'Transformée' }).click();
  await expect(page.getByText('Thirteen people voted for the motion.')).toBeVisible();
  await expect(page.locator('.paper-heading').getByText('Contradiction')).toBeVisible();
});

test('rejection view updates outcomes by threshold and restores the frozen setting', async ({ page }) => {
  await page.goto('/#rejet');
  const slider=page.getByRole('slider', {name:/Seuil de probabilité/});
  const reset=page.getByRole('button', { name:'Revenir au seuil de calibration' });
  await expect(slider).toBeVisible();
  await expect(reset).toBeDisabled();
  const initial=await slider.getAttribute('aria-valuetext');
  await slider.press('End');
  await expect(slider).toHaveAttribute('aria-valuetext', /100\s?%/);
  await expect(reset).toBeEnabled();
  await reset.click();
  await expect(slider).toHaveAttribute('aria-valuetext', initial);
  await page.getByRole('button', { name:'A', exact:true }).click();
  await expect(reset).toBeDisabled();
});

test('audit lists source collisions and serves the revised PDF', async ({ page, isMobile, request }) => {
  await page.goto('/');
  await navigate(page, isMobile, 'Audit des données');
  await expect(page.getByRole('heading', { name:'Audit des données' })).toBeVisible();
  await page.getByText('Identifiants en collision').click();
  await expect(page.getByRole('row', {name:/16674e/})).toBeVisible();
  await expect(page.getByRole('link', {name:'Fiche et licences'})).toHaveAttribute('href', /huggingface\.co/);
  const report=page.getByRole('link', {name:/Rapport/});
  await expect(report).toHaveAttribute('download','RAPPORT.pdf');
  const pdfURL=await report.getAttribute('href');
  const response=await request.get(pdfURL);
  expect(response.ok()).toBe(true);
  expect((await response.body()).subarray(0,5).toString()).toBe('%PDF-');
});

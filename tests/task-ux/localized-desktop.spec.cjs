const { test, expect } = require('@playwright/test');
const { measure } = require('./contrast-helpers.cjs');
const { evidence } = require('./evidence-helpers.cjs');

test.use({ reducedMotion: 'reduce' });

// Only replace a text node in this test's page. Keep the original control,
// event handlers and any required marker. This is not a locale implementation.
async function longLabel(label, text, scale) {
  const metrics = await label.evaluate((el, { text, scale }) => {
    const node = [...el.childNodes].find(n => n.nodeType === Node.TEXT_NODE && n.textContent.trim());
    node.textContent = text + ' ';
    const before = parseFloat(getComputedStyle(el).fontSize);
    const root = document.documentElement;
    root.style.fontSize = parseFloat(getComputedStyle(root).fontSize) * scale + 'px';
    const range = document.createRange();
    range.selectNodeContents(el);
    const r = el.getBoundingClientRect();
    return {
      before, after: parseFloat(getComputedStyle(el).fontSize),
      lines: new Set([...range.getClientRects()].map(rect => Math.round(rect.top))).size,
      contained: r.left >= 0 && r.right <= innerWidth &&
        el.scrollWidth <= el.clientWidth && el.scrollHeight <= el.clientHeight,
    };
  }, { text, scale });
  expect(metrics.after).toBe(metrics.before * scale);
  expect(metrics.contained).toBe(true);
  if (scale === 1) expect(metrics.lines).toBeGreaterThan(1);
  return metrics;
}

async function tab(page, target, limit = 1) {
  // Native date controls may have several internal Tab stops.
  for (let i = 0; i < limit; i++) {
    await page.keyboard.press('Tab');
    if (await target.evaluate(el => document.activeElement === el)) break;
  }
  await expect(target).toBeFocused();
  expect(await target.evaluate(el => el.matches(':focus-visible'))).toBe(true);
}

async function focusEvidence(target) {
  await expect(target).toBeFocused();
  expect(await target.evaluate(el => {
    const r = el.getBoundingClientRect();
    return el.matches(':focus-visible') &&
      el.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2));
  })).toBe(true);
  const focus = await measure(target, 'focus');
  expect(focus.disposition, JSON.stringify(focus)).toBe('PASS');
  return focus;
}

async function noOverflow(page) {
  const overflow = await page.locator('html, .form-page, .order-results-pane')
    .evaluateAll(nodes => nodes.filter(n => n.scrollWidth > n.clientWidth).map(n => n.tagName + '.' + n.className));
  expect(overflow).toEqual([]);
}

for (const width of [320, 390, 1280]) {
  const desktop = width === 1280;
  const scale = desktop ? 2 : 1;

  test('localized orders ' + width, async ({ page }, info) => {
    await page.setViewportSize({ width, height: 844 });
    await page.goto('http://127.0.0.1:4178/orders');
    const label = 'Xóa tất cả bộ lọc và hiển thị lại toàn bộ danh sách đơn hàng';
    const metrics = await longLabel(page.getByRole('button', { name: 'Reset filters' }), label, scale);
    const reset = page.getByRole('button', { name: label, exact: true });
    const scope = page.locator(desktop ? '.desktop-table' : '.mobile-list');
    await expect(scope).toBeVisible();
    await expect(page.locator(desktop ? '.mobile-list' : '.desktop-table')).toBeHidden();
    if (desktop) await expect(scope.getByRole('columnheader')).toHaveCount(10);
    await noOverflow(page);

    const search = page.getByRole('textbox', { name: 'Search orders' });
    await tab(page, search, desktop ? 4 : 2);
    await page.keyboard.type('1002');
    await expect(page.locator('.result-count')).toHaveText('1 order shown');
    await tab(page, page.getByRole('combobox', { name: 'Status' }));
    await tab(page, page.getByRole('combobox', { name: 'Sort' }));
    await tab(page, reset);
    await tab(page, page.getByRole('button', { name: 'Export visible' }));
    const select = scope.getByRole('checkbox', { name: 'Select ORD-1002' });
    await tab(page, select);
    await page.keyboard.press('Space');
    await expect(select).toBeChecked();
    const focus = await focusEvidence(select);
    const screenshot = info.outputPath('selection.png');
    await page.screenshot({ path: screenshot });
    await page.keyboard.press('Shift+Tab');
    await page.keyboard.press('Shift+Tab');
    await expect(reset).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(search).toHaveValue('');
    await expect(scope.getByRole('checkbox')).toHaveCount(4);
    await expect(scope.getByRole('checkbox', { checked: true })).toHaveAccessibleName('Select ORD-1002');
    await noOverflow(page);
    await evidence(info, page, info.title, [{ metrics, focus, scale, selected: 'ORD-1002' }], {
      state: 'filters-reset', trigger: 'Vietnamese action; Tab, Space, reverse Tab and Enter',
      criterion: 'No page or pane overflow; visible selection focus; reset preserves only the selected order',
      artifactFiles: [screenshot],
    });
  });

  test('localized form ' + width, async ({ page }, info) => {
    await page.setViewportSize({ width, height: 844 });
    await page.goto('http://127.0.0.1:4181');
    const label = 'Lý do đề nghị và thông tin bổ sung để người phụ trách xem xét yêu cầu';
    const pickers = page.locator('.date-entry input[type=date]');
    await expect(pickers).toHaveCount(2);
    const pickerWidths = () => pickers.evaluateAll(nodes => nodes.map(el => el.getBoundingClientRect().width));
    const before = await pickerWidths();
    const metrics = await longLabel(page.locator('label[for="reason"]'), label, scale);
    const reason = page.getByRole('textbox', { name: label + ' *', exact: true });
    const start = page.locator('#startDate');
    const end = page.locator('#endDate');
    const a = await start.boundingBox();
    const b = await end.boundingBox();
    if (desktop) {
      expect(a.y).toBe(b.y);
      expect(a.x + a.width).toBeLessThan(b.x);
    } else {
      expect(a.y + a.height).toBeLessThan(b.y);
    }
    await noOverflow(page);

    await tab(page, page.locator('#requestType'));
    await tab(page, start);
    await page.keyboard.type('2026-10-12');
    await tab(page, end, 6);
    await page.keyboard.type('2026-10-14');
    await tab(page, reason, 6);
    await expect(page.locator('.derived-days')).toContainText('3 days (inclusive)');
    await expect(pickers.first()).toHaveValue('2026-10-12');
    await expect(pickers.last()).toHaveValue('2026-10-14');
    const after = await pickerWidths();
    if (desktop) {
      // A fixed-width native picker can lose the month/day despite no page overflow.
      after.forEach((width, i) => expect(width).toBeGreaterThanOrEqual(before[i] * scale));
    }
    const submit = async () => {
      await tab(page, page.locator('#file'));
      await tab(page, page.getByRole('button', { name: 'Submit request' }));
      const response = page.waitForResponse(r => r.url().endsWith('/api/request') && r.request().method() === 'POST');
      await page.keyboard.press('Enter');
      return (await response).status();
    };
    expect(await submit()).toBe(422);
    await expect(reason).toHaveAttribute('aria-invalid', 'true');
    await expect(reason).toHaveAccessibleDescription('Reason is required');
    const focus = await focusEvidence(reason);
    await noOverflow(page);
    const screenshot = info.outputPath('validation.png');
    await page.screenshot({ path: screenshot });
    const value = 'Cần sắp xếp lại lịch làm việc.';
    await page.keyboard.insertText(value);
    await expect(reason).toHaveAttribute('aria-invalid', 'false');
    await expect(reason).toHaveAccessibleDescription('');
    await expect(start).toHaveValue('2026-10-12');
    await expect(end).toHaveValue('2026-10-14');
    expect(await submit()).toBe(200);
    await expect(page.locator('.receipt-banner')).toHaveText('Submitted: REQ-2026-001');
    await expect(reason).toHaveValue(value);
    await noOverflow(page);
    await evidence(info, page, info.title, [{ metrics, focus, scale, pickerWidths: { before, after }, response: [422, 200] }], {
      state: 'corrected-request', trigger: 'Vietnamese label; Tab, type ISO dates, Enter, correct reason, resubmit',
      criterion: 'Date layout, visible invalid-field focus, accessible error and preserved values through success',
      artifactFiles: [screenshot],
    });
  });
}

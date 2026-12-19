const { test, expect } = require("@playwright/test");

async function fits(page) {
  await page.evaluate(() => document.fonts.ready);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth - innerWidth,
    ),
  ).toBeLessThanOrEqual(0);
}

for (const width of [1440, 375]) {
  test("resident and staff journey at " + width + "px", async ({ page }) => {
    test.setTimeout(120000);
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/");
    await page.waitForSelector("html[data-ready]");
    await page.locator("[data-language=ur]").click();
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    await expect(page.locator("h1")).toContainText("مسئلہ");
    await fits(page);

    if (width < 760) {
      await page.locator(".menu-popover summary").click();
      await expect(
        page.locator('.menu-popover a[href="/demo/staff"]'),
      ).toBeVisible();
      await page.keyboard.press("Escape");
      const nav = page.locator(".menu-popover nav");
      const toggle = page.locator(".menu-popover summary");
      await expect(nav).toBeHidden();
      await expect(toggle).toBeFocused();
      await toggle.click();
      await page.locator(".privacy-line").click();
      await expect(nav).toBeHidden();
      await toggle.click();
      await page.locator(".hero-actions a").first().focus();
      await expect(nav).toBeHidden();
    }
    const ready = page.waitForResponse(
      (response) =>
        new URL(response.url()).pathname === "/api/session" && response.ok(),
    );
    await page.locator('.hero-actions a[href="/demo/submit"]').click();
    await page.waitForURL("**/demo/submit");
    await ready;
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    const title = "Fictional missed pickup " + width;
    await page.locator("#title").fill(title);
    await page
      .locator("#description")
      .fill("Fictional waste remained outside a demo park.");
    await page.locator("[data-language=en]").click();
    await expect(page.locator("#title")).toHaveValue(title);
    await fits(page);
    await page.locator("#complaint-form button[type=submit]").click();
    const receipt = page.locator("#receipt input");
    await expect(receipt).toHaveValue(/^DEMO-[A-F0-9]{24}$/i);
    const number = await receipt.inputValue();

    await page.goto("/demo/staff");
    await page.waitForSelector("html[data-ready]");
    await page.locator("[data-language=ur]").click();
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    await page.locator("#staff-key").fill(process.env.TEST_ACCESS);
    await page.locator("#staff-login button[type=submit]").click();
    const row = page.locator("#staff-records tr").filter({ hasText: number });
    await expect(page.locator("#analytics")).toBeVisible();
    await row.locator("button").click();
    await page
      .locator("#assigned-team")
      .selectOption({ value: "Waste Collection Demo Team" });
    await page
      .locator("#assignment-note")
      .fill("Demo team for fictional pickup");
    await fits(page);
    await page.locator("#assignment-form button").click();
    await expect(page.locator("#assignment-form")).toBeHidden();
    await row.locator("button").click();
    await page.locator("#status-note").fill("Fictional review has started");
    await page.locator("#status-form button").click();
    await expect(page.locator("#staff-saved")).not.toBeEmpty();
    await page.locator("#staff-lock").click();
    await expect(page.locator("#analytics")).toBeHidden();

    await page.goto("/demo/track");
    await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
    await page.locator("#tracking").fill(number);
    await page.locator("#track-form button").click();
    const history = page.locator("#tracking-result");
    await expect(history).toContainText("Fictional review has started");
    await fits(page);
    await page.locator("[data-language=en]").click();
    await expect(history).toContainText("Waste Collection Demo Team");
    await expect(history).toContainText("In review");
    await fits(page);
    expect(errors).toEqual([]);
  });
}

test("mobile research navigation works without the optional NYC snapshot", async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 740 });
  await page.goto("/");
  await page.locator("[data-language=ur]").click();
  await page.locator(".menu-popover summary").click();
  await page.locator('.menu-popover a[href="/research"]').click();
  await page.waitForURL("**/research");
  const notice = page.locator("#notice");
  await expect(notice).toContainText("مقامی ریکارڈ موجود نہیں");
  await expect(page.locator("#filters")).toBeHidden();
  await expect(page.locator("#review")).toBeHidden();
  await fits(page);
  await page.locator("[data-language=en]").click();
  await expect(notice).toContainText("No local snapshot");
  await page.locator('main a[href="/demo"]').click();
  await expect(page.locator(".hero-actions")).toBeVisible();
});

const { test, expect } = require("@playwright/test");

test("submit, track in Urdu and find the same report in staff analytics", async ({
  page,
}) => {
  test.setTimeout(90000);
  const errors = [];
  page.on("pageerror", (error) => errors.push(error.message));
  const session = page.waitForResponse(
    (response) =>
      new URL(response.url()).pathname === "/api/session" && response.ok(),
  );
  await page.goto("/demo/submit");
  await session;
  await page.locator("#title").fill("Fictional collection missed");
  await page
    .locator("#description")
    .fill("Demo waste remains beside the fictional gate.");
  await page.locator("#complaint-form button[type=submit]").click();
  const receipt = page.locator("#receipt input");
  await expect(receipt).toHaveValue(/^DEMO-[A-F0-9]{24}$/i);
  const number = await receipt.inputValue();

  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/demo/track");
  await page.waitForSelector("html[data-ready]");
  await page.locator("[data-language=ur]").click();
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await page.locator("#tracking").fill(number);
  await page.locator("#track-form button").click();
  await expect(page.locator("#tracking-result")).toContainText(
    "Fictional collection missed",
  );

  await page.goto("/demo/staff");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await page.locator("[data-language=en]").click();
  await page.locator("#staff-key").fill(process.env.TEST_ACCESS);
  await page.locator("#staff-login button[type=submit]").click();
  await expect(page.locator("#staff-records")).toContainText(number);
  await expect(page.locator("#analytics")).toBeVisible();
  // Simulate the page being saved in the browser's back/forward cache.
  await page.evaluate(() =>
    window.dispatchEvent(
      new PageTransitionEvent("pagehide", { persisted: true }),
    ),
  );
  await expect(page.locator("#analytics")).toBeHidden();
  await expect(page.locator("#staff-records")).toBeEmpty();
  await expect(page.locator("#staff-key")).toHaveValue("");
  await page.locator("#staff-key").fill(process.env.TEST_ACCESS);
  await page.locator("#staff-login button[type=submit]").click();
  await expect(page.locator("#analytics")).toBeVisible();
  await page.locator("#staff-lock").click();
  await expect(page.locator("#analytics")).toBeHidden();
  expect(errors).toEqual([]);
});

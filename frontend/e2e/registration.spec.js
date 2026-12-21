const { test, expect } = require("@playwright/test");

test("optional signup, Urdu feedback and guest fallback", async ({ page }) => {
  test.setTimeout(90000);
  await page.goto("/");
  await page.locator('a[href="/register"]').click();
  await page.waitForSelector("html[data-ready]");
  const email = page.locator("#signup-email");
  const password = page.locator("#signup-password");
  const submit = page.locator("#signup-form button");
  await email.fill("resident@example.org");
  await password.fill("x".repeat(129));
  await submit.click();
  await expect(page.locator("#demo-error")).toContainText("15 to 128");
  await expect(password).toHaveValue("x".repeat(129));
  await password.fill("a fictional passphrase");
  await submit.click();
  // The browser test server deliberately has no database credential.
  await expect(page.locator("#demo-error")).toContainText("unavailable");
  await expect(password).toHaveValue("");
  await page.setViewportSize({ width: 375, height: 812 });
  await page.locator("[data-language=ur]").click();
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.locator("h1")).toContainText("شہری");
  await expect(email).toHaveValue("resident@example.org");
  await page.route("**/api/auth/register", async (route) => {
    const request = route.request();
    expect(request.method()).toBe("POST");
    expect(Object.keys(request.postDataJSON()).sort()).toEqual(["email", "password"]);
    expect(request.headers()["x-review-token"]).toBeTruthy();
    await route.fulfill({ status: 202, json: { status: "accepted" } });
  });
  await password.fill("صرف جانچ کے لیے فرضی پاس ورڈ" + "🔐".repeat(60));
  await submit.click();
  await expect(page.locator("#signup-result")).toContainText("درخواست");
  await expect(password).toHaveValue("");
  await expect(email).toHaveValue("");
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await page.locator('main a[href="/demo/submit"]').click();
  await expect(page.locator("#complaint-form")).toBeVisible();
});

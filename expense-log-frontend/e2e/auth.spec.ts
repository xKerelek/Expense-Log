import { expect, test } from "@playwright/test";

test("user can register and log in", async ({ page }) => {
    const username = `user_${Date.now()}`;

    await page.goto("/");
    await page.getByLabel("Nazwa użytkownika").fill(username);
    await page.getByLabel("Hasło").fill("BezpieczneHaslo123");
    await page.getByRole("button", { name: "Zarejestruj" }).click();

    await expect(page.getByText("Konto utworzone")).toBeVisible();

    await page.getByRole("button", { name: "Zaloguj" }).click();
    await expect(page.getByRole("button", { name: "Wyloguj" })).toBeVisible();
});
import { defineConfig } from "@playwright/test";

export default defineConfig({
    testDir: "./e2e",
    use: {
        baseURL: "http://localhost:5173",
    },
    webServer: [
        {
            command: ".venv/bin/uvicorn app.main:app --port 8000",
            cwd: "../expense-log-backend",
            url: "http://127.0.0.1:8000/api/health",
            reuseExistingServer: !process.env.CI,
        },
        {
            command: "npm run dev -- --port 5173",
            url: "http://localhost:5173",
            reuseExistingServer: !process.env.CI,
        },
    ],
});
import { useEffect, useState } from "react";
import type { ReactNode } from "react";
import { useTranslation } from "react-i18next";

const HEALTH_URL = "/api/health";
const RETRY_DELAY_MS = 3000;
const STARTING_TIMEOUT_MS = 10 * 60 * 1000;
const UNREACHABLE_TIMEOUT_MS = 60 * 1000;

type ServerStatus = "checking" | "starting" | "ready" | "startFailed" | "unreachable";

type HealthResult = "ready" | "starting" | "startFailed" | "unreachable";

async function checkHealth(): Promise<HealthResult>
{
    try {
        const response = await fetch(HEALTH_URL, {
            credentials: "same-origin",
            cache: "no-store",
        });

        // The backend always answers 200, the state is in the body
        if (!response.ok)
            return "unreachable";

        const data: { status?: unknown } = await response.json();
        if (data.status === "ready")
            return "ready";
        if (data.status === "starting")
            return "starting";
        if (data.status === "error")
            return "startFailed";
        return "unreachable";
    }
    catch {
        return "unreachable";
    }
}

function wait(ms: number): Promise<void>
{
    return new Promise((resolve) => setTimeout(resolve, ms));
}

export default function ServerStatusGate({ children }: { children: ReactNode })
{
    const { t } = useTranslation();
    const [status, setStatus] = useState<ServerStatus>("checking");
    const [attempt, setAttempt] = useState(0);

    useEffect(() => {
        let active = true;

        async function pollHealth() {
            const startedAt = Date.now();
            let unreachableSince: number | null = null;

            while (active) {
                const result = await checkHealth();
                if (!active)
                    return;

                if (result === "ready" || result === "startFailed") {
                    setStatus(result);
                    return;
                }

                if (result === "unreachable") {
                    unreachableSince ??= Date.now();
                    if (Date.now() - unreachableSince >= UNREACHABLE_TIMEOUT_MS) {
                        setStatus("unreachable");
                        return;
                    }
                }
                else {
                    unreachableSince = null;
                    if (Date.now() - startedAt >= STARTING_TIMEOUT_MS) {
                        setStatus("startFailed");
                        return;
                    }
                }

                setStatus("starting");
                await wait(RETRY_DELAY_MS);
            }
        }

        pollHealth();

        return () => {active = false};
    }, [attempt]);

    if (status === "ready")
        return <>{children}</>;

    if (status === "checking")
        return null;

    if (status === "starting") {
        return (
            <div className="flex min-h-screen flex-col items-center justify-center gap-4 bg-page px-4 text-center font-sans text-ink">
                <div aria-hidden="true"
                    className="h-10 w-10 animate-spin rounded-full border-4 border-outline border-t-accent motion-reduce:animate-none"
                />
                <div role="status" aria-live="polite" className="flex flex-col gap-1">
                    <p className="font-medium">{t("server.starting")}</p>
                    <p className="text-sm opacity-70">{t("server.startingHint")}</p>
                </div>
            </div>
        );
    }

    return (
        <div className="flex min-h-screen flex-col items-center justify-center gap-3 bg-page px-4 text-center font-sans text-ink">
            <p role="alert">{t(status === "startFailed" ? "server.startFailed" : "server.unreachable")}</p>
            <button type="button"
                onClick={() => {
                    setStatus("checking");
                    setAttempt((value) => value + 1);
                }}
                className="rounded border border-outline bg-surface px-4 py-2 text-ink
                    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
            >
                {t("server.retry")}
            </button>
        </div>
    );
}

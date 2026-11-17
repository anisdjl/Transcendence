import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

import FriendCard from "../components/FriendCard";
import type { StudentFriend, StudentPublic } from "../types/friends";

const buttonClass = `inline-flex min-h-10 items-center justify-center rounded border border-outline bg-surface px-4 py-2
                    text-sm font-medium text-ink focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`

export default function FriendsPage()
{
    const { t } = useTranslation();
    const navigate = useNavigate();
    const { clearSession } = useAuth();

    const [friends, setFriends] = useState<StudentFriend[]>([]);
    const [others, setOthers] = useState<StudentPublic[]>([]);
    const [loading, setLoading] = useState(true);
    const [errorStatus, setErrorStatus] = useState<number | null>(null);
    const [reloadCount, setReloadCount] = useState(0);
    const [pendingId, setPendingId] = useState<number | null>(null);
    const [actionFailed, setActionFailed] = useState(false);

    const handleUnauthorized = useCallback(() => {
        clearSession();
        navigate("/login", { replace: true, state: { from: "/friends" } });
    }, [clearSession, navigate]);

    useEffect(() => {
        const controller = new AbortController();

        async function loadLists()
        {
            try {
                const [friendsResponse, othersResponse] = await Promise.all([
                    fetch("/api/friends", { credentials: "same-origin", signal: controller.signal }),
                    fetch("/api/friends/others", { credentials: "same-origin", signal: controller.signal }),
                ]);

                if (controller.signal.aborted) return;

                if (friendsResponse.status === 401 || othersResponse.status === 401)
                {
                    handleUnauthorized();
                    return;
                }

                const failed = !friendsResponse.ok ? friendsResponse : !othersResponse.ok ? othersResponse : null;
                if (failed)
                {
                    setErrorStatus(failed.status);
                    setLoading(false);
                    return;
                }

                const [friendsData, othersData] = await Promise.all([
                    friendsResponse.json(),
                    othersResponse.json(),
                ]);

                if (controller.signal.aborted) return;

                if (!Array.isArray(friendsData) || !Array.isArray(othersData))
                    throw new Error("Invalid friends response");

                setFriends(friendsData);
                setOthers(othersData);
                setErrorStatus(null);
                setLoading(false);
            }
            catch {
                if (!controller.signal.aborted)
                {
                    setErrorStatus(0);
                    setLoading(false);
                }
            }
        }

        loadLists();

        return () => controller.abort();
    }, [reloadCount, handleUnauthorized]);

    async function toggleFriendship(id: number, isFriend: boolean)
    {
        if (pendingId !== null) return;

        setPendingId(id);
        setActionFailed(false);

        try {
            const response = await fetch(`/api/friends/${id}`, {
                method: isFriend ? "DELETE" : "POST",
                credentials: "same-origin",
            });

            if (response.status === 401)
            {
                handleUnauthorized();
                return;
            }

            // 404 / 409: our lists are out of date, the reload below fixes them.
            if (!response.ok && response.status !== 404 && response.status !== 409)
                setActionFailed(true);
        }
        catch {
            setActionFailed(true);
        }
        finally {
            setPendingId(null);
            setReloadCount(current => current + 1);
        }
    }

    function renderList<T extends StudentFriend | StudentPublic>(items: T[], emptyKey: string)
    {
        if (items.length === 0)
        {
            return (
                <p className="rounded-lg border border-outline bg-surface px-4 py-10 text-center text-muted">
                    {t(emptyKey)}
                </p>
            );
        }

        return (
            <ul className="flex min-w-0 flex-col gap-3">
                {items.map(student => (
                    <li key={student.id}>
                        <FriendCard student={student}
                            pending={pendingId === student.id}
                            disabled={pendingId !== null}
                            onAction={id => toggleFriendship(id, student.is_friend)} />
                    </li>
                ))}
            </ul>
        );
    }

    return (
        <>
            <header className="mb-6">
                <h1 className="text-3xl font-semibold">
                    {t("pages.friends")}
                </h1>
            </header>

            {actionFailed && (
                <p role="alert" className="mb-4 text-sm text-ink">
                    {t("friends.actionError")}
                </p>
            )}

            {loading ? (
                <p role="status">
                    {t("friends.loading")}
                </p>
            ) : errorStatus !== null ? (
                <div className="flex flex-col items-start gap-3">
                    <p role="alert">
                        {t(errorStatus === 403 ? "friends.forbidden" : "friends.loadError")}
                    </p>

                    {errorStatus !== 403 && (
                        <button type="button" className={buttonClass}
                            onClick={() => setReloadCount(current => current + 1)}>
                            {t("friends.retry")}
                        </button>
                    )}
                </div>
            ) : (
                <div className="grid min-w-0 grid-cols-1 gap-6 lg:grid-cols-2">
                    <section className="flex min-w-0 flex-col gap-4" aria-labelledby="my-friends-title">
                        <h2 id="my-friends-title" className="text-xl font-semibold">
                            {t("friends.myFriends")}
                            <span className="ml-2 text-sm font-normal text-muted">({friends.length})</span>
                        </h2>
                        {renderList(friends, "friends.emptyFriends")}
                    </section>

                    <section className="flex min-w-0 flex-col gap-4" aria-labelledby="other-users-title">
                        <h2 id="other-users-title" className="text-xl font-semibold">
                            {t("friends.others")}
                            <span className="ml-2 text-sm font-normal text-muted">({others.length})</span>
                        </h2>
                        {renderList(others, "friends.emptyOthers")}
                    </section>
                </div>
            )}
        </>
    );
}

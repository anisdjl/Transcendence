import { useCallback, useEffect, useState } from "react";
import { Link, Navigate, useNavigate, useParams } from "react-router";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

import StudentAvatar from "../components/StudentAvatar";
import { FriendStatus } from "../components/FriendCard";
import { roleLabel } from "../utils/roleLabel";
import type { StudentProfileView } from "../types/friends";

const buttonClass = `inline-flex min-h-10 items-center justify-center rounded border border-outline bg-surface px-4 py-2
                    text-sm font-medium text-ink enabled:hover:bg-subtle disabled:cursor-not-allowed disabled:opacity-60
                    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`

export default function StudentProfilePage()
{
    const { t } = useTranslation();
    const navigate = useNavigate();
    const { user, clearSession } = useAuth();
    const { studentId } = useParams();
    const id = Number(studentId);
    const validId = Number.isInteger(id) && id > 0;

    const [student, setStudent] = useState<StudentProfileView | null>(null);
    const [loading, setLoading] = useState(true);
    const [errorStatus, setErrorStatus] = useState<number | null>(null);
    const [reloadCount, setReloadCount] = useState(0);
    const [pending, setPending] = useState(false);
    const [actionFailed, setActionFailed] = useState(false);

    const handleUnauthorized = useCallback(() => {
        clearSession();
        navigate("/login", { replace: true, state: { from: `/students/${studentId}` } });
    }, [clearSession, navigate, studentId]);

    useEffect(() => {
        if (!validId) return;

        const controller = new AbortController();

        async function loadStudent()
        {
            try {
                const response = await fetch(`/api/students/${id}`, {
                    credentials: "same-origin",
                    signal: controller.signal,
                });

                if (controller.signal.aborted) return;

                if (response.status === 401)
                {
                    handleUnauthorized();
                    return;
                }

                if (!response.ok)
                {
                    setErrorStatus(response.status);
                    setLoading(false);
                    return;
                }

                const data: StudentProfileView = await response.json();

                if (controller.signal.aborted) return;

                setStudent(data);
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

        loadStudent();

        return () => controller.abort();
    }, [id, validId, reloadCount, handleUnauthorized]);

    async function toggleFriendship()
    {
        if (!student || pending) return;

        setPending(true);
        setActionFailed(false);

        try {
            const response = await fetch(`/api/friends/${student.id}`, {
                method: student.is_friend ? "DELETE" : "POST",
                credentials: "same-origin",
            });

            if (response.status === 401)
            {
                handleUnauthorized();
                return;
            }

            if (!response.ok && response.status !== 404 && response.status !== 409)
                setActionFailed(true);
        }
        catch {
            setActionFailed(true);
        }
        finally {
            setPending(false);
            // Reload: the backend sends the friend or the public version of the profile.
            setReloadCount(current => current + 1);
        }
    }

    if (user?.student_profile?.id === id)
        return <Navigate to="/profile" replace />;

    if (!validId || errorStatus === 404)
    {
        return (
            <section className="flex flex-col items-start gap-3">
                <p role="alert">{t("studentProfile.notFound")}</p>
                <Link to="/friends" className={buttonClass}>{t("studentProfile.back")}</Link>
            </section>
        );
    }

    if (loading)
        return <p role="status">{t("studentProfile.loading")}</p>;

    if (errorStatus !== null || !student)
    {
        return (
            <section className="flex flex-col items-start gap-3">
                <p role="alert">
                    {t(errorStatus === 403 ? "friends.forbidden" : "studentProfile.loadError")}
                </p>
                {errorStatus !== 403 && (
                    <button type="button" className={buttonClass}
                        onClick={() => setReloadCount(current => current + 1)}>
                        {t("friends.retry")}
                    </button>
                )}
            </section>
        );
    }

    return (
        <section className="flex w-full max-w-3xl flex-col gap-6">
            <header className="flex flex-col items-center gap-3 rounded-lg border border-outline bg-surface p-6 text-center">
                <StudentAvatar url={student.profile_picture_url} login={student.login} size="lg" />

                <div className="flex flex-col items-center gap-1">
                    <h1 className="break-all text-2xl font-semibold">{student.login}</h1>
                    <span className="text-sm text-muted">{roleLabel(student.role, t)}</span>
                    {student.is_friend && <FriendStatus friendId={student.id} status={student.status} />}
                </div>

                <button type="button" className={buttonClass} disabled={pending}
                    aria-busy={pending} onClick={toggleFriendship}>
                    {t(student.is_friend ? "friends.remove" : "friends.add")}
                </button>

                {actionFailed && (
                    <p role="alert" className="text-sm text-ink">{t("friends.actionError")}</p>
                )}
            </header>

            <dl className="grid grid-cols-1 gap-6 rounded-lg border border-outline bg-surface p-4 sm:grid-cols-2 sm:p-6">
                <ProfileField label={t("profile.firstName")} value={student.first_name} />
                <ProfileField label={t("profile.lastName")} value={student.last_name} />
                <ProfileField label={t("studentProfile.campus")} value={student.campus} />
                {student.is_friend && (
                    <ProfileField label={t("studentProfile.level")} value={String(student.level)} />
                )}
                {student.bio && (
                    <div className="sm:col-span-2">
                        <ProfileField label={t("studentProfile.bio")} value={student.bio} />
                    </div>
                )}
            </dl>

            {!student.is_friend && (
                <p className="text-sm text-muted">{t("studentProfile.addToSeeMore")}</p>
            )}
        </section>
    );
}

function ProfileField({ label, value }: { label: string; value: string })
{
    return (
        <div>
            <dt className="text-sm text-muted">{label}</dt>
            <dd className="mt-1 whitespace-pre-line break-words font-medium">{value}</dd>
        </div>
    );
}

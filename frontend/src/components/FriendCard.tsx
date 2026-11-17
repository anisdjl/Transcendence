import { Link } from "react-router";
import { useTranslation } from "react-i18next";
import StudentAvatar from "./StudentAvatar";
import { roleLabel } from "../utils/roleLabel";
import type { StudentFriend, StudentPublic } from "../types/friends";

type FriendCardProps = {
    student: StudentFriend | StudentPublic;
    pending: boolean;
    disabled: boolean;
    onAction: (id: number) => void;
};

const buttonClass = `inline-flex min-h-10 shrink-0 items-center justify-center rounded border border-outline bg-surface px-3 py-2
    text-sm font-medium text-ink enabled:hover:bg-subtle disabled:cursor-not-allowed disabled:opacity-60
    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

export default function FriendCard({ student, pending, disabled, onAction }: FriendCardProps)
{
    const { t } = useTranslation();
    const isFriend = student.is_friend;

    return (
        <article className="flex min-w-0 items-center gap-3 rounded-lg border border-outline bg-surface p-3">
            <StudentAvatar url={student.profile_picture_url} login={student.login} />

            <div className="flex min-w-0 flex-1 flex-col gap-0.5">
                <Link to={`/students/${student.id}`}
                    className="truncate font-medium text-ink hover:underline focus-visible:outline-2 focus-visible:outline-accent">
                    {student.login}
                </Link>
                <span className="truncate text-xs text-muted">
                    {roleLabel(student.role, t)}
                </span>
                {isFriend && <FriendStatus status={student.status} />}
            </div>

            <button type="button" className={buttonClass} disabled={disabled}
                aria-busy={pending} onClick={() => onAction(student.id)}>
                {t(isFriend ? "friends.remove" : "friends.add")}
            </button>
        </article>
    );
}

export function FriendStatus({ status }: { status: "online" | "offline" })
{
    const { t } = useTranslation();

    return (
        <span className="flex items-center gap-1.5 text-xs text-muted">
            <span aria-hidden="true"
                className={`size-2 rounded-full ${status === "online" ? "bg-primary" : "bg-outline"}`} />
            {t(status === "online" ? "friends.online" : "friends.offline")}
        </span>
    );
}

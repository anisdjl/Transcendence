type StudentAvatarProps = {
    url: string | null;
    login: string;
    size?: "sm" | "lg";
};

export default function StudentAvatar({ url, login, size = "sm" }: StudentAvatarProps)
{
    const sizeClass = size === "lg" ? "size-28 rounded-xl text-3xl" : "size-12 rounded-lg text-base";

    if (url)
    {
        return (
            <img src={url} alt="" className={`${sizeClass} shrink-0 object-cover bg-subtle`} />
        );
    }

    return (
        <span aria-hidden="true"
            className={`${sizeClass} flex shrink-0 items-center justify-center bg-tint font-semibold uppercase text-accent`}>
            {login.slice(0, 2)}
        </span>
    );
}

import type { TFunction } from "i18next";

export function roleLabel(role: string, t: TFunction): string
{
    if (role === "student" || role === "staff" || role === "admin")
        return t(`roles.${role}`);
    return role;
}

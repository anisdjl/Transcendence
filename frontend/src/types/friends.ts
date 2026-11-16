// Interfaces TS for friends
export type StudentPublic = {
    id: number;
    user_id: number;
    login: string;
    role: string;
    first_name: string;
    last_name: string;
    bio: string | null;
    campus: string;
    profile_picture_url: string | null;
    is_friend: false;
};

export type StudentFriend = Omit<StudentPublic, "is_friend"> & {
    level: string | number;
    status: "online" | "offline";
    is_friend: true;
};

export type StudentProfileView = StudentFriend | StudentPublic;

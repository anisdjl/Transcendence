export type ServerMessage =
  | { type: "snapshot"; online: number[] }
  | {
      type: "status";
      friend_id: number;
      status: "online" | "offline";
      timestamp: string;
    }
  | { type: "pong" };

export interface PresenceContextValue {
  online: Set<number>;
  connected: boolean;
}

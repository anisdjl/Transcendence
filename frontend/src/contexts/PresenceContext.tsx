import { createContext, useContext, useEffect, useRef, useState } from "react";
import type { ReactNode } from "react";
import { useAuth } from "./AuthContext";
import type { ServerMessage, PresenceContextValue } from "../types/presence";

const PING_INTERVAL_MS = 25000;
const PONG_TIMEOUT_MS = 10000;
const BACKOFF_START_MS = 1000;
const BACKOFF_MAX_MS = 30000;
const NO_RECONNECT_CODES = [1008, 1003, 1009];

const PresenceContext = createContext<PresenceContextValue | null>(null);

export function PresenceProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth();

  const [online, setOnline] = useState<Set<number>>(() => new Set());
  const [connected, setConnected] = useState(false);

  const socketRef = useRef<WebSocket | null>(null);
  const pingTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const pongTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const reconnectTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const backoffRef = useRef(BACKOFF_START_MS);

  function clearTimers() {
    if (pingTimerRef.current !== null) {
      clearInterval(pingTimerRef.current);
      pingTimerRef.current = null;
    }
    if (pongTimeoutRef.current !== null) {
      clearTimeout(pongTimeoutRef.current);
      pongTimeoutRef.current = null;
    }
    if (reconnectTimerRef.current !== null) {
      clearTimeout(reconnectTimerRef.current);
      reconnectTimerRef.current = null;
    }
  }

  useEffect(() => {
    // Runs on login (user.id appears) and again whenever user.id or user.role changes.
    // Guard: no socket when logged out, or for staff/admin (the backend would answer 403).
    if (!user || user.role !== "student") return;
    let stopped = false;

    function sendPing(socket: WebSocket) {
      if (socket.readyState !== WebSocket.OPEN) return;
      socket.send(JSON.stringify({ type: "ping" }));

      if (pongTimeoutRef.current !== null) clearTimeout(pongTimeoutRef.current);
      pongTimeoutRef.current = setTimeout(() => {
        socket.close(4001, "pong timeout");
      }, PONG_TIMEOUT_MS);
    }

    function connect() {
      if (stopped === true) return;
      const socket = new WebSocket(`wss://${location.host}/api/ws-secure`);
      socketRef.current = socket;

      socket.onopen = () => {
        backoffRef.current = BACKOFF_START_MS;
        sendPing(socket);
        pingTimerRef.current = setInterval(() => {
          sendPing(socket);
        }, PING_INTERVAL_MS);
      };

      socket.onmessage = (event) => {
        let msg: ServerMessage;
        try {
          msg = JSON.parse(event.data);
        } catch {
          return;
        }

        switch (msg.type) {
          case "snapshot":
            setOnline(new Set(msg.online));
            setConnected(true);
            break;
          case "status": {
            const friendId = msg.friend_id;
            const isOnline = msg.status === "online";
            setOnline((prev) => {
              const next = new Set(prev);
              if (isOnline) next.add(friendId);
              else next.delete(friendId);
              return next;
            });
            break;
          }
          case "pong":
            if (pongTimeoutRef.current !== null) {
              clearTimeout(pongTimeoutRef.current);
              pongTimeoutRef.current = null;
            }
            break;
        }
      };

      socket.onerror = () => {
        console.warn("presence websocket error");
      };

      socket.onclose = (event) => {
        if (stopped === true) return;
        clearTimers();
        setConnected(false);

        if (NO_RECONNECT_CODES.includes(event.code)) {
          console.error(
            "presence websocket closed, not reconnecting:",
            event.code,
            event.reason,
          );
          return;
        }
        reconnectTimerRef.current = setTimeout(connect, backoffRef.current);
        backoffRef.current = Math.min(backoffRef.current * 2, BACKOFF_MAX_MS);
      };
    }

    connect();

    return () => {
      // Logout -> user becomes null -> user?.id changes -> this cleanup runs and closes the socket
      stopped = true;
      clearTimers();
      socketRef.current?.close(1000);
      socketRef.current = null;
      setOnline(new Set());
      setConnected(false);
    };
  }, [user?.id, user?.role]);

  return (
    <PresenceContext.Provider value={{ online, connected }}>
      {children}
    </PresenceContext.Provider>
  );
}

export function useFriendsPresence() {
  const context = useContext(PresenceContext);

  if (context === null)
    throw new Error("useFriendsPresence must be used inside PresenceProvider");

  return context;
}

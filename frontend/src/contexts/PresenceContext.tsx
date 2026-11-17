import {createContext, useContext, useEffect, useRef, useState} from "react";
import type {ReactNode} from "react";
import { useAuth } from "./AuthContext";
import type { ServerMessage, PresenceContextValue } from "../types/presence";

const PING_INTERVAL_MS = 25000
const PONG_TIMEOUT_MS = 10000
const BACKOFF_START_MS = 1000
const BACKOFF_MAX_MS = 30000
const NO_RECONNECT_CODES = [1008, 1003, 1009]

type PresenceContextValue = {
    status: "online" | "offline";
}

const PresenceContext = createContext<PresenceContextValue | null>(null);


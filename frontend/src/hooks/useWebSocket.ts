import { useEffect, useRef, useState } from "react";

export type WebSocketStatus = "connecting" | "open" | "closed";

interface UseWebSocketOptions<T> {
  onMessage?: (data: T) => void;
  reconnectAttempts?: number;
  reconnectInterval?: number; // ms
}

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

// Derive WS URL from HTTP Base URL
const wsBaseUrl = API_BASE_URL
  .replace(/^http:\/\//, "ws://")
  .replace(/^https:\/\//, "wss://");

export function useWebSocket<T = any>(
  path: string,
  options: UseWebSocketOptions<T> = {}
) {
  const { onMessage, reconnectAttempts = 5, reconnectInterval = 3000 } = options;
  const [status, setStatus] = useState<WebSocketStatus>("closed");
  const wsRef = useRef<WebSocket | null>(null);
  const attemptsRef = useRef(0);
  const onMessageRef = useRef(onMessage);

  // Keep callback ref updated to avoid stale closures
  useEffect(() => {
    onMessageRef.current = onMessage;
  }, [onMessage]);

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>;
    const url = `${wsBaseUrl}${path}`;

    function connect() {
      setStatus("connecting");
      const ws = new WebSocket(url);
      wsRef.current = ws;

      ws.onopen = () => {
        setStatus("open");
        attemptsRef.current = 0;
        console.log(`WebSocket connected to ${url}`);
      };

      ws.onmessage = (event) => {
        try {
          const parsed = JSON.parse(event.data);
          onMessageRef.current?.(parsed);
        } catch (e) {
          console.error("Failed to parse WebSocket message:", e);
        }
      };

      ws.onerror = (error) => {
        console.error("WebSocket error:", error);
      };

      ws.onclose = (event) => {
        setStatus("closed");
        wsRef.current = null;
        console.log(`WebSocket closed: code=${event.code}, reason=${event.reason}`);

        // Reconnect if not closed cleanly by client request
        if (attemptsRef.current < reconnectAttempts) {
          attemptsRef.current += 1;
          console.log(`Scheduling reconnect attempt ${attemptsRef.current}/${reconnectAttempts} in ${reconnectInterval}ms`);
          timer = setTimeout(connect, reconnectInterval);
        }
      };
    }

    connect();

    return () => {
      // Cleanup on unmount or path change
      if (wsRef.current) {
        // Clear close handler to avoid triggering reconnect logic during manual cleanup
        wsRef.current.onclose = null;
        wsRef.current.close();
      }
      clearTimeout(timer);
    };
  }, [path, reconnectAttempts, reconnectInterval]);

  return { status };
}

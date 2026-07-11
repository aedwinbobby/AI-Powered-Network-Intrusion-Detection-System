import { useEffect, useRef, useCallback } from 'react';
import { useAlertStore } from '../store/alertStore';

const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000';

export function useWebSocket() {
  const ws = useRef<WebSocket | null>(null);
  const addAlert = useAlertStore((s) => s.addAlert);
  const reconnectTimer = useRef<number | null>(null);

  const connect = useCallback(() => {
    if (ws.current?.readyState === WebSocket.OPEN) return;

    const socket = new WebSocket(`${WS_URL}/ws/alerts`);

    socket.onopen = () => {
      console.log('[WS] Connected');
      // Heartbeat
      const hb = setInterval(() => {
        if (socket.readyState === WebSocket.OPEN) socket.send('ping');
      }, 30000);
      socket.addEventListener('close', () => clearInterval(hb));
    };

    socket.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.type === 'alert' && msg.data) {
          addAlert({
            id: msg.data.id,
            attack_type: msg.data.attack_type,
            attack_category: msg.data.attack_type,
            severity: msg.data.severity,
            confidence: msg.data.confidence,
            source_ip: msg.data.source_ip,
            dest_ip: null,
            source_port: null,
            dest_port: null,
            protocol: null,
            is_resolved: false,
            details: null,
            mitre_technique: null,
            timestamp: msg.data.timestamp,
          });
        }
      } catch (e) {
        // Ignore non-JSON messages (pong)
      }
    };

    socket.onclose = () => {
      console.log('[WS] Disconnected. Reconnecting in 5s...');
      reconnectTimer.current = window.setTimeout(connect, 5000);
    };

    socket.onerror = () => socket.close();

    ws.current = socket;
  }, [addAlert]);

  useEffect(() => {
    connect();
    return () => {
      if (reconnectTimer.current) clearTimeout(reconnectTimer.current);
      ws.current?.close();
    };
  }, [connect]);

  return ws;
}

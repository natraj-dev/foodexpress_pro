import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { notificationApi } from "../../api/endpoints";

export default function NotificationBell() {
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState([]);
  const [unread, setUnread] = useState(0);
  const ref = useRef(null);

  async function load() {
    try {
      const { data } = await notificationApi.list(false);
      setItems(data.slice(0, 8));
      setUnread(data.filter((n) => !n.is_read).length);
    } catch {
      // ignore
    }
  }

  useEffect(() => {
    load();
    const interval = setInterval(load, 30000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    function onClickOutside(e) {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    }
    document.addEventListener("mousedown", onClickOutside);
    return () => document.removeEventListener("mousedown", onClickOutside);
  }, []);

  async function markRead(id) {
    await notificationApi.markRead(id);
    load();
  }

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((v) => !v)}
        className="relative w-9 h-9 rounded-full hover:bg-white/10 flex items-center justify-center text-flour"
        aria-label="Notifications"
      >
        🔔
        {unread > 0 && (
          <span className="absolute top-0.5 right-0.5 w-4 h-4 rounded-full bg-ember text-[10px] font-bold text-white flex items-center justify-center">
            {unread > 9 ? "9+" : unread}
          </span>
        )}
      </button>
      {open && (
        <div className="absolute right-0 mt-2 w-80 max-h-96 overflow-y-auto bg-white rounded-xl2 shadow-lift border border-paper-dim z-50 animate-ticket-in">
          <div className="px-4 py-3 border-b border-paper-dim flex items-center justify-between">
            <span className="font-display text-ink">Notifications</span>
            <Link to="/notifications" className="text-xs font-semibold text-ember" onClick={() => setOpen(false)}>
              View all
            </Link>
          </div>
          {items.length === 0 ? (
            <p className="text-sm text-slate-muted px-4 py-6 text-center">You're all caught up.</p>
          ) : (
            items.map((n) => (
              <button
                key={n.id}
                onClick={() => markRead(n.id)}
                className={`w-full text-left px-4 py-3 border-b border-paper-dim last:border-0 hover:bg-paper ${!n.is_read ? "bg-ember-light/40" : ""}`}
              >
                <div className="text-sm font-semibold text-ink">{n.title}</div>
                <div className="text-xs text-slate-muted line-clamp-2">{n.body}</div>
              </button>
            ))
          )}
        </div>
      )}
    </div>
  );
}

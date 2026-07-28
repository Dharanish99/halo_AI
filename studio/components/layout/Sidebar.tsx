"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import {
  LayoutDashboard,
  FlaskConical,
  GitBranch,
  Cpu,
  FileText,
  BrainCircuit,
  Plug,
  PanelLeftClose,
  PanelLeftOpen,
  Sparkles,
} from "lucide-react";
import { useAppStore } from "@/store/appStore";

const NAV_ITEMS = [
  { id: "projects",   label: "Projects",             href: "/projects",   Icon: LayoutDashboard },
  { id: "memory",     label: "Engineering Memory",   href: "/memory",     Icon: BrainCircuit    },
  { id: "mcp",        label: "MCP Ecosystem",        href: "/mcp",        Icon: Plug            },
];

/* ─── Sidebar width constants ─────────────────────────────────────────────── */
const W_EXPANDED  = 256;
const W_COLLAPSED = 72;

export function Sidebar() {
  const pathname          = usePathname();
  const { sidebarCollapsed, toggleSidebar } = useAppStore();
  const w = sidebarCollapsed ? W_COLLAPSED : W_EXPANDED;

  return (
    <motion.aside
      animate={{ width: w }}
      transition={{ duration: 0.22, ease: [0.4, 0, 0.2, 1] }}
      style={{
        width: w,
        minWidth: w,
        height: "100%",
        display: "flex",
        flexDirection: "column",
        background: "#181410",
        borderRight: "1px solid rgba(255,255,255,0.07)",
        overflow: "hidden",
        flexShrink: 0,
        position: "relative",
      }}
    >
      {/* ── Wordmark ─────────────────────────────────────────────────────── */}
      <div
        style={{
          height: 64,
          display: "flex",
          alignItems: "center",
          padding: sidebarCollapsed ? "0 18px" : "0 20px",
          gap: 12,
          borderBottom: "1px solid rgba(255,255,255,0.07)",
          flexShrink: 0,
        }}
      >
        {/* Logo glyph */}
        <div
          style={{
            width: 34,
            height: 34,
            borderRadius: 10,
            background: "linear-gradient(145deg, rgba(232,183,105,0.25) 0%, rgba(232,183,105,0.08) 100%)",
            border: "1px solid rgba(232,183,105,0.4)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            flexShrink: 0,
            boxShadow: "0 0 20px rgba(232,183,105,0.1)",
          }}
        >
          <Sparkles size={15} color="#E8B769" strokeWidth={2} />
        </div>

        <AnimatePresence initial={false}>
          {!sidebarCollapsed && (
            <motion.div
              key="wordmark"
              initial={{ opacity: 0, x: -10, width: 0 }}
              animate={{ opacity: 1, x: 0, width: "auto" }}
              exit={{ opacity: 0, x: -10, width: 0 }}
              transition={{ duration: 0.18 }}
              style={{ overflow: "hidden", whiteSpace: "nowrap" }}
            >
              <div style={{ fontSize: 14, fontWeight: 700, color: "#F0EAE1", letterSpacing: "-0.01em" }}>
                Halo Studio
              </div>
              <div style={{ fontSize: 10.5, color: "#8C8377", marginTop: 1, letterSpacing: "0.02em" }}>
                Engineering Platform
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* ── Nav section label ─────────────────────────────────────────────── */}
      <div
        style={{
          padding: sidebarCollapsed ? "20px 0 8px" : "22px 20px 8px",
          flexShrink: 0,
          display: "flex",
          justifyContent: sidebarCollapsed ? "center" : "flex-start",
        }}
      >
        <AnimatePresence initial={false}>
          {!sidebarCollapsed && (
            <motion.span
              key="section-label"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.15 }}
              style={{
                fontSize: 10,
                fontWeight: 700,
                color: "rgba(140,131,119,0.6)",
                letterSpacing: "0.12em",
                textTransform: "uppercase",
              }}
            >
              Workspace
            </motion.span>
          )}
        </AnimatePresence>
        {sidebarCollapsed && (
          <div style={{ width: 24, height: 1, background: "rgba(255,255,255,0.08)" }} />
        )}
      </div>

      {/* ── Navigation items ──────────────────────────────────────────────── */}
      <nav
        style={{
          flex: 1,
          overflowY: "auto",
          overflowX: "hidden",
          padding: sidebarCollapsed ? "0 10px" : "0 10px",
          display: "flex",
          flexDirection: "column",
          gap: 2,
        }}
      >
        {NAV_ITEMS.map(({ id, label, href, Icon }) => {
          const isActive = pathname === href;
          return (
            <NavItem
              key={id}
              id={id}
              label={label}
              href={href}
              Icon={Icon}
              isActive={isActive}
              collapsed={sidebarCollapsed}
            />
          );
        })}
      </nav>

      {/* ── Divider ───────────────────────────────────────────────────────── */}
      <div style={{ height: 1, background: "rgba(255,255,255,0.07)", margin: "0 16px", flexShrink: 0 }} />

      {/* ── Collapse toggle ───────────────────────────────────────────────── */}
      <div style={{ padding: "12px 10px", flexShrink: 0 }}>
        <button
          onClick={toggleSidebar}
          aria-label={sidebarCollapsed ? "Expand sidebar" : "Collapse sidebar"}
          style={{
            width: "100%",
            display: "flex",
            alignItems: "center",
            justifyContent: sidebarCollapsed ? "center" : "flex-start",
            gap: 10,
            padding: sidebarCollapsed ? "10px 0" : "10px 14px",
            borderRadius: 10,
            border: "none",
            background: "transparent",
            cursor: "pointer",
            color: "#8C8377",
            transition: "color 0.14s, background 0.14s",
          }}
          onMouseEnter={(e) => {
            const el = e.currentTarget as HTMLButtonElement;
            el.style.color = "#F0EAE1";
            el.style.background = "rgba(255,255,255,0.05)";
          }}
          onMouseLeave={(e) => {
            const el = e.currentTarget as HTMLButtonElement;
            el.style.color = "#8C8377";
            el.style.background = "transparent";
          }}
        >
          {sidebarCollapsed
            ? <PanelLeftOpen size={16} />
            : <PanelLeftClose size={16} />
          }
          <AnimatePresence initial={false}>
            {!sidebarCollapsed && (
              <motion.span
                key="collapse-label"
                initial={{ opacity: 0, x: -6 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -6 }}
                transition={{ duration: 0.14 }}
                style={{ fontSize: 12, whiteSpace: "nowrap" }}
              >
                Collapse
              </motion.span>
            )}
          </AnimatePresence>
        </button>
      </div>
    </motion.aside>
  );
}

/* ─── Individual nav item ─────────────────────────────────────────────────── */
function NavItem({
  id,
  label,
  href,
  Icon,
  isActive,
  collapsed,
}: {
  id: string;
  label: string;
  href: string;
  Icon: React.FC<{ size?: number; strokeWidth?: number }>;
  isActive: boolean;
  collapsed: boolean;
}) {
  return (
    <Link href={href} aria-label={label} style={{ textDecoration: "none" }}>
      <div
        style={{
          position: "relative",
          display: "flex",
          alignItems: "center",
          gap: 11,
          padding: collapsed ? "11px 0" : "10px 14px",
          justifyContent: collapsed ? "center" : "flex-start",
          borderRadius: 10,
          cursor: "pointer",
          background: isActive
            ? "linear-gradient(90deg, rgba(232,183,105,0.14) 0%, rgba(232,183,105,0.04) 100%)"
            : "transparent",
          border: isActive
            ? "1px solid rgba(232,183,105,0.18)"
            : "1px solid transparent",
          transition: "background 0.14s, border-color 0.14s",
        }}
        onMouseEnter={(e) => {
          if (!isActive) {
            const el = e.currentTarget as HTMLDivElement;
            el.style.background = "rgba(255,255,255,0.05)";
            el.style.borderColor = "rgba(255,255,255,0.08)";
          }
        }}
        onMouseLeave={(e) => {
          if (!isActive) {
            const el = e.currentTarget as HTMLDivElement;
            el.style.background = "transparent";
            el.style.borderColor = "transparent";
          }
        }}
      >
        {/* Active left accent */}
        {isActive && (
          <motion.div
            layoutId="nav-accent"
            style={{
              position: "absolute",
              left: 0,
              top: "50%",
              transform: "translateY(-50%)",
              width: 3,
              height: 22,
              background: "linear-gradient(180deg, #E8B769 0%, rgba(232,183,105,0.4) 100%)",
              borderRadius: "0 3px 3px 0",
              boxShadow: "2px 0 10px rgba(232,183,105,0.35)",
            }}
            transition={{ type: "spring", stiffness: 400, damping: 30 }}
          />
        )}

        {/* Icon container */}
        <div
          style={{
            width: 32,
            height: 32,
            borderRadius: 9,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            flexShrink: 0,
            background: isActive ? "rgba(232,183,105,0.15)" : "rgba(255,255,255,0.05)",
            color: isActive ? "#E8B769" : "#8C8377",
            transition: "background 0.14s, color 0.14s",
          }}
        >
          <Icon size={15} strokeWidth={isActive ? 2 : 1.75} />
        </div>

        {/* Label */}
        <AnimatePresence initial={false}>
          {!collapsed && (
            <motion.span
              key={`label-${id}`}
              initial={{ opacity: 0, x: -8 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -8 }}
              transition={{ duration: 0.15 }}
              style={{
                fontSize: 13,
                fontWeight: isActive ? 600 : 400,
                color: isActive ? "#F0EAE1" : "#8C8377",
                whiteSpace: "nowrap",
                letterSpacing: isActive ? "-0.01em" : "0",
                transition: "color 0.14s",
              }}
            >
              {label}
            </motion.span>
          )}
        </AnimatePresence>
      </div>
    </Link>
  );
}

"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeHighlight from "rehype-highlight";
import { Eye, Code, Columns, Copy, Check } from "lucide-react";
import "highlight.js/styles/github-dark.css";

interface MarkdownViewerProps {
  content: string;
  defaultViewMode?: "preview" | "source" | "split";
  allowModeSwitching?: boolean;
}

export function MarkdownViewer({
  content,
  defaultViewMode = "preview",
  allowModeSwitching = true,
}: MarkdownViewerProps) {
  const [viewMode, setViewMode] = useState<"preview" | "source" | "split">(defaultViewMode);
  const [copied, setCopied] = useState<boolean>(false);

  const handleCopySource = () => {
    navigator.clipboard.writeText(content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12, width: "100%" }}>

      {/* ── Viewing Mode Toolbar ─────────────────────────────────────────── */}
      {allowModeSwitching && (
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", borderBottom: "1px solid rgba(255,255,255,0.06)", paddingBottom: 8 }}>
          <div style={{ display: "flex", gap: 4 }}>
            <button
              onClick={() => setViewMode("preview")}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 6,
                padding: "4px 10px",
                borderRadius: 6,
                border: viewMode === "preview" ? "1px solid rgba(232,183,105,0.4)" : "1px solid rgba(255,255,255,0.08)",
                background: viewMode === "preview" ? "rgba(232,183,105,0.12)" : "transparent",
                color: viewMode === "preview" ? "#E8B769" : "#8C8377",
                fontSize: 11,
                fontWeight: viewMode === "preview" ? 600 : 400,
                cursor: "pointer",
              }}
            >
              <Eye size={12} />
              <span>Preview</span>
            </button>

            <button
              onClick={() => setViewMode("source")}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 6,
                padding: "4px 10px",
                borderRadius: 6,
                border: viewMode === "source" ? "1px solid rgba(232,183,105,0.4)" : "1px solid rgba(255,255,255,0.08)",
                background: viewMode === "source" ? "rgba(232,183,105,0.12)" : "transparent",
                color: viewMode === "source" ? "#E8B769" : "#8C8377",
                fontSize: 11,
                fontWeight: viewMode === "source" ? 600 : 400,
                cursor: "pointer",
              }}
            >
              <Code size={12} />
              <span>Source</span>
            </button>

            <button
              onClick={() => setViewMode("split")}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 6,
                padding: "4px 10px",
                borderRadius: 6,
                border: viewMode === "split" ? "1px solid rgba(232,183,105,0.4)" : "1px solid rgba(255,255,255,0.08)",
                background: viewMode === "split" ? "rgba(232,183,105,0.12)" : "transparent",
                color: viewMode === "split" ? "#E8B769" : "#8C8377",
                fontSize: 11,
                fontWeight: viewMode === "split" ? 600 : 400,
                cursor: "pointer",
              }}
            >
              <Columns size={12} />
              <span>Split View</span>
            </button>
          </div>

          {(viewMode === "source" || viewMode === "split") && (
            <button
              onClick={handleCopySource}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 5,
                padding: "4px 8px",
                borderRadius: 6,
                background: "rgba(255,255,255,0.04)",
                border: "1px solid rgba(255,255,255,0.08)",
                color: "#8C8377",
                fontSize: 11,
                cursor: "pointer",
              }}
            >
              {copied ? <Check size={12} color="#34d399" /> : <Copy size={12} />}
              <span>{copied ? "Copied" : "Copy Raw"}</span>
            </button>
          )}
        </div>
      )}

      {/* ── Content Area ─────────────────────────────────────────────────── */}
      <div style={{ width: "100%" }}>
        {/* Preview Mode */}
        {viewMode === "preview" && (
          <div className="halo-markdown-rendered">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              rehypePlugins={[rehypeHighlight]}
              components={customComponents}
            >
              {content}
            </ReactMarkdown>
          </div>
        )}

        {/* Source Mode */}
        {viewMode === "source" && (
          <pre
            style={{
              padding: 16,
              borderRadius: 10,
              background: "#111009",
              border: "1px solid rgba(255,255,255,0.08)",
              fontSize: 12,
              fontFamily: "monospace",
              color: "#A9C4D1",
              margin: 0,
              whiteSpace: "pre-wrap",
              wordBreak: "break-word",
              lineHeight: 1.6,
            }}
          >
            {content}
          </pre>
        )}

        {/* Split View Mode */}
        {viewMode === "split" && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, width: "100%" }}>
            <div className="halo-markdown-rendered" style={{ padding: 16, background: "#181410", borderRadius: 10, border: "1px solid rgba(255,255,255,0.08)" }}>
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                rehypePlugins={[rehypeHighlight]}
                components={customComponents}
              >
                {content}
              </ReactMarkdown>
            </div>

            <pre
              style={{
                padding: 16,
                borderRadius: 10,
                background: "#111009",
                border: "1px solid rgba(255,255,255,0.08)",
                fontSize: 11.5,
                fontFamily: "monospace",
                color: "#8C8377",
                margin: 0,
                whiteSpace: "pre-wrap",
                wordBreak: "break-word",
                lineHeight: 1.6,
                overflowY: "auto",
              }}
            >
              {content}
            </pre>
          </div>
        )}
      </div>

    </div>
  );
}

/* ─── Custom Halo Studio React Components for Markdown ────────────────────── */

const customComponents: Record<string, React.ElementType> = {
  h1: ({ children }) => (
    <h1 style={{ fontSize: 20, fontWeight: 700, color: "#E8B769", margin: "24px 0 12px", borderBottom: "1px solid rgba(255,255,255,0.08)", paddingBottom: 6 }}>
      {children}
    </h1>
  ),
  h2: ({ children }) => (
    <h2 style={{ fontSize: 17, fontWeight: 700, color: "#F0EAE1", margin: "20px 0 10px", letterSpacing: "-0.01em" }}>
      {children}
    </h2>
  ),
  h3: ({ children }) => (
    <h3 style={{ fontSize: 14.5, fontWeight: 600, color: "#A9C4D1", margin: "16px 0 8px" }}>
      {children}
    </h3>
  ),
  h4: ({ children }) => (
    <h4 style={{ fontSize: 13, fontWeight: 600, color: "#34d399", margin: "12px 0 6px" }}>
      {children}
    </h4>
  ),
  p: ({ children }) => (
    <p style={{ fontSize: 13.5, color: "rgba(240,234,225,0.88)", lineHeight: 1.7, margin: "0 0 12px" }}>
      {children}
    </p>
  ),
  blockquote: ({ children }) => (
    <blockquote
      style={{
        margin: "16px 0",
        padding: "12px 18px",
        borderRadius: "0 8px 8px 0",
        background: "rgba(232,183,105,0.06)",
        borderLeft: "3px solid #E8B769",
        color: "#F0EAE1",
        fontSize: 13,
        fontStyle: "italic",
      }}
    >
      {children}
    </blockquote>
  ),
  ul: ({ children }) => (
    <ul style={{ margin: "0 0 14px", paddingLeft: 20, display: "flex", flexDirection: "column", gap: 6 }}>
      {children}
    </ul>
  ),
  ol: ({ children }) => (
    <ol style={{ margin: "0 0 14px", paddingLeft: 20, display: "flex", flexDirection: "column", gap: 6 }}>
      {children}
    </ol>
  ),
  li: ({ children }) => (
    <li style={{ fontSize: 13, color: "rgba(240,234,225,0.88)", lineHeight: 1.6 }}>
      {children}
    </li>
  ),
  code: ({ inline, className, children, ...props }: any) => {
    const isInline = inline || !className;
    if (isInline) {
      return (
        <code
          style={{
            fontFamily: "monospace",
            fontSize: "0.88em",
            color: "#E8B769",
            background: "rgba(232,183,105,0.1)",
            border: "1px solid rgba(232,183,105,0.2)",
            padding: "2px 6px",
            borderRadius: 4,
          }}
          {...props}
        >
          {children}
        </code>
      );
    }
    return (
      <code className={className} style={{ fontFamily: "monospace", fontSize: 12 }} {...props}>
        {children}
      </code>
    );
  },
  pre: ({ children }: any) => (
    <div
      style={{
        margin: "14px 0",
        borderRadius: 10,
        background: "#111009",
        border: "1px solid rgba(255,255,255,0.08)",
        overflow: "hidden",
      }}
    >
      <pre style={{ margin: 0, padding: 16, overflowX: "auto" }}>{children}</pre>
    </div>
  ),
  table: ({ children }) => (
    <div style={{ margin: "16px 0", overflowX: "auto", borderRadius: 10, border: "1px solid rgba(255,255,255,0.08)" }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12.5, textAlign: "left" }}>
        {children}
      </table>
    </div>
  ),
  thead: ({ children }) => (
    <thead style={{ background: "#1A1612", borderBottom: "1px solid rgba(255,255,255,0.08)" }}>
      {children}
    </thead>
  ),
  th: ({ children }) => (
    <th style={{ padding: "10px 14px", fontWeight: 700, color: "#E8B769", letterSpacing: "0.02em" }}>
      {children}
    </th>
  ),
  tr: ({ children }) => (
    <tr
      style={{
        borderBottom: "1px solid rgba(255,255,255,0.04)",
        transition: "background 0.12s",
      }}
    >
      {children}
    </tr>
  ),
  td: ({ children }) => (
    <td style={{ padding: "10px 14px", color: "rgba(240,234,225,0.85)" }}>
      {children}
    </td>
  ),
};

"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Sparkles, ArrowRight, ArrowLeft, CheckCircle2, Shield, Zap, Server } from "lucide-react";
import { useCreateProject, type EngineeringGoal } from "@/hooks/useProjects";

const DOMAINS = [
  "AI / HR Tech",
  "SaaS Platform",
  "Healthcare",
  "IoT / Embedded",
  "Fintech",
  "Robotics",
  "Developer Tools",
];

const SCALES = [
  "Moderate (10k - 50k DAU)",
  "High (100k - 1M DAU)",
  "Enterprise Scale (1M+ DAU)",
];

const LATENCIES = [
  "Sub-100ms (Standard Web)",
  "Sub-50ms (Low Latency API)",
  "Sub-10ms (Real-Time IPC / WebSockets)",
];

interface IdeationWizardProps {
  onComplete: (projectId: string) => void;
  onCancel: () => void;
}

export function IdeationWizard({ onComplete, onCancel }: IdeationWizardProps) {
  const [step, setStep] = useState<number>(1);
  const createProjectMutation = useCreateProject();

  const [form, setForm] = useState<EngineeringGoal>({
    name: "",
    domain: "SaaS Platform",
    description: "",
    target_users: ["General Users"],
    expected_scale: "Moderate (10k - 50k DAU)",
    latency_sla: "Sub-50ms (Low Latency API)",
    security_requirements: ["SOC2 Type II", "OAuth 2.0 / OIDC"],
    deployment_preference: "Cloud-Native Kubernetes",
    offline_support: false,
  });

  const canProceedStep1 = form.name.trim().length >= 3;
  const canProceedStep2 = form.description.trim().length >= 15;

  const handleSubmit = async () => {
    try {
      const created = await createProjectMutation.mutateAsync(form);
      onComplete(created.project_id);
    } catch (err) {
      console.error("Failed to create project:", err);
    }
  };

  return (
    <div
      style={{
        width: "100%",
        maxWidth: 680,
        background: "#181410",
        border: "1px solid rgba(255,255,255,0.09)",
        borderRadius: 20,
        padding: 32,
        boxShadow: "0 20px 50px rgba(0,0,0,0.6)",
        display: "flex",
        flexDirection: "column",
        gap: 24,
      }}
    >
      {/* Wizard Header */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div
            style={{
              width: 32,
              height: 32,
              borderRadius: 8,
              background: "rgba(232,183,105,0.12)",
              border: "1px solid rgba(232,183,105,0.3)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "#E8B769",
            }}
          >
            <Sparkles size={16} />
          </div>
          <div>
            <h2 style={{ fontSize: 16, fontWeight: 700, color: "#F0EAE1", margin: 0 }}>
              New Engineering Project Wizard
            </h2>
            <p style={{ fontSize: 11.5, color: "#8C8377", margin: "2px 0 0" }}>
              Step {step} of 4 — Ideation & Architectural Requirements Interview
            </p>
          </div>
        </div>

        {/* Step indicator pills */}
        <div style={{ display: "flex", gap: 6 }}>
          {[1, 2, 3, 4].map((i) => (
            <div
              key={i}
              style={{
                width: 24,
                height: 5,
                borderRadius: 3,
                background: i <= step ? "#E8B769" : "rgba(255,255,255,0.08)",
                transition: "background 0.2s",
              }}
            />
          ))}
        </div>
      </div>

      {/* Step Body */}
      <AnimatePresence mode="wait">
        {step === 1 && (
          <motion.div
            key="step1"
            initial={{ opacity: 0, x: 10 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -10 }}
            style={{ display: "flex", flexDirection: "column", gap: 16 }}
          >
            <div>
              <label style={{ fontSize: 12, fontWeight: 600, color: "#F0EAE1", display: "block", marginBottom: 6 }}>
                Project Name
              </label>
              <input
                type="text"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                placeholder="e.g. Autonomous Fleet Manager"
                style={{
                  width: "100%",
                  background: "#1A1612",
                  border: "1px solid rgba(255,255,255,0.1)",
                  borderRadius: 10,
                  padding: "10px 14px",
                  fontSize: 13,
                  color: "#F0EAE1",
                  outline: "none",
                }}
              />
            </div>

            <div>
              <label style={{ fontSize: 12, fontWeight: 600, color: "#F0EAE1", display: "block", marginBottom: 6 }}>
                Domain Category
              </label>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
                {DOMAINS.map((d) => (
                  <button
                    key={d}
                    onClick={() => setForm({ ...form, domain: d })}
                    style={{
                      padding: "6px 12px",
                      borderRadius: 8,
                      border: form.domain === d ? "1px solid rgba(232,183,105,0.4)" : "1px solid rgba(255,255,255,0.08)",
                      background: form.domain === d ? "rgba(232,183,105,0.12)" : "rgba(255,255,255,0.03)",
                      color: form.domain === d ? "#E8B769" : "#8C8377",
                      fontSize: 11.5,
                      fontWeight: form.domain === d ? 600 : 400,
                      cursor: "pointer",
                    }}
                  >
                    {d}
                  </button>
                ))}
              </div>
            </div>
          </motion.div>
        )}

        {step === 2 && (
          <motion.div
            key="step2"
            initial={{ opacity: 0, x: 10 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -10 }}
            style={{ display: "flex", flexDirection: "column", gap: 16 }}
          >
            <div>
              <label style={{ fontSize: 12, fontWeight: 600, color: "#F0EAE1", display: "block", marginBottom: 6 }}>
                What are you building? (Detailed Description)
              </label>
              <textarea
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                placeholder="Describe your system vision, core workflow, and primary value proposition…"
                rows={4}
                style={{
                  width: "100%",
                  background: "#1A1612",
                  border: "1px solid rgba(255,255,255,0.1)",
                  borderRadius: 10,
                  padding: "10px 14px",
                  fontSize: 13,
                  color: "#F0EAE1",
                  outline: "none",
                  resize: "none",
                  lineHeight: 1.5,
                }}
              />
            </div>
          </motion.div>
        )}

        {step === 3 && (
          <motion.div
            key="step3"
            initial={{ opacity: 0, x: 10 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -10 }}
            style={{ display: "flex", flexDirection: "column", gap: 16 }}
          >
            <div>
              <label style={{ fontSize: 12, fontWeight: 600, color: "#F0EAE1", display: "block", marginBottom: 6 }}>
                Expected Scale & Load
              </label>
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                {SCALES.map((s) => (
                  <button
                    key={s}
                    onClick={() => setForm({ ...form, expected_scale: s })}
                    style={{
                      padding: "8px 12px",
                      borderRadius: 8,
                      border: form.expected_scale === s ? "1px solid rgba(232,183,105,0.4)" : "1px solid rgba(255,255,255,0.08)",
                      background: form.expected_scale === s ? "rgba(232,183,105,0.12)" : "rgba(255,255,255,0.03)",
                      color: form.expected_scale === s ? "#E8B769" : "#8C8377",
                      fontSize: 12,
                      textAlign: "left",
                      cursor: "pointer",
                    }}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label style={{ fontSize: 12, fontWeight: 600, color: "#F0EAE1", display: "block", marginBottom: 6 }}>
                Target Response Latency SLA
              </label>
              <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                {LATENCIES.map((l) => (
                  <button
                    key={l}
                    onClick={() => setForm({ ...form, latency_sla: l })}
                    style={{
                      padding: "8px 12px",
                      borderRadius: 8,
                      border: form.latency_sla === l ? "1px solid rgba(169,196,209,0.4)" : "1px solid rgba(255,255,255,0.08)",
                      background: form.latency_sla === l ? "rgba(169,196,209,0.12)" : "rgba(255,255,255,0.03)",
                      color: form.latency_sla === l ? "#A9C4D1" : "#8C8377",
                      fontSize: 12,
                      textAlign: "left",
                      cursor: "pointer",
                    }}
                  >
                    {l}
                  </button>
                ))}
              </div>
            </div>
          </motion.div>
        )}

        {step === 4 && (
          <motion.div
            key="step4"
            initial={{ opacity: 0, x: 10 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -10 }}
            style={{ display: "flex", flexDirection: "column", gap: 14 }}
          >
            <div style={{ fontSize: 12, color: "#8C8377" }}>Review Project Summary</div>
            <div style={{ padding: 16, borderRadius: 10, background: "#1A1612", border: "1px solid rgba(255,255,255,0.08)", display: "flex", flexDirection: "column", gap: 8 }}>
              <div style={{ fontSize: 15, fontWeight: 700, color: "#F0EAE1" }}>{form.name}</div>
              <div style={{ fontSize: 11.5, color: "#E8B769" }}>Domain: {form.domain}</div>
              <p style={{ fontSize: 12.5, color: "#8C8377", margin: 0 }}>{form.description}</p>
              <div style={{ fontSize: 11, color: "#A9C4D1" }}>Scale: {form.expected_scale} | SLA: {form.latency_sla}</div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Wizard Footer Controls */}
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", borderTop: "1px solid rgba(255,255,255,0.06)", paddingTop: 20 }}>
        <button
          onClick={step === 1 ? onCancel : () => setStep(step - 1)}
          style={{
            padding: "8px 16px",
            borderRadius: 8,
            border: "1px solid rgba(255,255,255,0.08)",
            background: "rgba(255,255,255,0.04)",
            color: "#8C8377",
            fontSize: 12,
            cursor: "pointer",
          }}
        >
          {step === 1 ? "Cancel" : "Back"}
        </button>

        {step < 4 ? (
          <button
            disabled={step === 1 ? !canProceedStep1 : step === 2 ? !canProceedStep2 : false}
            onClick={() => setStep(step + 1)}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 6,
              padding: "8px 18px",
              borderRadius: 8,
              border: "1px solid rgba(232,183,105,0.4)",
              background: "rgba(232,183,105,0.15)",
              color: "#E8B769",
              fontSize: 12,
              fontWeight: 600,
              cursor: "pointer",
            }}
          >
            <span>Next</span>
            <ArrowRight size={14} />
          </button>
        ) : (
          <button
            onClick={handleSubmit}
            disabled={createProjectMutation.isPending}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 6,
              padding: "10px 22px",
              borderRadius: 8,
              border: "1px solid rgba(232,183,105,0.6)",
              background: "linear-gradient(135deg, rgba(232,183,105,0.9), rgba(232,183,105,0.7))",
              color: "#14110F",
              fontSize: 12.5,
              fontWeight: 700,
              cursor: "pointer",
            }}
          >
            <CheckCircle2 size={15} />
            <span>Create & Enter Workspace</span>
          </button>
        )}
      </div>
    </div>
  );
}

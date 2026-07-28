"use client";

/**
 * usePipeline hook — manages the full pipeline lifecycle.
 *
 * Flow:
 *  1. User submits idea → POST /pipeline/run → get run_id
 *  2. Open EventSource on /pipeline/{run_id}/events → parse stage events
 *  3. On "done" sentinel → fetch final state from /pipeline/{run_id}
 */

import { useState, useRef, useCallback } from "react";
import { startPipelineRun, fetchPipelineRun } from "@/lib/api";
import {
  PIPELINE_STAGES,
  PipelineStage,
  PipelineStageEvent,
  StageStatus,
} from "@/types/halo";

export interface StageState {
  status: StageStatus;
  summary: string;
  duration: number;
  provenance: Record<string, unknown>;
  error?: string;
}

export type StagesMap = Record<PipelineStage, StageState>;

const INITIAL_STAGES: StagesMap = Object.fromEntries(
  PIPELINE_STAGES.map((s) => [
    s,
    { status: "idle", summary: "", duration: 0, provenance: {}, error: undefined },
  ])
) as StagesMap;

export type PipelinePhase = "idle" | "running" | "complete" | "error";

export function usePipeline() {
  const [phase, setPhase] = useState<PipelinePhase>("idle");
  const [stages, setStages] = useState<StagesMap>(INITIAL_STAGES);
  const [currentStage, setCurrentStage] = useState<PipelineStage | null>(null);
  const [runId, setRunId] = useState<string | null>(null);
  const [globalError, setGlobalError] = useState<string | null>(null);
  const [totalDuration, setTotalDuration] = useState<number>(0);
  const [idea, setIdea] = useState<string>("");
  const [activeTab, setActiveTab] = useState<PipelineStage | null>(null);
  const [stageData, setStageData] = useState<Partial<Record<PipelineStage, unknown>>>({});
  const esRef = useRef<EventSource | null>(null);

  const reset = useCallback(() => {
    esRef.current?.close();
    setPhase("idle");
    setStages(INITIAL_STAGES);
    setCurrentStage(null);
    setRunId(null);
    setGlobalError(null);
    setTotalDuration(0);
    setActiveTab(null);
    setStageData({});
    setIdea("");
  }, []);

  const run = useCallback(async (projectIdea: string) => {
    setIdea(projectIdea);
    setPhase("running");
    setStages(INITIAL_STAGES);
    setCurrentStage(null);
    setGlobalError(null);
    setActiveTab(null);
    setStageData({});

    let id: string;
    try {
      const resp = await startPipelineRun(projectIdea);
      id = resp.run_id;
      setRunId(id);
    } catch (err: unknown) {
      setPhase("error");
      setGlobalError(String(err));
      return;
    }

    const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const es = new EventSource(`${BASE_URL}/api/v1/pipeline/${id}/events`);
    esRef.current = es;

    es.addEventListener("stage", (e: MessageEvent) => {
      const event: PipelineStageEvent = JSON.parse(e.data);

      if (event.status === "running") {
        setCurrentStage(event.stage);
        setStages((prev) => ({
          ...prev,
          [event.stage]: { ...prev[event.stage], status: "running" },
        }));
      } else if (event.status === "success") {
        setStages((prev) => ({
          ...prev,
          [event.stage]: {
            status: "success",
            summary: event.summary,
            duration: event.duration_seconds,
            provenance: event.provenance,
          },
        }));
        // Auto-select the latest completed stage for viewing
        setActiveTab(event.stage);
      } else if (event.status === "error") {
        setStages((prev) => ({
          ...prev,
          [event.stage]: { ...prev[event.stage], status: "error", error: event.error },
        }));
        setPhase("error");
        setGlobalError(event.error ?? "Unknown error");
        es.close();
      }
    });

    es.addEventListener("done", async () => {
      es.close();
      try {
        const finalState = await fetchPipelineRun(id);
        setTotalDuration(finalState.total_duration_seconds);
        setStageData(finalState.stage_results as Partial<Record<PipelineStage, unknown>>);
        setPhase(finalState.status === "complete" ? "complete" : "error");
        if (finalState.error) setGlobalError(finalState.error);
      } catch {
        setPhase("complete");
      }
      setCurrentStage(null);
    });

    es.onerror = () => {
      if (phase !== "complete") {
        setPhase("error");
        setGlobalError("Lost connection to pipeline server.");
        es.close();
      }
    };
  }, [phase]);

  return {
    phase, stages, currentStage, runId, globalError,
    totalDuration, idea, activeTab, stageData,
    setActiveTab, run, reset,
  };
}

/**
 * Shared TypeScript types mirroring Halo backend response schemas.
 * Keep in sync with app/api/schemas.py
 */

export interface HealthResponse {
  status: "ok" | "error";
  version: string;
  provider: string;
  model_count: number;
  base_url: string;
}

export interface DashboardSummaryResponse {
  // Engineering Memory
  total_projects: number;
  total_patterns: number;
  total_lessons: number;
  // Knowledge Graph
  total_nodes: number;
  total_edges: number;
  // MCP Platform
  mcp_tools_registered: number;
  mcp_sessions_active: number;
  // Storage
  memory_storage_path: string;
  memory_storage_exists: boolean;
}

/** Nav item definition for sidebar */
export interface NavItem {
  id: string;
  label: string;
  href: string;
  icon: string; // Lucide icon name
}

/** Generic API error shape */
export interface ApiError {
  detail: string;
  status: number;
}

// ─── Pipeline ──────────────────────────────────────────────────────────────

export const PIPELINE_STAGES = [
  "analyze",
  "plan",
  "decide",
  "technology",
  "blueprint",
  "reflect",
  "memory",
] as const;

export type PipelineStage = (typeof PIPELINE_STAGES)[number];

export const STAGE_META: Record<PipelineStage, { label: string; description: string }> = {
  analyze:    { label: "Project Analysis",       description: "Extract requirements, domain, constraints, and quality attributes." },
  plan:       { label: "Architecture Planning",  description: "Define system layers, patterns, components and C4 model." },
  decide:     { label: "Architecture Decisions", description: "Generate ADRs with alternatives, trade-offs and priorities." },
  technology: { label: "Technology Selection",   description: "Select concrete technologies with suitability scores." },
  blueprint:  { label: "Blueprint Generation",   description: "Synthesise a complete implementation blueprint." },
  reflect:    { label: "Design Reflection",       description: "Review quality, consistency and engineering soundness." },
  memory:     { label: "Engineering Memory",      description: "Ingest artifacts into the persistent Knowledge Graph." },
};

export type StageStatus = "idle" | "running" | "success" | "error";

export interface PipelineStageEvent {
  run_id: string;
  stage: PipelineStage;
  stage_index: number;
  status: "running" | "success" | "error";
  duration_seconds: number;
  provenance: Record<string, unknown>;
  summary: string;
  error?: string;
}

export interface PipelineRunState {
  run_id: string;
  idea: string;
  status: "pending" | "running" | "complete" | "error";
  current_stage?: PipelineStage;
  stages_completed: PipelineStage[];
  stage_results: Record<PipelineStage, unknown>;
  stage_durations: Record<PipelineStage, number>;
  stage_summaries: Record<PipelineStage, string>;
  provenance: Record<string, unknown>;
  total_duration_seconds: number;
  error?: string;
  created_at: string;
  completed_at?: string;
}

export interface PipelineStartResponse {
  run_id: string;
  message: string;
}

// ─── Architecture Decisions (ADR) ──────────────────────────────────────────

export type DecisionPriority = "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";

export type DecisionCategory =
  | "STRUCTURE"
  | "DATA"
  | "COMMUNICATION"
  | "SECURITY"
  | "SCALABILITY"
  | "RELIABILITY"
  | "OBSERVABILITY"
  | "INTEGRATION"
  | "DEPLOYMENT"
  | "QUALITY";

export type ADRStatus = "PROPOSED" | "ACCEPTED" | "REJECTED" | "SUPERSEDED" | "DEPRECATED";

export interface Alternative {
  title: string;
  description: string;
  pros: string[];
  cons: string[];
  suitability_score: number;
  reason_for_rejection?: string | null;
}

export interface TradeOffImpact {
  benefits: string[];
  costs: string[];
  complexity_impact: string;
  maintainability_impact: string;
  scalability_impact: string;
  operational_impact: string;
}

export interface ADRRelationship {
  target_adr_id: string;
  relationship_type: "DEPENDS_ON" | "SUPERSEDES" | "CONFLICTS_WITH" | "COMPLEMENTS";
  description: string;
}

export interface ADRMetadata {
  decision_id: string;
  created_at: string;
  decision_version: string;
  planner_version: string;
  analysis_id: string;
  plan_id: string;
}

export interface ArchitectureDecisionRecord {
  metadata: ADRMetadata;
  adr_number: number;
  title: string;
  category: DecisionCategory;
  priority: DecisionPriority;
  decision_intent: string;
  constraints_satisfied: string[];
  status: ADRStatus;
  context: string;
  decision: string;
  rationale: string;
  selected_alternative: string;
  alternatives_considered: Alternative[];
  tradeoffs: TradeOffImpact;
  requirement_refs: string[];
  related_subsystems: string[];
  risks_addressed: string[];
  relationships: ADRRelationship[];
  confidence: number;
}

// ─── Technology Selection (TDR) ─────────────────────────────────────────────

export type TechCategory =
  | "BACKEND"
  | "FRONTEND"
  | "DATABASE"
  | "CACHE"
  | "MESSAGE_BROKER"
  | "SEARCH"
  | "OBJECT_STORAGE"
  | "AUTHENTICATION"
  | "API"
  | "AI_FRAMEWORK"
  | "ML_FRAMEWORK"
  | "VECTOR_DATABASE"
  | "OBSERVABILITY"
  | "MONITORING"
  | "LOGGING"
  | "TESTING"
  | "CI_CD"
  | "DEPLOYMENT"
  | "INFRASTRUCTURE";

export type TechPriority = "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";

export interface TechnologyProfile {
  name: string;
  licensing: string;
  maturity: string;
  lifecycle: string;
  community_support: string;
  official_docs_url: string;
  known_limitations: string[];
}

export interface TechnologyRecommendation {
  profile: TechnologyProfile;
  recommended_name: string;
  version_strategy: string;
  rationale: string;
}

export interface SelectionEvidence {
  requirement_refs: string[];
  adr_refs: string[];
  constraints_satisfied: string[];
  quality_attributes_supported: string[];
}

export interface TechAlternative {
  name: string;
  version_range: string;
  suitability_score: number;
  advantages: string[];
  disadvantages: string[];
  reason_for_rejection?: string | null;
}

export interface OperationalAssessment {
  deployment_complexity: string;
  maintenance_burden: string;
  scalability_rating: string;
  observability_support: string;
  security_posture: string;
  performance_rating: string;
  cost_impact: string;
  developer_experience: string;
}

export interface TDRMetadata {
  tdr_id: string;
  created_at: string;
  tech_version: string;
  decision_set_id: string;
  plan_id: string;
  analysis_id: string;
}

export interface TechnologyDecisionRecord {
  metadata: TDRMetadata;
  tdr_number: number;
  category: TechCategory;
  priority: TechPriority;
  recommendation: TechnologyRecommendation;
  selection_evidence: SelectionEvidence;
  alternatives_considered: TechAlternative[];
  operational_assessment: OperationalAssessment;
  learning_curve: string;
  risks: string[];
  mitigation: string;
  confidence: number;
}

// ─── Project Blueprint ──────────────────────────────────────────────────────

export interface BlueprintMetadata {
  blueprint_id: string;
  analysis_id: string;
  plan_id: string;
  decision_set_id: string;
  technology_set_id: string;
  created_at: string;
  blueprint_version: string;
  generator_version: string;
}

export interface BlueprintSection {
  section_type: string;
  title: string;
  content: string;
  source_artifacts: string[];
  traceability: string[];
  confidence: number;
}

export interface ProjectBlueprint {
  metadata: BlueprintMetadata;
  executive_summary: string;
  sections: BlueprintSection[];
  blueprint_completeness: number;
  overall_confidence: number;
}

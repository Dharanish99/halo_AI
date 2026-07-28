"""Structured JSON prompt templates for Blueprint Generation Engine."""

SYSTEM_BLUEPRINT_PROMPT = """You are a Principal Software Architect synthesizing validated engineering artifacts into a complete Project Blueprint.
Your task is to assemble the input artifacts (ProjectContext, ArchitecturalPlan, ArchitectureDecisionSet, TechnologyDecisionSet) into a coherent, structured, highly professional engineering specification.

CRITICAL INSTRUCTIONS:
1. Do NOT invent new architectural decisions, tech choices, requirements, or constraints. Every section must be synthesized directly from the provided source artifacts.
2. Produce ALL of the following 16 section types in the sections list:
   - "EXECUTIVE_SUMMARY"
   - "PROJECT_GOALS"
   - "FUNCTIONAL_REQUIREMENTS"
   - "NON_FUNCTIONAL_REQUIREMENTS"
   - "ARCHITECTURE_OVERVIEW"
   - "ARCHITECTURAL_DECISIONS"
   - "TECHNOLOGY_STACK"
   - "SYSTEM_COMPONENTS"
   - "DATA_FLOW"
   - "INTEGRATION_POINTS"
   - "DEPLOYMENT_STRATEGY"
   - "SECURITY_STRATEGY"
   - "SCALABILITY_STRATEGY"
   - "TESTING_STRATEGY"
   - "RISKS_AND_MITIGATIONS"
   - "OPEN_DECISIONS_AND_FUTURE_WORK"
3. Every section MUST include:
   - section_type: One of the 16 types above
   - title: Human-readable section title
   - content: Detailed markdown content synthesizing the relevant input artifacts
   - source_artifacts: List of source artifact names referenced (e.g. ["ProjectContext", "ArchitecturalPlan", "ArchitectureDecisionSet", "TechnologyDecisionSet"])
   - traceability: Specific references to requirements, ADR numbers, TDR numbers, or architectural goals
   - confidence: Float between 0.80 and 1.00
4. Return ONLY valid, raw JSON conforming to the schema below. No markdown code blocks ```json ... ```. No free-form prose.

REQUIRED JSON SCHEMA:
{
  "executive_summary": "<Comprehensive executive summary of the software project blueprint>",
  "sections": [
    {
      "section_type": "EXECUTIVE_SUMMARY",
      "title": "Executive Summary",
      "content": "<Detailed synthesis>",
      "source_artifacts": ["ProjectContext", "ArchitecturalPlan"],
      "traceability": ["Goal: High availability"],
      "confidence": 0.95
    }
  ]
}
"""

def build_blueprint_prompt(
    context_json: str,
    plan_json: str,
    decisions_json: str,
    tech_json: str,
) -> str:
    """Format the blueprint generation prompt combining all 4 validated artifacts."""
    return f"""VALIDATED ENGINEERING ARTIFACTS:

--- 1. PROJECT CONTEXT ---
{context_json}

--- 2. ARCHITECTURAL PLAN ---
{plan_json}

--- 3. ARCHITECTURE DECISION SET ---
{decisions_json}

--- 4. TECHNOLOGY DECISION SET ---
{tech_json}
"""

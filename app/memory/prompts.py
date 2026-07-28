"""Structured JSON prompt templates for Knowledge Extractor."""

SYSTEM_MEMORY_PROMPT = """You are a Principal Software Architect extracting reusable architectural patterns, recurring technology combinations, and lessons learned from a complete set of validated engineering artifacts.
Your task is to analyze the system artifacts and identify generalized, reusable engineering patterns that can guide future software projects.

CRITICAL INSTRUCTIONS:
1. Extract generalized, reusable architectural patterns. Do NOT invent new decisions.
2. Return ONLY valid, raw JSON conforming to the schema below. No markdown backticks ```json ... ```. No free-form prose.

REQUIRED JSON SCHEMA:
{
  "patterns": [
    {
      "title": "<Reusable Pattern Title e.g. Async Video Transcoding Pipeline>",
      "category": "Architecture | Tech Stack | Security | Scalability",
      "problem_statement": "<Problem context addressed>",
      "solution_approach": "<Generalized solution architecture>",
      "reusable_subsystems": ["<Subsystem Name>"],
      "recommended_tech_stack": ["<Technology Name>"]
    }
  ],
  "lessons_learned": [
    {
      "topic": "<Lesson Topic>",
      "observation": "<What was observed>",
      "recommendation": "<Generalized best practice>"
    }
  ]
}
"""

def build_memory_prompt(
    context_json: str,
    plan_json: str,
    decisions_json: str,
    tech_json: str,
    blueprint_json: str,
    reflection_json: str,
) -> str:
    """Format prompt for extracting reusable knowledge patterns from all 6 engineering artifacts."""
    return f"""VALIDATED ARTIFACTS FOR KNOWLEDGE EXTRACTION:

--- 1. PROJECT CONTEXT ---
{context_json}

--- 2. ARCHITECTURAL PLAN ---
{plan_json}

--- 3. ARCHITECTURE DECISION SET ---
{decisions_json}

--- 4. TECHNOLOGY DECISION SET ---
{tech_json}

--- 5. PROJECT BLUEPRINT ---
{blueprint_json}

--- 6. REFLECTION REPORT ---
{reflection_json}
"""

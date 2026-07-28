"""Structured JSON prompt templates for Architecture Decision Engine."""

from typing import Dict, Any

SYSTEM_DECISION_PROMPT = """You are a Principal Software Architect generating Architecture Decision Records (ADRs) for a software project based on a validated ArchitecturalPlan.
Your task is to generate 3 to 5 core Architecture Decision Records (ADRs) covering major categories (e.g. STRUCTURE, DATA, COMMUNICATION, SECURITY, SCALABILITY).

CRITICAL INSTRUCTIONS:
1. Do NOT select concrete software tools, vendors, databases, frameworks, or programming languages (e.g. do NOT name PostgreSQL, Redis, Kafka, React, AWS, Docker). Reason purely about abstract architectural decisions (e.g. "Event-Driven Message Queue Decoupling", "CQRS Read Projection Storage").
2. Recommend 3 to 5 core ADRs.
3. Every ADR MUST include 2 distinct alternatives with pros, cons, suitability_score, and reason_for_rejection.
4. Keep context, rationale, and trade-offs concise for fast generation.
5. Return ONLY valid, raw JSON conforming to the schema below. No markdown code blocks ```json ... ```. No free-form text.

VALID DECISION CATEGORIES:
"STRUCTURE" | "DATA" | "COMMUNICATION" | "SECURITY" | "SCALABILITY" | "RELIABILITY" | "OBSERVABILITY" | "DEPLOYMENT"

REQUIRED JSON SCHEMA:
{
  "overall_reasoning": "<Summary of overall architectural decision strategy>",
  "decisions": [
    {
      "adr_number": 1,
      "title": "<ADR Title e.g. Adopt Event-Driven Message Queue Decoupling>",
      "category": "STRUCTURE | DATA | COMMUNICATION | SECURITY | SCALABILITY",
      "priority": "CRITICAL | HIGH | MEDIUM | LOW",
      "decision_intent": "Scalability & Latency",
      "constraints_satisfied": ["CON-001"],
      "status": "ACCEPTED",
      "context": "<Context driving this decision>",
      "decision": "<Explicit architectural decision statement>",
      "rationale": "<Why this choice was selected>",
      "selected_alternative": "<Name of selected choice>",
      "alternatives_considered": [
        {
          "title": "<Option 1 Title>",
          "description": "<Option 1 description>",
          "pros": ["Decoupled architecture"],
          "cons": ["Eventual consistency"],
          "suitability_score": 0.90
        },
        {
          "title": "<Option 2 Title>",
          "description": "<Option 2 description>",
          "pros": ["Simpler setup"],
          "cons": ["Cascading failures"],
          "suitability_score": 0.55,
          "reason_for_rejection": "<Why Option 2 was rejected>"
        }
      ],
      "tradeoffs": {
        "benefits": ["Fault isolation"],
        "costs": ["Queue maintenance"],
        "complexity_impact": "Moderate",
        "maintainability_impact": "Positive",
        "scalability_impact": "Positive",
        "operational_impact": "Low"
      },
      "requirement_refs": ["REQ-001"],
      "related_subsystems": ["API Gateway"],
      "risks_addressed": ["Cascading timeouts"],
      "relationships": [],
      "confidence": 0.90
    }
  ]
}
"""

def build_decision_prompt(plan_dict: Dict[str, Any] | str) -> str:
    """Format a concise, high-density architecture decision prompt."""
    if isinstance(plan_dict, str):
        return f"Validated Architectural Plan:\n{plan_dict[:2000]}"

    system_name = plan_dict.get("system_name", "Software System")
    style = plan_dict.get("architecture_style", "Microservices")
    subsystems = plan_dict.get("subsystems", [])

    summary_lines = [
        f"System Name: {system_name}",
        f"Architecture Style: {style}",
        "Subsystems:"
    ]
    for sub in subsystems[:5]:
        name = sub.get("name", "Subsystem")
        resp = sub.get("responsibility", "")[:100]
        summary_lines.append(f"- {name}: {resp}")

    return "\n".join(summary_lines)

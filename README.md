# Halo AI — AI Project Architect

[**Placement and demo guide**](docs/PLACEMENT_GUIDE.md)

[![Python Version](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/framework-FastAPI%20%7C%20Typer%20%7C%20Rich-green.svg)](https://fastapi.tiangolo.com/)
[![LLM Integration](https://img.shields.io/badge/LLM-LiteLLM%20%7C%20Ollama%20Cloud-orange.svg)](https://litellm.ai/)
[![MCP Ecosystem](https://img.shields.io/badge/MCP-Protocol%202024--11--05-purple.svg)](https://modelcontextprotocol.io/)

**Halo** is an AI-powered software architect designed to transform software ideas into fully structured, validated, traceable engineering blueprints, conduct automated design reviews, persist structured engineering knowledge in a Knowledge Graph, and expose capabilities through Model Context Protocol (MCP).

---

## Architecture Overview

```text
External Client (IDE / Agent / Automation tool)
   │
   ▼
MCP Layer (app/mcp/ & app/capabilities/)
   ├── HaloMCPServer -> Stdio JSON-RPC 2.0 Handler (server.py)
   ├── ToolRegistry -> 10 MCP Tools & Schemas (registry.py)
   ├── SessionManager -> Isolated Session Tracking (session.py)
   └── HaloCapabilityEngine -> Transport-Agnostic Capability Facade (engine.py)
   │
   ▼
Halo Core Pipeline (halo analyze | plan | decide | tech | blueprint | reflect | memory)
   ├── Project Understanding Engine (app/understanding/) -> ProjectContext
   ├── Architecture Planning Engine (app/planning/) -> ArchitecturalPlan
   ├── Architecture Decision Engine (app/decisions/) -> ArchitectureDecisionSet (ADRs)
   ├── Technology Selection Engine (app/technology/) -> TechnologyDecisionSet (TDRs)
   ├── Blueprint Generation Engine (app/blueprint/) -> ProjectBlueprint (.md & .json exports)
   ├── Reflection Engine (app/reflection/) -> ReflectionReport (Design Critique)
   └── Memory Engine (app/memory/) -> EngineeringMemory & KnowledgeGraph (.halo_memory/memory.json)
   │
   ▼
Intelligence Layer (app/intelligence/)
   ├── ModelRouter (Role-based Model Registry & Fallbacks)
   └── LLMClient (LiteLLM Client & Ollama Cloud Authorization)
   │
   ▼
LLM Provider (Ollama Cloud / GPT-OSS 120B)
```

---

## Features Implemented

### Milestone 01–02: Foundation & Intelligence Layer
- Role-based model configuration loaded from `config/models.yaml` (`PRIMARY`, `PLANNER`, `CODING`, `REVIEWER`, `SUMMARY`, `ANALYZER`, `DECISION`, `TECHNOLOGY`, `BLUEPRINT`, `REFLECTION`, `MEMORY`).
- Vendor-decoupled `ModelRouter` delegating queries through `LLMClient` (LiteLLM).
- Automatic Ollama Cloud authorization header injection.

### Milestone 03: Project Understanding Engine
- Transforms raw prompts into structured `ProjectContext` (title, requirements, constraints, assumptions, unknowns, domain classifications).
- Calculates deterministic confidence scores and outputs `ReadinessStatus` (`READY`, `NEEDS_CLARIFICATION`, `NOT_READY`).
- Generates prioritized clarification questions when critical context is missing.

### Milestone 04: Architecture Planning Engine
- Transforms `ProjectContext` into an `ArchitecturalPlan` (`ArchitectureStyle` Enum, major subsystems, quality attributes, architectural risks).
- Evaluates requirement traceability (`requirement_refs`) and computes deterministic `planning_completeness`.

### Milestone 05: Architecture Decision Engine
- Evaluates architectural trade-offs and generates explicit Architecture Decision Records (`ADR`).
- Includes `decision_intent`, `constraints_satisfied`, `DecisionPriority` Enum (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`), alternative comparisons, and graph dependencies (`decision_graph`).

### Milestone 06: Technology Selection Engine
- Recommends concrete, battle-tested production technologies (`TechnologyDecisionRecord`).
- Compares 3+ alternatives per category with comparative suitability scores (`0.0`–`1.0`).
- Captures `TechnologyProfile` metadata, standardized `version_strategy`, `SelectionEvidence`, operational assessments, and inter-stack `CompatibilityEdge` links.

### Milestone 07: Blueprint Generation Engine
- Synthesizes all previously validated engineering artifacts (`ProjectContext`, `ArchitecturalPlan`, `ArchitectureDecisionSet`, `TechnologyDecisionSet`) into a single source of truth engineering specification (`ProjectBlueprint`).
- Strictly non-hallucinatory synthesis (`temperature=0.1`).
- Validates provenance links (`analysis_id`, `plan_id`, `decision_set_id`, `technology_set_id`) across 16 blueprint sections.
- Computes deterministic `blueprint_completeness` (0.0 to 1.0).
- Automatically exports to formatted Markdown (`.md`) and machine-readable JSON (`.json`) files.

### Milestone 08: Reflection & Self-Review Engine
- Performs a senior architect design review over the completed `ProjectBlueprint` and all upstream artifacts without regenerating architecture (`temperature=0.1`).
- Evaluates quality, consistency, traceability, security, scalability, performance, maintainability, and testability.
- Generates structured `ReflectionFinding` items (`finding_id`, `category`, `severity`, `title`, `description`, `affected_artifacts`, `source_references`, `recommendation`, `expected_benefit`).
- Deduplicates findings and calculates numerical sub-scores (`traceability_score`, `consistency_score`, `architecture_score`, `technology_score`, `overall_quality_score`) and `reflection_completeness`.

### Milestone 09: Persistent Memory & Knowledge Graph
- Persists all validated engineering artifacts into local disk storage (`.halo_memory/memory.json`).
- Synthesizes a strongly typed `KnowledgeGraph` (`GraphNode`, `GraphEdge`, `EntityType`, `RelationType`) modeling relationships across requirements, subsystems, ADRs, TDRs, risks, mitigations, and blueprint sections.
- Extracts reusable `EngineeringPattern` items and lessons learned (`temperature=0.0`).
- Enforces strict duplicate detection during graph ingestion.
- Provides deterministic Query APIs (`find_related_decisions`, `find_technology_combinations`, `find_previous_risks`, `find_reusable_patterns`, `find_projects_using_technology`).

### Milestone 10: MCP Ecosystem & Engineering Platform
- Exposes Halo's complete engineering pipeline as an extensible platform via Model Context Protocol (MCP 2024-11-05).
- Decouples transport layers via `HaloCapabilityEngine` facade (`analyze_project`, `plan_architecture`, `make_architecture_decisions`, `select_technology`, `generate_blueprint`, `review_blueprint`, `update_memory`, `query_memory`, `find_patterns`, `find_related_projects`).
- Enforces thread-safe session isolation (`SessionManager`) tracking `session_id`, `project_id`, artifact chains, and stage transitions.
- Supports stdio JSON-RPC 2.0 protocol mode (`HaloMCPServer`) for integration with IDEs (Cursor, Windsurf, Claude Desktop) and external AI agents.

---

## Installation & Setup

1. **Clone & Setup Environment**
   ```bash
   uv sync
   ```

2. **Configure Environment Variables**
   Ensure `.env` contains:
   ```ini
   OLLAMA_API_KEY=your_ollama_api_key
   OLLAMA_BASE_URL=https://ollama.com
   MODEL=ollama/gpt-oss:120b-cloud
   ```

3. **Verify Installation**
   ```bash
   uv run halo version
   uv run halo health
   ```

---

## CLI Commands

### Pipeline Commands
- `halo analyze "<idea>"` — Analyze project idea and output ProjectContext.
- `halo plan "<idea>"` — Generate system architecture plan and subsystem boundaries.
- `halo decide "<idea>"` — Execute architecture decision engine and output ADRs.
- `halo tech "<idea>"` — Select concrete technologies and evaluate stack compatibility.
- `halo blueprint "<idea>"` — Synthesize validated artifacts into Project Blueprint (.md & .json).
- `halo reflect "<idea>"` — Perform design reflection critique over all artifacts.
- `halo memory "<idea>"` — Execute full 7-stage pipeline and persist to Knowledge Graph.

### MCP Ecosystem Commands (`halo mcp`)
- `halo mcp start` — Start the Halo MCP Server in stdio JSON-RPC protocol mode.
- `halo mcp status` — Display MCP Server status, registered tools count, and transport layer.
- `halo mcp tools` — List all registered MCP tools and JSON schemas in a Rich table.
- `halo mcp sessions` — List active engineering sessions and state descriptors.
- `halo mcp memory` — Execute read-only memory queries through MCP Capability Layer.

---

## Running Unit Tests

Run the full pytest suite:
```bash
uv run pytest -v
```
Output:
```text
======================= 65 passed, 4 warnings in 2.23s ========================
```

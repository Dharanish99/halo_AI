"""BlueprintExporter rendering ProjectBlueprint to Markdown and JSON export formats."""

import json
from pathlib import Path
from typing import Optional, Tuple
from loguru import logger

from app.blueprint.models import ProjectBlueprint, SectionType


class BlueprintExporter:
    """Exporter rendering ProjectBlueprint objects into Markdown (.md) and JSON (.json) files."""

    def export(
        self,
        blueprint: ProjectBlueprint,
        output_dir: Optional[Path | str] = None,
    ) -> Tuple[str, str]:
        """Export ProjectBlueprint to both Markdown and JSON files.

        Args:
            blueprint: Validated ProjectBlueprint object.
            output_dir: Target directory (defaults to 'exports/blueprints').

        Returns:
            Tuple[str, str]: Absolute file paths to exported Markdown and JSON files.
        """
        if output_dir is None:
            target_dir = Path("exports/blueprints")
        else:
            target_dir = Path(output_dir)

        target_dir.mkdir(parents=True, exist_ok=True)

        file_stem = f"halo_blueprint_{blueprint.metadata.blueprint_id[:8]}"
        md_file = target_dir / f"{file_stem}.md"
        json_file = target_dir / f"{file_stem}.json"

        # 1. Export Markdown
        md_content = self.render_markdown(blueprint)
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(md_content)

        # 2. Export JSON
        json_content = blueprint.model_dump_json(indent=2)
        with open(json_file, "w", encoding="utf-8") as f:
            f.write(json_content)

        logger.info(f"Exported ProjectBlueprint to Markdown ('{md_file}') and JSON ('{json_file}').")

        return str(md_file.resolve()), str(json_file.resolve())

    def render_markdown(self, blueprint: ProjectBlueprint) -> str:
        """Render a ProjectBlueprint to clean, professional Markdown text."""
        meta = blueprint.metadata
        lines = [
            f"# 🏗️ Project Blueprint - {meta.blueprint_id[:8]}",
            "",
            "> **Halo AI Project Architect Engineering Specification**",
            f"> **Blueprint ID:** `{meta.blueprint_id}` | **Version:** `{meta.blueprint_version}` | **Date:** `{meta.created_at[:10]}`",
            "",
            "---",
            "",
            "## 📋 Executive Summary",
            "",
            blueprint.executive_summary or "Synthesis of project requirements, architecture, ADR decisions, and technology stack.",
            "",
            "---",
            "",
            "## 🔍 Artifact Provenance & Traceability",
            "",
            "| Artifact Layer | Unique Identification ID |",
            "| :--- | :--- |",
            f"| **1. Project Context (Discovery)** | `{meta.analysis_id or 'N/A'}` |",
            f"| **2. Architectural Plan (Planning)** | `{meta.plan_id or 'N/A'}` |",
            f"| **3. Architecture Decision Set (ADRs)** | `{meta.decision_set_id or 'N/A'}` |",
            f"| **4. Technology Decision Set (TDRs)** | `{meta.technology_set_id or 'N/A'}` |",
            "",
            "---",
            "",
            "## 📐 Blueprint Engineering Sections",
            "",
        ]

        for idx, sec in enumerate(blueprint.sections, 1):
            lines.append(f"### {idx}. {sec.title}")
            lines.append("")
            lines.append(sec.content)
            lines.append("")

            if sec.source_artifacts or sec.traceability:
                sources_str = ", ".join([f"`{s}`" for s in sec.source_artifacts]) if sec.source_artifacts else "N/A"
                trace_str = ", ".join([f"`{t}`" for t in sec.traceability]) if sec.traceability else "N/A"
                lines.append(f"> **Source Artifacts:** {sources_str}  ")
                lines.append(f"> **Traceability References:** {trace_str}  ")
                lines.append(f"> **Confidence Score:** `{sec.confidence:.2f}` / 1.00")
                lines.append("")

            lines.append("---")
            lines.append("")

        lines.append(f"_Generated deterministically by Halo AI Blueprint Engine v{meta.generator_version}._")

        return "\n".join(lines)

"""MemoryStorage handling persistent disk storage, duplicate detection, and deterministic Query APIs."""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Set
from loguru import logger

from app.memory.models import (
    EngineeringMemory,
    KnowledgeGraph,
    GraphNode,
    GraphEdge,
    EngineeringPattern,
    EntityType,
    RelationType,
)


class MemoryStorage:
    """Storage manager persisting EngineeringMemory to local JSON disk storage and providing Query APIs."""

    def __init__(self, storage_dir: Optional[Path | str] = None) -> None:
        """Initialize MemoryStorage with persistent directory path."""
        if storage_dir is None:
            self.storage_dir = Path(".halo_memory")
        else:
            self.storage_dir = Path(storage_dir)

        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.file_path = self.storage_dir / "memory.json"
        self.memory = self._load_or_create()

    def _load_or_create(self) -> EngineeringMemory:
        """Load existing EngineeringMemory from JSON file or create new."""
        if not self.file_path.exists():
            logger.info(f"Memory storage file '{self.file_path}' does not exist. Initializing empty EngineeringMemory.")
            return EngineeringMemory()

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                raw_json = json.load(f)
            return EngineeringMemory.model_validate(raw_json)
        except Exception as err:
            logger.error(f"Failed to load memory file '{self.file_path}': {err}. Reverting to fresh memory instance.")
            return EngineeringMemory()

    def save(self) -> str:
        """Persist current EngineeringMemory to JSON disk storage."""
        with open(self.file_path, "w", encoding="utf-8") as f:
            f.write(self.memory.model_dump_json(indent=2))
        logger.info(f"Persisted EngineeringMemory to '{self.file_path.resolve()}'.")
        return str(self.file_path.resolve())

    def ingest_graph(self, new_graph: KnowledgeGraph) -> Tuple[int, int, int]:
        """Ingest a new KnowledgeGraph with duplicate detection and node deduplication.

        Returns:
            Tuple[int, int, int]: (new_nodes_added, new_edges_added, deduplicated_nodes_count)
        """
        existing_nodes_by_id = {n.node_id: n for n in self.memory.graph.nodes}
        existing_nodes_by_label = {f"{n.entity_type.value}:{n.label.strip().lower()}": n for n in self.memory.graph.nodes}

        nodes_added = 0
        nodes_deduped = 0
        node_id_remap: Dict[str, str] = {}

        for n in new_graph.nodes:
            label_key = f"{n.entity_type.value}:{n.label.strip().lower()}"

            if n.node_id in existing_nodes_by_id:
                nodes_deduped += 1
                node_id_remap[n.node_id] = n.node_id
            elif label_key in existing_nodes_by_label:
                nodes_deduped += 1
                canonical_node = existing_nodes_by_label[label_key]
                node_id_remap[n.node_id] = canonical_node.node_id
            else:
                self.memory.graph.nodes.append(n)
                existing_nodes_by_id[n.node_id] = n
                existing_nodes_by_label[label_key] = n
                nodes_added += 1

        existing_edges_set = {
            (e.source_id, e.target_id, e.relation_type.value) for e in self.memory.graph.edges
        }
        edges_added = 0

        for e in new_graph.edges:
            src = node_id_remap.get(e.source_id, e.source_id)
            tgt = node_id_remap.get(e.target_id, e.target_id)
            edge_key = (src, tgt, e.relation_type.value)

            if edge_key not in existing_edges_set:
                existing_edges_set.add(edge_key)
                remapped_edge = GraphEdge(
                    edge_id=e.edge_id,
                    source_id=src,
                    target_id=tgt,
                    relation_type=e.relation_type,
                    properties=e.properties,
                )
                self.memory.graph.edges.append(remapped_edge)
                edges_added += 1

        logger.info(f"Ingested Graph: Added {nodes_added} nodes, {edges_added} edges, Deduplicated {nodes_deduped} nodes.")
        return nodes_added, edges_added, nodes_deduped

    def add_patterns(self, patterns: List[EngineeringPattern]) -> int:
        """Add new EngineeringPattern items avoiding duplicate titles."""
        existing_titles = {p.title.strip().lower() for p in self.memory.patterns}
        added = 0

        for p in patterns:
            if p.title.strip().lower() not in existing_titles:
                existing_titles.add(p.title.strip().lower())
                self.memory.patterns.append(p)
                added += 1

        return added

    # --- Query APIs ---

    def find_related_decisions(self, subsystem: str) -> List[Dict[str, Any]]:
        """Find Architecture Decision Records impacting a specific subsystem."""
        sub_lower = subsystem.strip().lower()
        results = []

        for node in self.memory.graph.nodes:
            if node.entity_type == EntityType.ARCHITECTURE_DECISION:
                label_match = sub_lower in node.label.lower()
                prop_match = any(sub_lower in str(v).lower() for v in node.properties.values())
                if label_match or prop_match:
                    results.append({"node_id": node.node_id, "label": node.label, "properties": node.properties, "provenance": node.provenance})

        return results

    def find_technology_combinations(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Find recurring technology choices and compatibility edges."""
        cat_lower = category.strip().lower() if category else None
        results = []

        for node in self.memory.graph.nodes:
            if node.entity_type == EntityType.TECHNOLOGY:
                node_cat = str(node.properties.get("category", "")).lower()
                if not cat_lower or cat_lower in node_cat or cat_lower in node.label.lower():
                    results.append({"name": node.label, "category": node.properties.get("category"), "version_strategy": node.properties.get("version_strategy"), "licensing": node.properties.get("licensing")})

        return results

    def find_previous_risks(self, severity: Optional[str] = None) -> List[Dict[str, Any]]:
        """Find previously recorded risks and their associated mitigations."""
        sev_upper = severity.strip().upper() if severity else None
        results = []

        for node in self.memory.graph.nodes:
            if node.entity_type == EntityType.RISK:
                risk_sev = str(node.properties.get("severity", "")).upper()
                if not sev_upper or risk_sev == sev_upper:
                    results.append({"risk": node.label, "severity": risk_sev, "rationale": node.properties.get("rationale"), "provenance": node.provenance})

        return results

    def find_reusable_patterns(self, domain: Optional[str] = None) -> List[EngineeringPattern]:
        """Find reusable architectural patterns matching a domain query."""
        dom_lower = domain.strip().lower() if domain else None
        if not dom_lower:
            return self.memory.patterns

        return [
            p for p in self.memory.patterns
            if dom_lower in p.title.lower() or dom_lower in p.category.lower() or dom_lower in p.problem_statement.lower()
        ]

    def find_projects_using_technology(self, tech_name: str) -> List[str]:
        """Find project titles using a specific technology."""
        t_lower = tech_name.strip().lower()
        matching_projects: Set[str] = set()

        for node in self.memory.graph.nodes:
            if node.entity_type == EntityType.TECHNOLOGY and t_lower in node.label.lower():
                project_title = node.provenance.get("title")
                if project_title:
                    matching_projects.add(project_title)

        return sorted(list(matching_projects))

    def find_lessons_learned() -> List[Dict[str, Any]]:
        """Return all stored lessons learned across project reviews."""
        return self.memory.lessons_learned

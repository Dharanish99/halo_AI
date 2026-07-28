"""KnowledgeGraphBuilder synthesizing KnowledgeGraph nodes and directed edges from validated artifacts."""

from typing import List, Dict, Any
from loguru import logger

from app.understanding.models import ProjectContext
from app.planning.models import ArchitecturalPlan
from app.decisions.models import ArchitectureDecisionSet
from app.technology.models import TechnologyDecisionSet
from app.blueprint.models import ProjectBlueprint
from app.reflection.models import ReflectionReport
from app.memory.models import (
    KnowledgeGraph,
    GraphNode,
    GraphEdge,
    EntityType,
    RelationType,
)


class KnowledgeGraphBuilder:
    """Builder synthesizing KnowledgeGraph nodes and directed edges across all 6 validated engineering artifacts."""

    def build_graph(
        self,
        context: ProjectContext,
        plan: ArchitecturalPlan,
        decision_set: ArchitectureDecisionSet,
        tech_set: TechnologyDecisionSet,
        blueprint: ProjectBlueprint,
        reflection_report: ReflectionReport,
    ) -> KnowledgeGraph:
        """Construct KnowledgeGraph with typed nodes, directed edges, and complete provenance.

        Args:
            context: ProjectContext
            plan: ArchitecturalPlan
            decision_set: ArchitectureDecisionSet
            tech_set: TechnologyDecisionSet
            blueprint: ProjectBlueprint
            reflection_report: ReflectionReport

        Returns:
            KnowledgeGraph: Nodes and directed edges representing system relationships.
        """
        nodes: List[GraphNode] = []
        edges: List[GraphEdge] = []
        node_map: Dict[str, GraphNode] = {}

        def add_node(node: GraphNode) -> GraphNode:
            if node.node_id not in node_map:
                node_map[node.node_id] = node
                nodes.append(node)
            return node

        def add_edge(edge: GraphEdge) -> None:
            edges.append(edge)

        prov_base = {
            "title": context.title,
            "analysis_id": plan.metadata.analysis_id or context.title,
            "plan_id": plan.metadata.plan_id,
            "decision_set_id": decision_set.set_id,
            "technology_set_id": tech_set.set_id,
            "blueprint_id": blueprint.metadata.blueprint_id,
            "report_id": reflection_report.metadata.report_id,
        }

        # 1. PROJECT Node
        project_node_id = f"project-{context.title.lower().replace(' ', '-')[:20]}"
        project_node = add_node(
            GraphNode(
                node_id=project_node_id,
                entity_type=EntityType.PROJECT,
                label=context.title,
                properties={"project_type": context.project_type, "primary_domain": context.primary_domain, "summary": context.summary},
                provenance=prov_base,
            )
        )

        # 2. REQUIREMENT Nodes
        req_nodes: Dict[str, GraphNode] = {}
        for req in (context.functional_requirements + context.non_functional_requirements):
            req_id = f"req-{req.title.lower().replace(' ', '-')[:20]}"
            r_node = add_node(
                GraphNode(
                    node_id=req_id,
                    entity_type=EntityType.REQUIREMENT,
                    label=req.title,
                    properties={"category": req.category, "description": req.description},
                    provenance=prov_base,
                )
            )
            req_nodes[req.title.strip().lower()] = r_node
            add_edge(
                GraphEdge(
                    source_id=project_node_id,
                    target_id=req_id,
                    relation_type=RelationType.SATISFIES,
                    properties={"notes": "Project functional/non-functional requirement"},
                )
            )

        # 3. SUBSYSTEM Nodes
        sub_nodes: Dict[str, GraphNode] = {}
        for sub in plan.major_subsystems:
            sub_id = f"subsystem-{sub.name.lower().replace(' ', '-')[:20]}"
            s_node = add_node(
                GraphNode(
                    node_id=sub_id,
                    entity_type=EntityType.SUBSYSTEM,
                    label=sub.name,
                    properties={"responsibility": sub.responsibility, "capabilities": sub.key_capabilities},
                    provenance=prov_base,
                )
            )
            sub_nodes[sub.name.strip().lower()] = s_node
            add_edge(
                GraphEdge(
                    source_id=sub_id,
                    target_id=project_node_id,
                    relation_type=RelationType.IMPLEMENTS,
                    properties={"notes": "Architectural subsystem component"},
                )
            )

        # 4. ARCHITECTURE_DECISION Nodes (ADRs)
        adr_nodes: Dict[str, GraphNode] = {}
        for adr in decision_set.decisions:
            adr_id = f"adr-{adr.adr_number:03d}"
            a_node = add_node(
                GraphNode(
                    node_id=adr_id,
                    entity_type=EntityType.ARCHITECTURE_DECISION,
                    label=f"ADR-{adr.adr_number:03d}: {adr.title}",
                    properties={
                        "category": adr.category.value,
                        "priority": adr.priority.value,
                        "decision": adr.decision,
                        "selected_alternative": adr.selected_alternative,
                    },
                    provenance=prov_base,
                )
            )
            adr_nodes[f"adr-{adr.adr_number}"] = a_node
            adr_nodes[adr.title.strip().lower()] = a_node

            # Connect ADR to Subsystems
            for rel_sub in adr.related_subsystems:
                sub_key = rel_sub.strip().lower()
                if sub_key in sub_nodes:
                    add_edge(
                        GraphEdge(
                            source_id=adr_id,
                            target_id=sub_nodes[sub_key].node_id,
                            relation_type=RelationType.AFFECTS,
                            properties={"notes": "ADR subsystem impact"},
                        )
                    )

        # 5. TECHNOLOGY_DECISION & TECHNOLOGY Nodes (TDRs)
        tech_nodes: Dict[str, GraphNode] = {}
        for tdr in tech_set.recommendations:
            rec = tdr.recommendation
            t_name = rec.recommended_name
            tech_id = f"tech-{t_name.lower().replace(' ', '-')[:20]}"
            t_node = add_node(
                GraphNode(
                    node_id=tech_id,
                    entity_type=EntityType.TECHNOLOGY,
                    label=t_name,
                    properties={
                        "category": tdr.category.value,
                        "version_strategy": rec.version_strategy,
                        "licensing": rec.profile.licensing,
                        "rationale": rec.rationale,
                    },
                    provenance=prov_base,
                )
            )
            tech_nodes[t_name.strip().lower()] = t_node

            # Connect Technology to ADRs cited in selection_evidence
            for adr_ref in tdr.selection_evidence.adr_refs:
                adr_key = adr_ref.strip().lower()
                if adr_key in adr_nodes:
                    add_edge(
                        GraphEdge(
                            source_id=tech_id,
                            target_id=adr_nodes[adr_key].node_id,
                            relation_type=RelationType.DERIVED_FROM,
                            properties={"notes": "TDR technology derived from ADR decision"},
                        )
                    )

        # Connect inter-stack Compatibility Edges
        for edge in tech_set.compatibility_matrix:
            src_key = edge.source_tech.strip().lower()
            tgt_key = edge.target_tech.strip().lower()
            if src_key in tech_nodes and tgt_key in tech_nodes:
                add_edge(
                    GraphEdge(
                        source_id=tech_nodes[src_key].node_id,
                        target_id=tech_nodes[tgt_key].node_id,
                        relation_type=RelationType.RELATED_TO,
                        properties={"compatibility_status": edge.compatibility_status, "notes": edge.notes},
                    )
                )

        # 6. RISK & MITIGATION Nodes
        for risk_item in plan.architectural_risks:
            r_id = f"risk-{risk_item.risk.lower().replace(' ', '-')[:20]}"
            m_id = f"mitigation-{risk_item.mitigation.lower().replace(' ', '-')[:20]}"

            r_node = add_node(
                GraphNode(
                    node_id=r_id,
                    entity_type=EntityType.RISK,
                    label=f"Risk: {risk_item.risk[:30]}",
                    properties={"severity": risk_item.severity.value, "rationale": risk_item.rationale},
                    provenance=prov_base,
                )
            )
            m_node = add_node(
                GraphNode(
                    node_id=m_id,
                    entity_type=EntityType.MITIGATION,
                    label=f"Mitigation: {risk_item.mitigation[:30]}",
                    properties={"strategy": risk_item.mitigation},
                    provenance=prov_base,
                )
            )

            add_edge(
                GraphEdge(
                    source_id=m_node.node_id,
                    target_id=r_node.node_id,
                    relation_type=RelationType.MITIGATES,
                    properties={"notes": "Risk mitigation strategy"},
                )
            )

        # 7. REFLECTION_FINDING Nodes
        for finding in reflection_report.findings:
            f_id = f"finding-{finding.finding_id[:8]}"
            f_node = add_node(
                GraphNode(
                    node_id=f_id,
                    entity_type=EntityType.REFLECTION_FINDING,
                    label=f"Finding: {finding.title[:30]}",
                    properties={
                        "category": finding.category.value,
                        "severity": finding.severity.value,
                        "recommendation": finding.recommendation,
                    },
                    provenance=prov_base,
                )
            )
            add_edge(
                GraphEdge(
                    source_id=f_id,
                    target_id=project_node_id,
                    relation_type=RelationType.AFFECTS,
                    properties={"notes": "Design review observation"},
                )
            )

        logger.info(f"Constructed KnowledgeGraph: {len(nodes)} nodes, {len(edges)} directed edges.")
        return KnowledgeGraph(nodes=nodes, edges=edges)

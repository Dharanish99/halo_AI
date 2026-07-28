"""CLI Interface for Halo AI using Intelligence Layer, Understanding Engine, Planning Engine, Decision Engine, Technology Engine, Blueprint Engine, Reflection Engine, Memory Engine, Capability Layer, MCP Ecosystem, Typer, and Rich."""

import sys
import time
import json
import httpx
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from loguru import logger

from app import __version__
from app.config import get_settings
from app.intelligence import (
    ModelRouter,
    Prompt,
    ModelRole,
    IntelligenceError,
)
from app.understanding import (
    ProjectAnalyzer,
    AnalysisError,
    ReadinessStatus,
    QuestionPriority,
)
from app.planning import (
    ArchitecturePlanner,
    PlanningError,
    IncompleteAnalysisError,
    RiskSeverity,
    UrgencyLevel,
)
from app.decisions import (
    ArchitectureDecisionEngine,
    DecisionError,
    DecisionCategory,
    DecisionPriority,
    ADRStatus,
    RelationshipType,
)
from app.technology import (
    TechnologySelectionEngine,
    TechnologySelectionError,
    TechCategory,
    TechPriority,
    ComplexityLevel,
    MaturityLevel,
)
from app.blueprint import (
    BlueprintGenerationEngine,
    BlueprintGenerationError,
    SectionType,
)
from app.reflection import (
    ReflectionEngine,
    ReflectionError,
    ReflectionCategory,
    FindingSeverity,
)
from app.memory import (
    MemoryEngine,
    MemoryError,
    EntityType,
    RelationType,
)
from app.capabilities import HaloCapabilityEngine
from app.mcp import (
    HaloMCPServer,
    ToolRegistry,
    SessionManager,
    MCPRequest,
    MCPResponse,
)

# Ensure UTF-8 output encoding on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

app = typer.Typer(
    name="halo",
    help="Halo - AI Project Architect (Milestones 01-10 Foundation)",
    add_completion=False,
)

mcp_app = typer.Typer(name="mcp", help="Halo MCP Ecosystem & Server interface")
app.add_typer(mcp_app, name="mcp")

console = Console()


@app.command("version")
def version_cmd() -> None:
    """Display Halo version, Python version, and configured role models."""
    settings = get_settings()
    router = ModelRouter(
        config=settings.get_intelligence_config(),
        api_key=settings.OLLAMA_API_KEY,
        base_url=settings.OLLAMA_BASE_URL,
    )

    table = Table(title="Halo System Information", border_style="cyan", show_header=True)
    table.add_column("Component", style="bold white")
    table.add_column("Value", style="cyan")

    table.add_row("Halo Version", __version__)
    table.add_row("Python Version", sys.version.split()[0])
    table.add_row("Ollama Base URL", settings.OLLAMA_BASE_URL)
    
    for role in ModelRole:
        table.add_row(f"Role Model [{role.value}]", router.get_role_model(role))

    console.print(table)


@app.command("health")
def health_cmd() -> None:
    """Verify provider connectivity, active models, latency, and YAML configuration status."""
    settings = get_settings()
    config = settings.get_intelligence_config()

    table = Table(title="Halo System Health Check", border_style="cyan", show_header=True)
    table.add_column("Component", style="bold white")
    table.add_column("Status", style="bold")
    table.add_column("Details", style="dim")

    # 1. Configuration Status
    config_ok = bool(config and config.models)
    roles_mapped = ", ".join([r.value for r in config.models.keys()])
    table.add_row(
        "Configuration Status",
        "[green]PASS[/green]" if config_ok else "[red]FAIL[/red]",
        f"Loaded config/models.yaml ({len(config.models)} roles: {roles_mapped})",
    )

    # 2. Active Model Mappings
    primary_model = config.get_role_spec(ModelRole.PRIMARY).model
    table.add_row(
        "Active Models",
        "[green]PASS[/green]",
        f"Primary: {primary_model} | Provider: {config.provider.default}",
    )

    # 3. Provider Reachability & Latency Measurement
    latency_ms = 0.0
    conn_ok = False
    conn_details = ""
    try:
        start_time = time.perf_counter()
        resp = httpx.get(settings.OLLAMA_BASE_URL, timeout=5.0, follow_redirects=True)
        latency_ms = (time.perf_counter() - start_time) * 1000

        if resp.status_code < 500:
            conn_ok = True
            conn_details = f"Connected to {settings.OLLAMA_BASE_URL} (HTTP {resp.status_code})"
        else:
            conn_details = f"HTTP Error status {resp.status_code} from {settings.OLLAMA_BASE_URL}"
    except Exception as err:
        conn_details = f"Connection failed: {err}"

    table.add_row(
        "Provider Reachable",
        "[green]PASS[/green]" if conn_ok else "[yellow]WARNING[/yellow]",
        conn_details,
    )

    table.add_row(
        "Average Latency",
        "[green]PASS[/green]" if conn_ok else "[dim]N/A[/dim]",
        f"{latency_ms:.1f} ms" if conn_ok else "Unreachable",
    )

    console.print(table)


@app.command("analyze")
def analyze_cmd(
    idea: str = typer.Argument(..., help="The software project idea to analyze"),
) -> None:
    """Analyze a software project idea and output structured ProjectContext & readiness decision."""
    if not idea or not idea.strip():
        console.print("[bold red]Error:[/bold red] Idea prompt cannot be empty.")
        raise typer.Exit(code=1)

    settings = get_settings()
    router = ModelRouter(
        config=settings.get_intelligence_config(),
        api_key=settings.OLLAMA_API_KEY,
        base_url=settings.OLLAMA_BASE_URL,
    )
    analyzer = ProjectAnalyzer(router=router)

    with console.status("[bold cyan]Project Understanding Engine is analyzing your idea...[/bold cyan]", spinner="dots"):
        try:
            result = analyzer.analyze(idea)
        except AnalysisError as err:
            console.print(f"\n[bold red]Analysis Error:[/bold red] {err}")
            raise typer.Exit(code=1)
        except Exception as err:
            console.print(f"\n[bold red]Unexpected Error:[/bold red] {err}")
            raise typer.Exit(code=1)

    ctx = result.context
    meta = result.metadata

    # Render Project Overview Panel
    console.print(
        Panel(
            f"[bold]Project Title:[/bold] {ctx.title}\n"
            f"[bold]Project Type:[/bold] {ctx.project_type} | [bold]Primary Domain:[/bold] {ctx.primary_domain}\n"
            f"[bold]Secondary Domains:[/bold] {', '.join(ctx.secondary_domains) if ctx.secondary_domains else 'None'}\n"
            f"[bold]Tags:[/bold] {', '.join(ctx.tags) if ctx.tags else 'None'}\n"
            f"[bold]Target Users:[/bold] {', '.join(ctx.target_users) if ctx.target_users else 'Unspecified'}\n"
            f"[bold]Target Platforms:[/bold] {', '.join(ctx.platforms) if ctx.platforms else 'Unspecified'}\n"
            f"[bold]Summary:[/bold] {ctx.summary}",
            title="[bold cyan]Project Overview[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )

    # Render Requirements Table
    if ctx.functional_requirements or ctx.non_functional_requirements:
        req_table = Table(title="Project Requirements", border_style="cyan", show_header=True)
        req_table.add_column("Type", style="bold white")
        req_table.add_column("Category", style="dim")
        req_table.add_column("Requirement Title", style="cyan")
        req_table.add_column("Description", style="white")

        for r in ctx.functional_requirements:
            req_table.add_row("FUNCTIONAL", r.category or "General", r.title, r.description)
        for r in ctx.non_functional_requirements:
            req_table.add_row("NON-FUNCTIONAL", r.category or "Quality", r.title, r.description)

        console.print(req_table)

    # Render Readiness & Confidence Panel
    readiness_color = (
        "green" if result.readiness == ReadinessStatus.READY
        else ("yellow" if result.readiness == ReadinessStatus.NEEDS_CLARIFICATION else "red")
    )

    status_panel_content = (
        f"[bold]Readiness Status:[/bold] [{readiness_color}]{result.readiness.value}[/{readiness_color}]\n"
        f"[bold]Deterministic Confidence Score:[/bold] [bold cyan]{ctx.overall_confidence:.2f}[/bold cyan] / 1.00\n"
        f"[bold]Analysis ID:[/bold] {meta.analysis_id}\n"
        f"[bold]Timestamp (UTC):[/bold] {meta.created_at} | [bold]Schema Version:[/bold] {meta.schema_version}\n"
        f"[bold]Duration:[/bold] {result.analysis_duration_seconds:.2f}s | [bold]Model Used:[/bold] {result.model_used}"
    )

    console.print(
        Panel(
            status_panel_content,
            title="[bold cyan]Readiness & Confidence Evaluation[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


@app.command("plan")
def plan_cmd(
    idea: str = typer.Argument(..., help="The software project idea to plan architecture for"),
    force: bool = typer.Option(False, "--force", "-f", help="Bypass ReadinessStatus gate and force plan generation"),
) -> None:
    """Analyze project idea and generate an ArchitecturalPlan via ArchitecturePlanner."""
    if not idea or not idea.strip():
        console.print("[bold red]Error:[/bold red] Idea prompt cannot be empty.")
        raise typer.Exit(code=1)

    settings = get_settings()
    router = ModelRouter(
        config=settings.get_intelligence_config(),
        api_key=settings.OLLAMA_API_KEY,
        base_url=settings.OLLAMA_BASE_URL,
    )
    analyzer = ProjectAnalyzer(router=router)
    planner = ArchitecturePlanner(router=router)

    with console.status("[bold cyan]Analyzing project understanding context...[/bold cyan]", spinner="dots"):
        try:
            analysis_result = analyzer.analyze(idea)
        except Exception as err:
            console.print(f"\n[bold red]Project Understanding Analysis Failed:[/bold red] {err}")
            raise typer.Exit(code=1)

    ctx = analysis_result.context

    if not force and (analysis_result.readiness != ReadinessStatus.READY or ctx.overall_confidence < 0.70):
        console.print(
            Panel(
                f"[bold red]Planning Rejected:[/bold red] ProjectContext status is [bold]{analysis_result.readiness.value}[/bold] (Confidence: {ctx.overall_confidence:.2f} / 1.00).\n"
                f"High-impact clarification questions must be resolved before planning can begin.\n"
                f"Run [bold cyan]halo analyze[/bold cyan] to view full discovery questions, or use [bold cyan]--force[/bold cyan] to override.",
                title="[bold red]Architecture Planning Gate Rejection[/bold red]",
                border_style="red",
                padding=(1, 2),
            )
        )
        raise typer.Exit(code=1)

    with console.status("[bold cyan]Architecture Planning Engine is reasoning about system architecture...[/bold cyan]", spinner="dots"):
        try:
            planning_result = planner.plan(
                context=ctx,
                force=force,
                analysis_id=analysis_result.metadata.analysis_id,
            )
        except Exception as err:
            console.print(f"\n[bold red]Planning Error:[/bold red] {err}")
            raise typer.Exit(code=1)

    plan = planning_result.plan
    meta = planning_result.metadata

    console.print(
        Panel(
            f"[bold]Architecture Style:[/bold] [bold cyan]{plan.architecture_style.value}[/bold cyan]\n"
            f"[bold]Style Confidence:[/bold] {plan.style_confidence:.2f} / 1.00\n"
            f"[bold]Style Reasoning:[/bold] {plan.style_reasoning}",
            title="[bold cyan]Architectural Style & Strategy[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


@app.command("decide")
def decide_cmd(
    idea: str = typer.Argument(..., help="The software project idea to generate architecture decisions for"),
    force: bool = typer.Option(False, "--force", "-f", help="Bypass ReadinessStatus gate and force decision generation"),
) -> None:
    """Execute full pipeline (Analyze -> Plan -> Decide) and generate Architecture Decision Records (ADRs)."""
    if not idea or not idea.strip():
        console.print("[bold red]Error:[/bold red] Idea prompt cannot be empty.")
        raise typer.Exit(code=1)

    settings = get_settings()
    router = ModelRouter(
        config=settings.get_intelligence_config(),
        api_key=settings.OLLAMA_API_KEY,
        base_url=settings.OLLAMA_BASE_URL,
    )
    analyzer = ProjectAnalyzer(router=router)
    planner = ArchitecturePlanner(router=router)
    decision_engine = ArchitectureDecisionEngine(router=router)

    with console.status("[bold cyan]Analyzing project understanding context...[/bold cyan]", spinner="dots"):
        analysis_result = analyzer.analyze(idea)
    ctx = analysis_result.context

    with console.status("[bold cyan]Architecture Planning Engine is generating system plan...[/bold cyan]", spinner="dots"):
        planning_result = planner.plan(context=ctx, force=force, analysis_id=analysis_result.metadata.analysis_id)
    plan = planning_result.plan

    with console.status("[bold cyan]Architecture Decision Engine is generating ADRs...[/bold cyan]", spinner="dots"):
        decision_result = decision_engine.decide(plan=plan, force=force)

    dec_set = decision_result.decision_set
    meta = decision_result.metadata

    console.print(
        Panel(
            f"[bold]Total ADRs Generated:[/bold] {len(dec_set.decisions)}\n"
            f"[bold]Decision Set ID:[/bold] {meta.decision_id}",
            title="[bold cyan]Architecture Decision Set[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


@app.command("tech")
def tech_cmd(
    idea: str = typer.Argument(..., help="The software project idea to select technologies for"),
    force: bool = typer.Option(False, "--force", "-f", help="Bypass ReadinessStatus gate and force technology selection"),
) -> None:
    """Execute full 4-stage pipeline (Analyze -> Plan -> Decide -> Tech) and select concrete technologies."""
    if not idea or not idea.strip():
        console.print("[bold red]Error:[/bold red] Idea prompt cannot be empty.")
        raise typer.Exit(code=1)

    settings = get_settings()
    router = ModelRouter(
        config=settings.get_intelligence_config(),
        api_key=settings.OLLAMA_API_KEY,
        base_url=settings.OLLAMA_BASE_URL,
    )
    analyzer = ProjectAnalyzer(router=router)
    planner = ArchitecturePlanner(router=router)
    decision_engine = ArchitectureDecisionEngine(router=router)
    tech_engine = TechnologySelectionEngine(router=router)

    with console.status("[bold cyan]Executing technology selection pipeline...[/bold cyan]", spinner="dots"):
        ctx = analyzer.analyze(idea).context
        plan = planner.plan(context=ctx, force=force).plan
        dec_set = decision_engine.decide(plan=plan, force=force).decision_set
        tech_result = tech_engine.select_technologies(decision_set=dec_set, force=force)

    tech_set = tech_result.tech_set

    console.print(
        Panel(
            f"[bold]Stack Rationale:[/bold] {tech_set.stack_rationale}\n"
            f"[bold]Total Recommendations:[/bold] {len(tech_set.recommendations)}",
            title="[bold cyan]Technology Stack Recommendation[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


@app.command("blueprint")
def blueprint_cmd(
    idea: str = typer.Argument(..., help="The software project idea to generate complete blueprint for"),
    force: bool = typer.Option(False, "--force", "-f", help="Bypass ReadinessStatus gate and force blueprint generation"),
) -> None:
    """Execute full 5-stage pipeline (Analyze -> Plan -> Decide -> Tech -> Blueprint) and export Markdown & JSON blueprints."""
    if not idea or not idea.strip():
        console.print("[bold red]Error:[/bold red] Idea prompt cannot be empty.")
        raise typer.Exit(code=1)

    settings = get_settings()
    router = ModelRouter(
        config=settings.get_intelligence_config(),
        api_key=settings.OLLAMA_API_KEY,
        base_url=settings.OLLAMA_BASE_URL,
    )
    analyzer = ProjectAnalyzer(router=router)
    planner = ArchitecturePlanner(router=router)
    decision_engine = ArchitectureDecisionEngine(router=router)
    tech_engine = TechnologySelectionEngine(router=router)
    blueprint_engine = BlueprintGenerationEngine(router=router)

    with console.status("[bold cyan]Executing blueprint generation pipeline...[/bold cyan]", spinner="dots"):
        ctx = analyzer.analyze(idea).context
        plan = planner.plan(context=ctx, force=force).plan
        dec_set = decision_engine.decide(plan=plan, force=force).decision_set
        tech_set = tech_engine.select_technologies(decision_set=dec_set, force=force).tech_set
        bp_result = blueprint_engine.generate_blueprint(context=ctx, plan=plan, decision_set=dec_set, tech_set=tech_set, force=force)

    console.print(
        Panel(
            f"[bold green]Markdown Export:[/bold green] {bp_result.markdown_export_path}\n"
            f"[bold green]JSON Export:[/bold green] {bp_result.json_export_path}",
            title="[bold cyan]Project Blueprint Export[/bold cyan]",
            border_style="green",
            padding=(1, 2),
        )
    )


@app.command("reflect")
def reflect_cmd(
    idea: str = typer.Argument(..., help="The software project idea to perform design reflection review on"),
    force: bool = typer.Option(False, "--force", "-f", help="Bypass ReadinessStatus gate and force reflection review"),
) -> None:
    """Execute full 6-stage pipeline (Analyze -> Plan -> Decide -> Tech -> Blueprint -> Reflect) and output design critique."""
    if not idea or not idea.strip():
        console.print("[bold red]Error:[/bold red] Idea prompt cannot be empty.")
        raise typer.Exit(code=1)

    settings = get_settings()
    router = ModelRouter(
        config=settings.get_intelligence_config(),
        api_key=settings.OLLAMA_API_KEY,
        base_url=settings.OLLAMA_BASE_URL,
    )
    analyzer = ProjectAnalyzer(router=router)
    planner = ArchitecturePlanner(router=router)
    decision_engine = ArchitectureDecisionEngine(router=router)
    tech_engine = TechnologySelectionEngine(router=router)
    blueprint_engine = BlueprintGenerationEngine(router=router)
    reflection_engine = ReflectionEngine(router=router)

    with console.status("[bold cyan]Executing reflection design review pipeline...[/bold cyan]", spinner="dots"):
        ctx = analyzer.analyze(idea).context
        plan = planner.plan(context=ctx, force=force).plan
        dec_set = decision_engine.decide(plan=plan, force=force).decision_set
        tech_set = tech_engine.select_technologies(decision_set=dec_set, force=force).tech_set
        bp = blueprint_engine.generate_blueprint(context=ctx, plan=plan, decision_set=dec_set, tech_set=tech_set, force=force).blueprint
        ref_result = reflection_engine.reflect(context=ctx, plan=plan, decision_set=dec_set, tech_set=tech_set, blueprint=bp, force=force)

    console.print(
        Panel(
            f"[bold]Overall Quality Score:[/bold] {ref_result.overall_quality_score:.1f} / 10.0\n"
            f"[bold]Executive Review:[/bold] {ref_result.report.executive_summary}",
            title="[bold cyan]Reflection Engine Design Critique[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


@app.command("memory")
def memory_cmd(
    idea: str = typer.Argument(..., help="The software project idea to generate artifacts for and persist in memory"),
    force: bool = typer.Option(False, "--force", "-f", help="Bypass ReadinessStatus gate and force memory ingestion"),
) -> None:
    """Execute full 7-stage pipeline (Analyze -> Plan -> Decide -> Tech -> Blueprint -> Reflect -> Memory) and update persistent Knowledge Graph."""
    if not idea or not idea.strip():
        console.print("[bold red]Error:[/bold red] Idea prompt cannot be empty.")
        raise typer.Exit(code=1)

    settings = get_settings()
    router = ModelRouter(
        config=settings.get_intelligence_config(),
        api_key=settings.OLLAMA_API_KEY,
        base_url=settings.OLLAMA_BASE_URL,
    )
    analyzer = ProjectAnalyzer(router=router)
    planner = ArchitecturePlanner(router=router)
    decision_engine = ArchitectureDecisionEngine(router=router)
    tech_engine = TechnologySelectionEngine(router=router)
    blueprint_engine = BlueprintGenerationEngine(router=router)
    reflection_engine = ReflectionEngine(router=router)
    memory_engine = MemoryEngine(router=router)

    with console.status("[bold cyan]Executing persistent memory ingestion pipeline...[/bold cyan]", spinner="dots"):
        ctx = analyzer.analyze(idea).context
        plan = planner.plan(context=ctx, force=force).plan
        dec_set = decision_engine.decide(plan=plan, force=force).decision_set
        tech_set = tech_engine.select_technologies(decision_set=dec_set, force=force).tech_set
        bp = blueprint_engine.generate_blueprint(context=ctx, plan=plan, decision_set=dec_set, tech_set=tech_set, force=force).blueprint
        rep = reflection_engine.reflect(context=ctx, plan=plan, decision_set=dec_set, tech_set=tech_set, blueprint=bp, force=force).report
        mem_result = memory_engine.store_project_memory(context=ctx, plan=plan, decision_set=dec_set, tech_set=tech_set, blueprint=bp, reflection_report=rep, force=force)

    console.print(
        Panel(
            f"[bold]New Nodes Added:[/bold] {mem_result.update_report.new_nodes_count} | [bold]New Edges:[/bold] {mem_result.update_report.new_edges_count}\n"
            f"[bold]Storage Path:[/bold] {mem_result.update_report.storage_path}",
            title="[bold cyan]Persistent Memory Summary[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )


# --- MCP CLI Subcommands ---

@mcp_app.command("start")
def mcp_start_cmd() -> None:
    """Start the Halo MCP Server in stdio JSON-RPC protocol mode."""
    server = HaloMCPServer()
    console.print(
        Panel(
            "[bold green]Starting Halo MCP Server in stdio JSON-RPC mode...[/bold green]\n"
            "Listening for MCP client protocol requests on stdin.",
            title="[bold cyan]Halo MCP Server[/bold cyan]",
            border_style="cyan",
            padding=(1, 2),
        )
    )
    for line in sys.stdin:
        line_str = line.strip()
        if not line_str:
            continue
        resp_json = server.handle_raw_request(line_str)
        sys.stdout.write(resp_json + "\n")
        sys.stdout.flush()


@mcp_app.command("status")
def mcp_status_cmd() -> None:
    """Display MCP Server status, registered tools count, and protocol capabilities."""
    registry = ToolRegistry()
    sessions = SessionManager()

    table = Table(title="Halo MCP Ecosystem Status", border_style="cyan", show_header=True)
    table.add_column("Property", style="bold white")
    table.add_column("Value", style="cyan")
    table.add_column("Description", style="dim")

    table.add_row("MCP Protocol Version", "2024-11-05", "Standard MCP Specification")
    table.add_row("Registered MCP Tools", str(len(registry.list_tools())), "Active tools")
    table.add_row("Active Sessions", str(len(sessions.list_sessions())), "Session isolation store")
    table.add_row("Server Transport", "Stdio JSON-RPC 2.0", "Transport layer")

    console.print(table)


@mcp_app.command("tools")
def mcp_tools_cmd() -> None:
    """List all registered MCP tools and JSON schemas."""
    registry = ToolRegistry()

    table = Table(title="Registered Model Context Protocol (MCP) Tools", border_style="cyan", show_header=True)
    table.add_column("#", style="bold white")
    table.add_column("Tool Name", style="bold cyan")
    table.add_column("Description", style="white")
    table.add_column("Required Inputs", style="yellow")

    for idx, tool in enumerate(registry.list_tools(), 1):
        req_inputs = tool.input_schema.get("required", [])
        table.add_row(
            str(idx),
            tool.name,
            tool.description,
            ", ".join(req_inputs) if req_inputs else "Optional / None",
        )

    console.print(table)


@mcp_app.command("sessions")
def mcp_sessions_cmd() -> None:
    """List active engineering sessions and state descriptors."""
    sessions = SessionManager()

    table = Table(title="Active Engineering Sessions", border_style="cyan", show_header=True)
    table.add_column("Session ID", style="bold white")
    table.add_column("Project Title", style="bold cyan")
    table.add_column("Active Stage", style="yellow")
    table.add_column("Artifact Count", style="white")
    table.add_column("Created At", style="dim")

    session_list = sessions.list_sessions()
    if not session_list:
        table.add_row("sess-default", "Default Project", "INIT", "0", "System Start")
    else:
        for s in session_list:
            table.add_row(s.session_id, s.project_id, s.active_stage, str(len(s.artifacts)), s.created_at)

    console.print(table)


@mcp_app.command("memory")
def mcp_memory_cmd(
    query_type: str = typer.Option("pattern", "--type", "-t", help="Query type: pattern, decision, tech, risk, project"),
    query_param: str = typer.Option("", "--query", "-q", help="Search keyword parameter"),
) -> None:
    """Execute read-only memory query through MCP Capability Layer."""
    capability = HaloCapabilityEngine()
    resp = capability.query_memory(query_type=query_type, query_param=query_param)

    table = Table(title=f"MCP Memory Query Results [{query_type}]", border_style="cyan", show_header=True)
    table.add_column("#", style="bold white")
    table.add_column("Query Result Item", style="bold cyan")

    results = resp.result_data.get("results", [])
    if not results:
        table.add_row("1", f"No records found for query: '{query_param}'")
    else:
        for idx, item in enumerate(results[:10], 1):
            item_str = item.get("title") or item.get("name") or item.get("label") or str(item)
            table.add_row(str(idx), str(item_str))

    console.print(table)


if __name__ == "__main__":
    app()

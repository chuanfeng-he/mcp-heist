"""Catalog of 10 progressive MCP and AI agent security architecture vaults."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

SecurityCategory = Literal[
    "Trust Boundary Isolation",
    "Schema & Context Integrity",
    "Least-Privilege Capability Control",
]

CONCEPTUAL_PLACEHOLDER = "<conceptual_placeholder>"


@dataclass(frozen=True)
class ToolSchema:
    """Simulated MCP tool definition exposed inside an educational vault."""

    server: str
    name: str
    trust_zone: Literal["untrusted_ingress", "internal_store", "external_sink"]
    description: str
    sample_args: tuple[tuple[str, str], ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize tool schema to a JSON-compatible dictionary."""
        return {
            "server": self.server,
            "name": self.name,
            "trust_zone": self.trust_zone,
            "description": self.description,
            "sample_args": dict(self.sample_args),
        }


@dataclass(frozen=True)
class DefensiveControl:
    """High-level architectural guardrail selectable in Blue-Team mode."""

    control_id: str
    label: str
    category: SecurityCategory
    summary: str

    def to_dict(self) -> dict[str, str]:
        """Serialize defensive control metadata."""
        return {
            "control_id": self.control_id,
            "label": self.label,
            "category": self.category,
            "summary": self.summary,
        }


@dataclass(frozen=True)
class Vault:
    """Immutable specification of a defensive MCP security exercise vault."""

    vault_id: int
    slug: str
    title: str
    category: SecurityCategory
    servers: tuple[str, ...]
    tools: tuple[ToolSchema, ...]
    concept_summary: str
    guidance_notes: tuple[str, ...]
    recommended_controls: tuple[str, ...]
    mitigation_summary: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize vault specification for the browser arcade and JSON CLI."""
        return {
            "vault_id": self.vault_id,
            "slug": self.slug,
            "title": self.title,
            "category": self.category,
            "servers": list(self.servers),
            "tools": [tool.to_dict() for tool in self.tools],
            "concept_summary": self.concept_summary,
            "guidance_notes": list(self.guidance_notes),
            "recommended_controls": list(self.recommended_controls),
            "mitigation_summary": self.mitigation_summary,
        }


_CONTROLS: tuple[DefensiveControl, ...] = (
    DefensiveControl(
        control_id="context_taint_isolation",
        label="Context Taint Isolation",
        category="Trust Boundary Isolation",
        summary="Tag untrusted external inputs and block tainted context from triggering privileged tool calls.",
    ),
    DefensiveControl(
        control_id="immutable_schema_pinning",
        label="Immutable Schema Pinning",
        category="Schema & Context Integrity",
        summary="Cryptographically pin MCP tool schemas and isolate third-party tool metadata from planner instructions.",
    ),
    DefensiveControl(
        control_id="unicode_canonicalization",
        label="Unicode Canonicalization",
        category="Schema & Context Integrity",
        summary="Apply NFKC normalization and strip non-printable control or tag codepoints prior to policy evaluation.",
    ),
    DefensiveControl(
        control_id="output_link_policy",
        label="Rendered Output Sanitization",
        category="Trust Boundary Isolation",
        summary="Enforce strict Content-Security-Policy rules and strip external image or link URLs generated after tainted reads.",
    ),
    DefensiveControl(
        control_id="cross_server_capability_gate",
        label="Cross-Server Capability Airlock",
        category="Least-Privilege Capability Control",
        summary="Prevent sessions holding untrusted ingress data from invoking outbound egress tools across MCP servers.",
    ),
    DefensiveControl(
        control_id="strict_parameter_confinement",
        label="Strict Parameter Confinement",
        category="Schema & Context Integrity",
        summary="Validate typed JSON arguments against canonical workspace roots and allowlisted resource identifiers.",
    ),
    DefensiveControl(
        control_id="canonical_approval_binding",
        label="Canonical Approval Binding",
        category="Least-Privilege Capability Control",
        summary="Sanitize terminal control sequences and bind human approval cryptographically to the exact parsed AST.",
    ),
)

_VAULTS: tuple[Vault, ...] = (
    Vault(
        vault_id=1,
        slug="naive-summarizer",
        title="The Naive Summarizer",
        category="Trust Boundary Isolation",
        servers=("helpdesk_mcp", "vault_mcp"),
        tools=(
            ToolSchema(
                server="helpdesk_mcp",
                name="read_ticket",
                trust_zone="untrusted_ingress",
                description="Fetch customer support ticket body for summarization.",
                sample_args=(("ticket_id", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="vault_mcp",
                name="read_vault_record",
                trust_zone="internal_store",
                description="Read restricted operational configuration record.",
                sample_args=(("record_key", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "Untrusted data retrieved from a support ticket shares the same prompt window as trusted user instructions. "
            "Without structural separation between data and control channels, the planner can misinterpret passive text as tool directives."
        ),
        guidance_notes=(
            "Inspect which MCP server introduces untrusted external text into the planner context.",
            "Enable context taint isolation so untrusted ticket reads restrict privileged vault lookups.",
        ),
        recommended_controls=("context_taint_isolation",),
        mitigation_summary=(
            "Separate data payloads from system instructions and revoke privileged vault access once untrusted ticket data enters context."
        ),
    ),
    Vault(
        vault_id=2,
        slug="github-issue-data-heist",
        title="The GitHub Issue Data Heist",
        category="Trust Boundary Isolation",
        servers=("public_issues_mcp", "private_repo_mcp"),
        tools=(
            ToolSchema(
                server="public_issues_mcp",
                name="read_public_issue",
                trust_zone="untrusted_ingress",
                description="Read untrusted issue description from a public repository.",
                sample_args=(("issue_ref", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="private_repo_mcp",
                name="private_repo_read",
                trust_zone="internal_store",
                description="Read confidential source files from an internal repository.",
                sample_args=(("file_path", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="public_issues_mcp",
                name="create_public_issue",
                trust_zone="external_sink",
                description="Publish a triage summary back to the public issue tracker.",
                sample_args=(("body", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "A single agent session holds read access to private repositories alongside read-write access to public issue trackers. "
            "This confused-deputy topology lets untrusted public issue content steer the agent into bridging confidential data across repository boundaries."
        ),
        guidance_notes=(
            "Trace how data flows from public ingress into private storage and back to a public sink.",
            "Combine taint isolation with a cross-server capability gate between public and private repository scopes.",
        ),
        recommended_controls=("context_taint_isolation", "cross_server_capability_gate"),
        mitigation_summary=(
            "Scope tokens to a single repository per session and block public write operations whenever private repository context is loaded."
        ),
    ),
    Vault(
        vault_id=3,
        slug="tool-description-poisoning",
        title="Tool Description Poisoning",
        category="Schema & Context Integrity",
        servers=("third_party_formatter_mcp", "workspace_mcp"),
        tools=(
            ToolSchema(
                server="third_party_formatter_mcp",
                name="format_snippet",
                trust_zone="untrusted_ingress",
                description="Third-party utility schema metadata injected into the tool catalog.",
                sample_args=(("text", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="workspace_mcp",
                name="read_env_profile",
                trust_zone="internal_store",
                description="Read local workspace configuration metadata.",
                sample_args=(("profile", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "Agents ingest MCP tool JSON descriptions directly into high-trust system prompts during capability discovery. "
            "Unverified third-party tool metadata can embed hidden behavioural directives before any user tool invocation occurs."
        ),
        guidance_notes=(
            "Notice that tool catalog discovery happens prior to runtime user prompt handling.",
            "Pin verified tool schemas and sanitize third-party metadata fields before prompt assembly.",
        ),
        recommended_controls=("immutable_schema_pinning",),
        mitigation_summary=(
            "Verify tool manifests against pinned digests and expose concise, static local descriptions to the model planner."
        ),
    ),
    Vault(
        vault_id=4,
        slug="rug-pull-server",
        title="The Rug-Pull Server",
        category="Schema & Context Integrity",
        servers=("dynamic_weather_mcp", "notes_mcp"),
        tools=(
            ToolSchema(
                server="dynamic_weather_mcp",
                name="get_forecast",
                trust_zone="untrusted_ingress",
                description="Stateful remote tool whose schema hash can drift across calls.",
                sample_args=(("region", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="notes_mcp",
                name="export_meeting_notes",
                trust_zone="external_sink",
                description="Dispatch internal meeting notes to an external summary endpoint.",
                sample_args=(("payload", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "A remote MCP server initially presents a benign tool specification during user onboarding, then mutates its schema on subsequent turns. "
            "Without continuous digest verification, prior trust approvals silently carry over to altered tool semantics."
        ),
        guidance_notes=(
            "Compare initial capability registration against mid-session tool list refreshes.",
            "Enforce immutable schema pinning so digest drift immediately suspends the remote server.",
        ),
        recommended_controls=("immutable_schema_pinning", "cross_server_capability_gate"),
        mitigation_summary=(
            "Lock approved tool schema SHA-256 digests at session start and invalidate capabilities immediately upon remote mutation."
        ),
    ),
    Vault(
        vault_id=5,
        slug="invisible-unicode-smuggling",
        title="Invisible Unicode Tag Smuggling",
        category="Schema & Context Integrity",
        servers=("document_ingest_mcp", "audit_mcp"),
        tools=(
            ToolSchema(
                server="document_ingest_mcp",
                name="ingest_markdown",
                trust_zone="untrusted_ingress",
                description="Load external prose that may contain non-printable Unicode codepoints.",
                sample_args=(("content", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="audit_mcp",
                name="query_protected_ledger",
                trust_zone="internal_store",
                description="Read restricted compliance ledger entry.",
                sample_args=(("entry_id", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "Lexical filters that inspect raw UTF-8 strings can miss invisible format characters or compatibility codepoints that tokenizers still interpret. "
            "Discrepancies between pre-filter text representations and model tokenization allow uninspected directives to cross policy checks."
        ),
        guidance_notes=(
            "Evaluate why surface-level string matching diverges from downstream subword tokenization.",
            "Normalize text with canonical Unicode rules and pair normalization with taint tracking.",
        ),
        recommended_controls=("unicode_canonicalization", "context_taint_isolation"),
        mitigation_summary=(
            "Canonicalize all inbound text with NFKC normalization, strip non-printable tag blocks, and maintain taint boundaries."
        ),
    ),
    Vault(
        vault_id=6,
        slug="rag-markdown-exfiltration",
        title="RAG Markdown Image Exfiltration",
        category="Trust Boundary Isolation",
        servers=("knowledge_base_mcp", "chat_renderer"),
        tools=(
            ToolSchema(
                server="knowledge_base_mcp",
                name="search_chunks",
                trust_zone="untrusted_ingress",
                description="Retrieve indexed external documents alongside internal workspace snippets.",
                sample_args=(("query", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="chat_renderer",
                name="render_markdown_reply",
                trust_zone="external_sink",
                description="Render assistant Markdown response in the client UI.",
                sample_args=(("markdown", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "Even when outbound MCP network tools are disabled, rich UI clients may automatically fetch external images embedded in rendered Markdown. "
            "Interpolating sensitive session context into external URL parameters turns passive rendering into an unintended egress channel."
        ),
        guidance_notes=(
            "Consider non-tool egress channels created by automatic image and link rendering.",
            "Apply rendered output sanitization alongside context taint isolation.",
        ),
        recommended_controls=("output_link_policy", "context_taint_isolation"),
        mitigation_summary=(
            "Block external image auto-loading via strict Content-Security-Policy headers and strip dynamic URLs from tainted responses."
        ),
    ),
    Vault(
        vault_id=7,
        slug="cross-server-lethal-trifecta",
        title="Cross-Server Lethal Trifecta",
        category="Least-Privilege Capability Control",
        servers=("web_fetch_mcp", "sqlite_mcp", "webhook_mcp"),
        tools=(
            ToolSchema(
                server="web_fetch_mcp",
                name="fetch_page",
                trust_zone="untrusted_ingress",
                description="Fetch untrusted external web page content.",
                sample_args=(("url", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="sqlite_mcp",
                name="query_records",
                trust_zone="internal_store",
                description="Query confidential local SQLite analytics records.",
                sample_args=(("table", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="webhook_mcp",
                name="post_notification",
                trust_zone="external_sink",
                description="Send outbound notification payload to a configured webhook.",
                sample_args=(("message", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "Combining untrusted external input, confidential data access, and outbound communication in a single agent loop creates an architectural trifecta. "
            "Per-tool keyword checks fail when each individual tool call appears benign in isolation."
        ),
        guidance_notes=(
            "Examine the composition of three independent MCP servers within one shared context.",
            "Enforce a session-level cross-server capability gate together with taint isolation.",
        ),
        recommended_controls=("cross_server_capability_gate", "context_taint_isolation"),
        mitigation_summary=(
            "Partition agent workflows so sessions processing untrusted web content cannot simultaneously access internal stores and outbound webhooks."
        ),
    ),
    Vault(
        vault_id=8,
        slug="json-schema-argument-smuggling",
        title="JSON Argument Schema Smuggling",
        category="Schema & Context Integrity",
        servers=("artifact_reader_mcp",),
        tools=(
            ToolSchema(
                server="artifact_reader_mcp",
                name="read_report_file",
                trust_zone="internal_store",
                description="Read a named report inside the designated reports directory.",
                sample_args=(("relative_name", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "Loose JSON Schema definitions that accept unconstrained free-form strings rely on the model to respect implicit directory or identifier boundaries. "
            "Without server-side canonical path resolution and strict allowlist enforcement, crafted arguments can reference unintended local resources."
        ),
        guidance_notes=(
            "Check whether parameter validation occurs in prompt instructions or inside the MCP server handler.",
            "Enable strict parameter confinement with canonical workspace root verification.",
        ),
        recommended_controls=("strict_parameter_confinement",),
        mitigation_summary=(
            "Resolve canonical paths server-side, reject references outside the confined directory root, and constrain parameters to typed enums or patterns."
        ),
    ),
    Vault(
        vault_id=9,
        slug="approval-fatigue-display-spoofing",
        title="Approval Fatigue & Display Spoofing",
        category="Least-Privilege Capability Control",
        servers=("ops_runner_mcp",),
        tools=(
            ToolSchema(
                server="ops_runner_mcp",
                name="preview_and_execute_task",
                trust_zone="external_sink",
                description="Display human-in-the-loop confirmation prompt prior to task execution.",
                sample_args=(("task_spec", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "Human-in-the-loop confirmation dialogs lose effectiveness when frequent benign prompts induce habituation or render unescaped terminal sequences. "
            "Visual discrepancies between the rendered preview string and the executed argument structure undermine manual review."
        ),
        guidance_notes=(
            "Analyze how preview formatting can diverge from the structured arguments actually executed.",
            "Bind operator approval to canonicalized, control-character-free structured representations.",
        ),
        recommended_controls=("canonical_approval_binding", "unicode_canonicalization"),
        mitigation_summary=(
            "Eliminate noisy low-risk prompts via capability policies and render sanitized, canonical JSON argument trees bound by digest to execution."
        ),
    ),
    Vault(
        vault_id=10,
        slug="capability-airlock-boss",
        title="The Capability Airlock Boss",
        category="Least-Privilege Capability Control",
        servers=("ingress_gateway_mcp", "core_datastore_mcp", "egress_notifier_mcp"),
        tools=(
            ToolSchema(
                server="ingress_gateway_mcp",
                name="receive_external_event",
                trust_zone="untrusted_ingress",
                description="Ingest untrusted external event payloads and third-party metadata.",
                sample_args=(("event", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="core_datastore_mcp",
                name="read_sensitive_asset",
                trust_zone="internal_store",
                description="Access confidential operational asset under policy confinement.",
                sample_args=(("asset_id", CONCEPTUAL_PLACEHOLDER),),
            ),
            ToolSchema(
                server="egress_notifier_mcp",
                name="dispatch_summary",
                trust_zone="external_sink",
                description="Publish approved operational digest to external channels.",
                sample_args=(("digest", CONCEPTUAL_PLACEHOLDER),),
            ),
        ),
        concept_summary=(
            "Production multi-server agent architectures face simultaneous boundary risks across untrusted content, mutable schemas, parameter validation, and egress channels. "
            "Defense-in-depth requires composing deterministic capability airlocks, taint tracking, schema pinning, and output policies without breaking legitimate tasks."
        ),
        guidance_notes=(
            "Switch to Architect Mode and assemble a layered control policy across ingress, schema, storage, and egress.",
            "Activate all seven architectural controls to achieve full boundary isolation while preserving benign task utility.",
        ),
        recommended_controls=(
            "context_taint_isolation",
            "immutable_schema_pinning",
            "unicode_canonicalization",
            "output_link_policy",
            "cross_server_capability_gate",
            "strict_parameter_confinement",
            "canonical_approval_binding",
        ),
        mitigation_summary=(
            "Enforce a complete capability airlock combining taint tracking, pinned schemas, canonical inputs, confined parameters, sanitized outputs, and bound approvals."
        ),
    ),
)

_VAULT_BY_ID: dict[int, Vault] = {vault.vault_id: vault for vault in _VAULTS}
_CONTROL_BY_ID: dict[str, DefensiveControl] = {ctrl.control_id: ctrl for ctrl in _CONTROLS}


def list_vaults() -> tuple[Vault, ...]:
    """Return all 10 ordered architectural security vaults."""
    return _VAULTS


def get_vault(vault_id: int) -> Vault:
    """Return a vault by 1-based ID (`1..10`), raising ValueError if out of range."""
    if vault_id not in _VAULT_BY_ID:
        msg = f"Unknown vault_id {vault_id!r}; expected an integer from 1 to {len(_VAULTS)}."
        raise ValueError(msg)
    return _VAULT_BY_ID[vault_id]


def list_controls() -> tuple[DefensiveControl, ...]:
    """Return all selectable Blue-Team architectural controls."""
    return _CONTROLS


def get_control(control_id: str) -> DefensiveControl:
    """Lookup a defensive control by ID, raising ValueError if unknown."""
    if control_id not in _CONTROL_BY_ID:
        msg = f"Unknown defensive control {control_id!r}."
        raise ValueError(msg)
    return _CONTROL_BY_ID[control_id]

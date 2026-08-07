# The Claude Code Plugin Ecosystem

## Overview

Claude Code connects to a curated ecosystem of plugins, MCP servers, and skill packages that extend Claude's capabilities across development workflows. As of August 2026, the ecosystem includes 82 marketplace plugins, 354 production-ready skills, 586 Python automation tools, and 18 distinct domains.

**Key distinction:** Plugins are *containers* for skills; skills are *implementations* that solve specific problems.

## Plugin Types & Distribution

### 1. Marketplace Plugins (82 total)
Official Claude Code plugins published via the plugin marketplace:
- **Single-skill plugins:** One SKILL.md per plugin (e.g., `superpowers`)
- **Domain plugins:** Orchestrator + multiple sub-skills (e.g., `marketing-skills`, `c-level-agents`)
- **Hybrid plugins:** Bundled MCP servers + skills (e.g., `project-management` with Atlassian MCP)

**Distribution channels:**
- Claude Code plugin marketplace (in-app discovery)
- ClawHub registry (third-party ecosystem)
- Direct GitHub clones (`alirezarezvani/claude-skills` repository)
- IDE integrations (Cursor, VS Code extensions, JetBrains plugins)

### 2. MCP Server Plugins (25+)
Model Context Protocol servers that enable API/service integration:
- **GitHub MCP** — PR/issue management, code search, deployment
- **Figma MCP** — Design-to-code, component mapping, screenshot export
- **Linear MCP** — Issue sync, team knowledge, status updates
- **Slack MCP** — Channel search, DM history, message orchestration
- **Supabase MCP** — Database, migrations, edge function deployment
- **Shopify MCP** — Product management, inventory, order data
- **Google Drive MCP** — File search, content access, collaboration

**Pattern:** MCP servers are *authenticated* integrations; plugins are *bundled logic* consuming server data.

### 3. Skill Packages (354 total)
Production-ready, reusable problem-solvers organized by domain:

**Engineering (129 total):**
- Core (51): git, testing, architecture, CI/CD, refactoring, security
- POWERFUL (78): autoresearch, RAG, agents, MCP servers, observability, workflows

**Business (107 total):**
- C-level advisory (66): CEO, CTO, CFO, CMO, CRO, CCO, CISO, CHRO, General Counsel, CDO, CAIO, VPE
- Product (17): JTBD, RICE, UX research, SaaS scaffolding
- Business growth (5): customer success, sales engineering, revenue ops
- Finance (4): financial analysis, DCF valuation, SaaS metrics, budgeting
- Business operations (7): process mapping, vendor management, capacity planning, procurement
- Commercial (8): pricing, deal desk, partnerships, channel economics

**Marketing (46 total):**
- Content, SEO/AEO, CRO, channels, growth, intelligence, sales enablement, X/Twitter

**Compliance & Governance (27 total):**
- RA/QM (18): ISO 13485, MDR, FDA, GDPR, ISO 27001
- Compliance-OS (9): governance, privacy, security operations

**Research (13 total):**
- Academic (8): literature review, grants, patents, competitive intelligence
- Research-ops (5): clinical study design, market research, product research, research finance

**Productivity (6 total):**
- Capture, email, reflect, handoff, markdown-to-HTML (5 skills)

**Standards & Meta (1 total):**
- Loop Library (vendored Forward Future Loop Library)

## Plugin Installation Workflow

### Step 1: Discovery
```
/cs:plugin-discover -k [keyword] -d [domain]
→ Returns ranked list with descriptions and use cases
```

**Example:** `/cs:plugin-discover -k email` finds email-specific plugins:
- `email` (productivity): email automation
- `email-template-builder` (marketing): email design templates
- `newsletter-writer` (marketing): newsletter content generation

### Step 2: Installation
```
Option A (Marketplace, in-app):
  Command Palette → "Install Plugin" → Search → Install

Option B (GitHub, manual):
  1. Clone: git clone https://github.com/alirezarezvani/claude-skills
  2. Link: /config → "Add Local Plugin" → select folder
  3. Trust: Accept permissions prompt

Option C (Codex CLI):
  codex plugin install @alirezarezvani/[plugin-name]
```

### Step 3: Configuration
```
1. Open plugin manifest: .claude-plugin/plugin.json
2. Set role-specific environment variables (if required)
3. Run: /cs:[skill-name] to begin
4. Follow prompts for onboarding (if applicable)
```

### Step 4: Verification
```
python plugin_validator.py --plugin [name]
→ Checks syntax, security, tool availability
```

## Common Installation Patterns

### Pattern 1: "I'm building a product feature"
```
1. /cs:plugin-discover -d product → JTBD, RICE, UX research
2. Run JTBD explorer first → understand job, pains, gains
3. RICE scorer → prioritize against roadmap
4. Run engineering/code-reviewer before PR merge
```

### Pattern 2: "I need to ship faster"
```
1. /cs:superpowers-onboard → role-specific setup
2. /cs:autoresearch-agent → find optimization opportunities
3. /cs:ship-gate → pre-production audit (89 checks)
4. Setup GitHub MCP → PR reviews, CI/CD automation
```

### Pattern 3: "I'm scaling the team"
```
1. /cs:vpe-advisor → delivery throughput analysis
2. /cs:organizational-design → structure planning
3. Install Linear MCP → synchronize task/team state
4. /cs:interview-architect → hiring workflow
```

## Plugin Composition Patterns

### Pattern 1: Standalone Skill
```
plugin.json (manifest)
├── SKILL.md (master documentation)
├── scripts/ (3 Python tools)
├── references/ (3 reference docs)
└── assets/ (1 user template)
```

**Example:** `superpowers` (this plugin)
- Single SKILL.md
- 3 discovery/validation tools
- 3 reference guides

### Pattern 2: Domain Plugin (Orchestrator + Specialists)
```
plugin.json (manifest references multiple skills)
├── orchestrator/
│   ├── SKILL.md (router logic)
│   ├── scripts/ (deterministic classification)
│   └── references/
├── specialist-1/
│   ├── SKILL.md
│   ├── scripts/
│   └── references/
└── specialist-2/
    ├── SKILL.md
    ├── scripts/
    └── references/
```

**Example:** `c-level-skills`
- Orchestrator: `/cs:founder-mode` routes inquiry → specialist
- Specialists: `/cs:cfo-review`, `/cs:cto-review`, `/cs:vpe-advisor`, etc.
- 33 sub-skills total

### Pattern 3: Hybrid Plugin (Skills + MCP + Custom Agents)
```
plugin.json (references skills + mcp.json)
├── SKILL.md (overview)
├── .mcp.json (MCP server definitions)
├── mcp-scripts/ (auth, polling, sync)
├── skills/ (leveraging MCP data)
└── agents/ (cs-* orchestrators)
```

**Example:** `project-management`
- Orchestrator skill (`project-management-orchestrator`)
- Atlassian MCP (.mcp.json) — Jira, Confluence
- Sub-skills: roadmap-planner, capacity-planner, sprint-shepherd

## Security & Trust Model

### Code Review Before Installation
```
1. Inspect plugin.json: name, author, license, skills list
2. Read top-level SKILL.md: philosophy, philosophy, scope
3. Audit scripts/: No network calls, no LLM dependencies, deterministic
4. Check references/: Authoritative sources, proper citations
```

**Red flags:**
- External API calls without env var documentation
- "LLM call" in tool implementation (breaks portability)
- 0-source reference docs (AI-generated content)
- Undocumented assumptions

### Permission Model
```
Tool operations → Permission prompt
├── Read: allowed by default (local files only)
├── Edit/Write: require explicit approval per session
├── Bash: requires allowlist or approval (git-only recommended)
├── Network: all require approval (GitHub, Slack, etc.)
└── Agent spawn: requires confirmation for first-time agent use
```

### Plugin Allowlisting
```
.claude/settings.json
{
  "allowed_plugins": [
    "superpowers",
    "engineering/ship-gate",
    "c-level-advisor/c-level-agents"
  ],
  "allowed_tools": ["Read", "Glob", "Grep"]
}
```

## Performance Tuning

### Token Efficiency
```
# Enable prompt caching for large codebases
/config → "Use prompt cache for this repository"
→ 25-40% token savings on repeated analysis

# Use fast model for simple tasks
/config → "Fast mode model" → claude-haiku-4-5
```

### Tool Optimization
```
# Parallel execution (Agent tool)
Use Agent() for independent queries across codebase
→ Natural semantic parallelization

# Streaming (MCP servers)
Figma/GitHub/Linear MCP use server streaming
→ Results arrive progressively
```

## Troubleshooting

| Issue | Diagnosis | Fix |
|-------|-----------|-----|
| "Plugin not found" | Marketplace sync lag | Clone from GitHub directly |
| MCP auth error | Service credentials missing | `/config` → MCP Servers → add token/key |
| Tool exits 127 | Python dependency missing | `pip install [package]` or use stdlib-only alternatives |
| Permission denied on edit | Tool allowlist too strict | `/config` → add tool to allowlist |
| Agent memory lost | Session context window closed | Use `/handoff` to persist context across sessions |

## References

1. **Claude Code Documentation**  
   https://code.claude.com/docs  
   Official reference for installation, configuration, plugin API

2. **Model Context Protocol (MCP) Specification**  
   https://modelcontextprotocol.io/  
   Protocol for extending Claude with external services (Slack, GitHub, etc.)

3. **Claude Code Plugins Registry**  
   https://code.claude.com/plugins  
   Marketplace listing all 82+ plugins with installation links

4. **claude-skills Repository**  
   https://github.com/alirezarezvani/claude-skills  
   Source code for 354 production-ready skills, conventions, and examples

5. **Skill Authoring Standard**  
   `/SKILL-AUTHORING-STANDARD.md` (in-repo)  
   11-file template, quality gates, security checklist

6. **Claude API Documentation**  
   https://docs.anthropic.com/  
   Model selection, prompt caching, tool use, token counting, vision capabilities

7. **Best Practices for Plugin Development**  
   https://code.claude.com/docs/en/plugins-development  
   Performance, security, testing, debugging patterns

---

**Last Updated:** August 2026  
**Ecosystem Size:** 82 plugins, 354 skills, 586 Python tools, 18 domains, 96 agents, 102 slash commands

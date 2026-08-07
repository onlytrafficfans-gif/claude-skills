# Superpowers

**Master powerful Claude Code capabilities and maximize your development workflow.**

Superpowers is a meta-skill for Claude Code that unlocks advanced capabilities: installing and managing plugins, leveraging MCP servers, configuring integrations, and building custom agents and skills. It's your guide to turning Claude into your most capable development partner.

**Use this skill when:**
- You want to discover and install powerful Claude Code plugins
- You're setting up integrations or MCP servers for your workflow
- You need to build custom agents or skills to extend Claude
- You want to optimize your Claude Code configuration
- You're exploring advanced features like tool use, prompt caching, or vision

## Core Patterns

### 1. Plugin Discovery & Installation

Claude Code connects to hundreds of plugins across the Claude marketplace. The superpowers workflow surfaces the right plugin for your task:

```
/cs:plugin-discover [topic]  # Find plugins by capability
/cs:plugin-install [plugin]   # Install and configure plugins
/cs:plugin-audit              # Verify plugin ecosystem health
```

**Decision tree:**
- Need to automate something? → Plugin marketplace search
- Need to connect to external services? → MCP servers (Slack, GitHub, Linear, Figma, etc.)
- Need specialized analysis? → Domain-specific plugin (marketing, product, engineering)
- Building something custom? → Write a skill or agent

### 2. MCP Server Integration

Model Context Protocol (MCP) servers extend Claude's capabilities with real-time data, external APIs, and interactive tools:

**Recommended MCP servers by workflow:**
- **GitHub:** `mcp__github` (issues, PRs, code search, deployment control)
- **Figma:** `mcp__Figma` (design-to-code, component mapping, screenshot)
- **Slack:** `mcp__Slack` (channel search, thread history, message send)
- **Linear:** `mcp__Linear` (issue tracking, team knowledge, status sync)
- **Supabase:** `mcp__Supabase` (database, migrations, edge functions)
- **Google Drive:** `mcp__Google_Drive` (file search, content read, collaboration)

**Installation flow:**
```
1. /config  → under "Claude Code Settings" → find "MCP Servers"
2. Add server (name + env vars if required)
3. Test with a basic query
4. Configure permissions granularly per operation
```

### 3. Custom Agent & Skill Building

Create domain-specific agents and skills using Claude's agent framework. Superpowers supplies the patterns:

**Three agent archetypes:**
- **Orchestrator agents** (`context: fork`): Route complex tasks to specialists
- **Specialist agents**: Deep expertise in one domain (code review, security, UX)
- **Router agents**: Deterministic classification (route to the right specialist)

**SKILL.md structure for custom skills:**
- **Master prompt** (problem statement + philosophy)
- **3 stdlib Python tools** (deterministic, no LLM calls, `--help` + `--sample`)
- **3 reference docs** (each citing 5-7 authoritative sources)
- **1 asset template** (user-customizable)
- **cs-* agent + /cs:* command** (orchestration layer)

See the `write-a-skill` skill in engineering/ for a complete meta-framework.

### 4. Configuration & Performance Tuning

Optimize your Claude Code setup for specific workflows:

**Key configurations:**
- **Model selection:** Default to latest (claude-opus-5 for complex reasoning, claude-haiku-4-5 for speed)
- **Prompt caching:** Enable for repetitive analysis of large codebases (25-40% token savings)
- **Tool permissions:** Allowlist read-only operations to reduce permission prompts
- **Hooks:** Automate pre/post-tool behaviors (e.g., security scan before `git push`, redaction lint before sending)
- **Status line:** Surface repo status, test results, build state at a glance

**Performance patterns:**
```
# For large repos: enable cached system prompts
/config → "Claude Code Settings" → "Use prompt cache for this repo"

# For repetitive tasks: create a Routine (scheduled trigger)
/loop 5m /check-deployment  # Poll every 5 minutes

# For complex workflows: use the Agent tool in Plan mode
/plan → design the approach → spawn agents to execute in parallel
```

### 5. Building on the Skill Ecosystem

This repository provides **354 production-ready skills** across 18 domains. Superpowers helps you discover, combine, and extend them:

**Domain shortcuts:**
- **Engineering core:** 51 skills (git, testing, architecture, CI/CD, security)
- **Engineering advanced:** 78 POWERFUL-tier skills (autoresearch, RAG, MCP servers, agents, observability)
- **Product:** 17 skills (JTBD, RICE scoring, UX research, SaaS scaffolding)
- **Marketing:** 46 skills (copywriting, SEO, AEO, CRO, social media growth)
- **C-level advisory:** 66 skills (CEO, CTO, CFO, CMO, CRO, CISO, CCO playbooks + founder-mode agents)
- **Research:** 8 academic research + 5 research-ops (clinical, market, product, finance research)
- **Finance, compliance, HR, operations:** Specialized skills for every function

**Fusion patterns:**
- Combine a `marketing/` skill (SEO audit) with `product-team/` (JTBD) to scope an SEO roadmap
- Use `c-level-advisor/` (pricing-strategist) + `engineering/` (ship-gate) to launch a new product tier
- Chain `research/` (market research) → `product-team/` (PRD) → `engineering/` (codebase-onboarding) to onboard a new engineer to your market

### 6. Forcing-Question Discipline

Every complex decision benefits from a structured interrogation. Superpowers supplies the Matt Pocock grill pattern:

**Pattern:**
```
Question 1 (recommended answer) — [Canon: source A]
Question 2 (recommended answer) — [Canon: source B]
...
```

One question per turn, recommended answer visible, canon cited. This forces clarity before diving deep. See `/cs:grill-superpowers` for the full interrogation.

## Workflows

### Workflow 1: "I'm new to Claude Code"

```
1. /cs:superpowers-onboard
   → Discovers your role + current setup
   
2. /plugin-discover [your-domain]
   → Surfaces top 5 plugins for your workflow
   
3. /cs:plugin-install [selected-plugin]
   → Installs, configures, documents in your project
   
4. /config → Under "Claude Code Settings" review defaults
   → Set model preference, enable cache, allowlist read tools
```

### Workflow 2: "I need to build a custom skill"

```
1. /cs:write-a-skill
   → Three-phase authoring workflow: design → code → audit
   
2. References: engineering/write-a-skill/SKILL.md
   → 11-file template, Python tools pattern, quality checklist
   
3. Publish: Follow CLAUDE.md plugin submission guide
   → Marketplace distribution or team share
```

### Workflow 3: "My codebase is complex; I need to work smarter"

```
1. /cs:llm-wiki-init
   → Create persistent vault for codebase knowledge
   
2. /cs:autoresearch-agent
   → File-optimization loop finds high-impact changes
   
3. /cs:ship-gate
   → Pre-production audit (89 checks across 8 categories)
   
4. Combine with domain skills:
   → engineering/code-reviewer + product-team/jtbd → validate changes
```

### Workflow 4: "I want to leverage my team's knowledge"

```
1. Set up a Routine (scheduled trigger)
   /create-trigger → "Daily standup digest from Linear issues"
   
2. Configure hooks
   /config → SessionStart: load previous context
           → SessionEnd: save handoff for tomorrow
   
3. Invite teammates to shared skills/agents
   → Teams can clone this repo + customize for their domain
```

## Quick Reference

**Plugin Types:**
- **Productivity:** capture, email, reflect, handoff, write-a-skill, caveman, grill-me
- **Engineering:** ship-gate, chaos-engineering, kubernetes-operator, feature-flags-architect, slo-architect
- **Marketing:** copywriting, seo-auditor, cro-auditor, social-media-strategist, newsletter-writer
- **Product:** jtbd-explorer, rice-scorer, ux-researcher, saas-health-audit
- **C-level:** /cs:founder-mode router, /cs:office-hours, /cs:boardroom, /cs:cfo-review, /cs:cto-review

**MCP Servers (Top 8):**
1. **GitHub** — Issues, PRs, commits, deployment
2. **Figma** — Designs, components, screenshots
3. **Linear** — Team knowledge, issue sync
4. **Slack** — Channel history, DM search
5. **Supabase** — Database, migrations, edge functions
6. **Google Drive** — File search, content
7. **Shopify** — Product management, orders
8. **Stripe** — Payment operations, customer data

**Keyboard Shortcuts (Claude Code):**
- `Cmd+Shift+A` (Mac) / `Ctrl+Shift+A` (Linux) → Command palette → plugin search
- `Cmd+K` (Mac) / `Ctrl+K` (Linux) → New chat → `/command-name`
- `Cmd+L` (Mac) / `Ctrl+L` (Linux) → Clear context → Fresh start

**Configuration Files:**
- `~/.claude/keybindings.json` — Custom keyboard shortcuts
- `~/.config/claude-code/settings.json` — Model, cache, tool allowlist
- `.claude/settings.json` — Project-scoped overrides (committed to git)
- `.claude-plugin/plugin.json` — Plugin manifest (if building your own)

## References

- **Plugin Marketplace:** https://code.claude.com/plugins
- **MCP Specification:** https://modelcontextprotocol.io/
- **Claude Code Docs:** https://code.claude.com/docs
- **Skill Authoring Guide:** engineering/write-a-skill/SKILL.md
- **Skill Ecosystem:** This repository (alirezarezvani/claude-skills)

## Attribution

Superpowers synthesizes patterns from:
- Claude Code documentation and best practices
- Model Context Protocol (MCP) server architecture
- Matt Pocock's forcing-question discipline
- The claude-skills repository (354 production-ready skills)
- Community workflows and integrations

---

**Version:** 1.0.0  
**Last Updated:** August 2026  
**Status:** Production  
**Category:** Productivity / Meta

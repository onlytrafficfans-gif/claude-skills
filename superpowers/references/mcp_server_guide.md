# Model Context Protocol (MCP) Server Integration Guide

## What is MCP?

Model Context Protocol is a standardized specification for integrating external services, APIs, and data sources with Claude. MCP servers act as bidirectional adapters: Claude sends requests, servers return data and capabilities.

**Key distinction:**
- **MCP Server:** The integration layer (GitHub, Slack, Figma API client)
- **Plugin:** The logic that *consumes* MCP server data (e.g., a GitHub PR reviewer)
- **Skill:** The packaged problem-solver using both MCP + logic

**Protocol flow:**
```
Claude Code ← → MCP Server ← → External Service
     ↑                              (GitHub)
     |                              (Slack)
Claude tools call MCP tools         (Figma)
```

## Core MCP Servers (Top 8)

### 1. GitHub MCP (`mcp__github`)
**Capabilities:** PR management, issue tracking, code search, deployment control  
**Auth:** OAuth (GitHub App) or personal access token  
**Common operations:**
- Search code across repositories
- List/create/update pull requests
- Comment on issues
- Trigger GitHub Actions workflows
- Merge PRs with checks passing

**Use case workflow:**
```
1. `/cs:code-reviewer` analyzes local changes
2. MCP: git push → create draft PR on GitHub
3. MCP: get PR number → link to review comment
4. MCP: auto-merge when checks pass + approval given
```

**Configuration:**
```json
{
  "mcp_servers": {
    "github": {
      "type": "github",
      "token": "${GITHUB_TOKEN}",
      "api_version": "2022-11-28"
    }
  }
}
```

### 2. Figma MCP (`mcp__Figma`)
**Capabilities:** Design read, component mapping, screenshot export, design-to-code  
**Auth:** Figma personal access token  
**Common operations:**
- Get design context (colors, typography, spacing)
- Export screenshots of frames
- Map components to code via Code Connect
- List design system libraries

**Use case workflow:**
```
1. Designer exports design file URL
2. MCP: `/cs:figma-use` fetches design context
3. MCP: extract color tokens → CSS custom properties
4. Engineering: implement components matching design
5. MCP: upload Code Connect mappings back to Figma
```

**Configuration:**
```json
{
  "mcp_servers": {
    "figma": {
      "type": "figma",
      "token": "${FIGMA_TOKEN}"
    }
  }
}
```

### 3. Linear MCP (`mcp__Linear`)
**Capabilities:** Issue sync, team knowledge, status updates  
**Auth:** Linear API token  
**Common operations:**
- List issues by status, assignee, team
- Get issue details + comments
- Update issue status + priority
- Create issues from templates

**Use case workflow:**
```
1. Engineering: run `/cs:shipped-features` on PR
2. MCP: finds matching Linear issue
3. MCP: updates status → "Shipped" + links PR
4. Slack notification: "Feature shipped: ..."
5. Marketing: auto-discovers shipped features for release notes
```

**Configuration:**
```json
{
  "mcp_servers": {
    "linear": {
      "type": "linear",
      "api_key": "${LINEAR_API_KEY}"
    }
  }
}
```

### 4. Slack MCP (`mcp__Slack`)
**Capabilities:** Channel search, DM history, message send  
**Auth:** Slack bot token + workspace  
**Common operations:**
- Search channel history
- Send messages (direct + channels)
- Get user profiles
- Read thread history

**Use case workflow:**
```
1. Incident detected (alert → Slack #incidents)
2. MCP: `mcp__github` + `mcp__Linear` → context
3. Engineering: run `/cs:incident-commander`
4. MCP: automatically posts summary + runbook link to channel
5. On-call: uses thread for coordination
```

**Configuration:**
```json
{
  "mcp_servers": {
    "slack": {
      "type": "slack",
      "bot_token": "${SLACK_BOT_TOKEN}",
      "workspace": "your-workspace"
    }
  }
}
```

### 5. Supabase MCP (`mcp__Supabase`)
**Capabilities:** Database, migrations, edge functions  
**Auth:** Supabase project API key  
**Common operations:**
- List tables + schema
- Execute migrations
- Query data
- Deploy edge functions

**Use case workflow:**
```
1. Product asks: "Can we add user activity tracking?"
2. Engineer: run `/cs:db-designer`
3. MCP: Supabase schema context → design new table
4. MCP: generate + apply migration
5. MCP: deploy edge function for activity write
```

**Configuration:**
```json
{
  "mcp_servers": {
    "supabase": {
      "type": "supabase",
      "project_url": "${SUPABASE_URL}",
      "api_key": "${SUPABASE_KEY}"
    }
  }
}
```

### 6. Google Drive MCP (`mcp__Google_Drive`)
**Capabilities:** File search, content read, collaboration  
**Auth:** Google OAuth  
**Common operations:**
- Search files by name + type
- Read file content (docs, sheets, markdown)
- List shared folders
- Get file metadata

**Use case workflow:**
```
1. PM: "What are the current OKRs for H2?"
2. Claude: run `/cs:okr-auditor`
3. MCP: Search Drive for "H2-2026-OKRs"
4. MCP: Read Google Doc → parse OKRs
5. Claude: analyze + suggest adjustments
```

**Configuration:**
```json
{
  "mcp_servers": {
    "google_drive": {
      "type": "google_oauth",
      "client_id": "${GOOGLE_CLIENT_ID}",
      "client_secret": "${GOOGLE_CLIENT_SECRET}"
    }
  }
}
```

### 7. Shopify MCP (`mcp__Shopify`)
**Capabilities:** Product management, inventory, orders  
**Auth:** Shopify API token  
**Common operations:**
- List/update products
- Check inventory
- Get order data
- Manage collections

**Use case workflow:**
```
1. Ecommerce team: "Update product variant SKUs"
2. Claude: run `/cs:shopify-bulk-update`
3. MCP: Read current products from Shopify
4. MCP: Apply changes (batch operation)
5. MCP: Publish changes + notify team
```

**Configuration:**
```json
{
  "mcp_servers": {
    "shopify": {
      "type": "shopify",
      "shop_name": "your-shop.myshopify.com",
      "access_token": "${SHOPIFY_ACCESS_TOKEN}"
    }
  }
}
```

### 8. Atlassian MCP (Jira + Confluence)
**Capabilities:** Project management, issue tracking, wiki  
**Auth:** Atlassian API token  
**Common operations:**
- List sprints + issues
- Update issue status
- Create Confluence pages
- Search cross-org wiki

**Use case workflow:**
```
1. PM: "Create sprint plan for next 2 weeks"
2. Claude: run `/cs:sprint-planner`
3. MCP: Jira → get backlog prioritization
4. MCP: Confluence → check project constraints + dependencies
5. MCP: auto-create sprint + link related issues
```

**Configuration:**
```json
{
  "mcp_servers": {
    "atlassian": {
      "type": "atlassian",
      "base_url": "https://your-org.atlassian.net",
      "api_token": "${ATLASSIAN_API_TOKEN}",
      "email": "your-email@company.com"
    }
  }
}
```

## Installation & Configuration

### Step 1: Find Required Token
```bash
# GitHub
Settings → Developer settings → Personal access tokens → Generate new token
Scopes: repo, read:org, workflow

# Figma
Settings → Developer apps → Create new app
Generate personal access token

# Linear
Account settings → API keys → Create new key

# Slack
Workspace → Apps → Create New App → Bot Token Scopes
[channels:history, chat:write, users:read, commands, search:read]
```

### Step 2: Store Token Securely
```bash
# Option A: Environment variable (local dev)
export GITHUB_TOKEN="ghp_xxxx"

# Option B: Claude Code secrets
/config → Secrets → add GITHUB_TOKEN

# Option C: Project .claude/settings.json (committed, use for public tokens only)
{
  "secrets": {
    "GITHUB_TOKEN": "${GITHUB_TOKEN}"
  }
}
```

### Step 3: Register MCP Server
```bash
# Via Claude Code UI
/config → MCP Servers → Add new server
- Name: "github"
- Command: "npx -y @modelcontextprotocol/server-github"
- Environment: GITHUB_TOKEN=${GITHUB_TOKEN}

# Via settings.json
{
  "mcp_servers": {
    "github": {
      "command": "npx -y @modelcontextprotocol/server-github",
      "env": {
        "GITHUB_TOKEN": "${GITHUB_TOKEN}"
      }
    }
  }
}
```

### Step 4: Test Connection
```bash
# Verify MCP server is running
/config → MCP Servers → Test connection

# Or invoke tool directly
/cs:github-search "function getUserById" --repo your-org/your-repo
```

## MCP Tool Composition Patterns

### Pattern 1: Single Server (GitHub)
```
┌─ Claude Code ──┐
│                 │
├─ plugin: code-reviewer
│   └─ tools:
│       ├─ read local files
│       ├─ mcp__github: search code
│       ├─ mcp__github: create PR
│       └─ mcp__github: request review
└─────────────────┘
```

### Pattern 2: Multi-Server (Product Planning)
```
┌─ Claude Code ──┐
│                 │
├─ plugin: product-planner
│   └─ tools:
│       ├─ mcp__linear: list backlog
│       ├─ mcp__figma: get design context
│       ├─ mcp__google_drive: read OKR doc
│       └─ local: generate RICE scores
└─────────────────┘
```

### Pattern 3: Chained Servers (Incident Response)
```
┌─ Claude Code ──┐
│                 │
├─ plugin: incident-commander
│   └─ tools:
│       ├─ mcp__slack: read incident channel
│       ├─ mcp__github: get recent commits
│       ├─ mcp__linear: link related issues
│       ├─ local: analyze root cause
│       └─ mcp__slack: post summary to thread
└─────────────────┘
```

## Security & Permissions

### Best Practices
```
1. Token scope: Minimum required permissions
   GitHub: repo (not admin:org_hook, delete_repo)
   Slack: channels:history, chat:write (not admin:users:read)

2. Token rotation: 90-day maximum
3. Audit: Log all MCP operations
4. Rollback: Maintain git history for MCP writes
```

### Permission Scope Mapping
| Operation | Required Scope | Risk Level |
|-----------|---|---|
| Read code | `repo:read` | Low |
| Comment PR | `repo:write` | Medium |
| Merge PR | `repo:write` + `branch:admin` | High |
| Delete branch | `repo:write` + `admin:repo_hook` | Critical |
| Slack send | `chat:write` | Medium |
| Slack delete | `chat:write` | High |

## Troubleshooting

| Issue | Root Cause | Fix |
|-------|-----------|-----|
| "MCP server not found" | Install not registered | `/config` → MCP Servers → re-add |
| "Auth token expired" | Token rotated/revoked | Regenerate token + update `.env` |
| "Rate limit exceeded" | Too many API calls | Implement backoff + pagination |
| "Operation timeout" | Large data fetch | Use pagination or filter upfront |
| "Permission denied" | Token scope insufficient | Regenerate with broader scope |

## References

1. **Model Context Protocol Specification**  
   https://modelcontextprotocol.io/  
   Official spec, implementations, best practices

2. **GitHub REST API Documentation**  
   https://docs.github.com/en/rest  
   PR, issue, code search, deployment endpoints

3. **Figma API Reference**  
   https://www.figma.com/developers/api  
   File access, component mapping, export

4. **Linear API Documentation**  
   https://linear.app/developers/documentation  
   Issue management, team knowledge, status updates

5. **Slack API Reference**  
   https://api.slack.com/  
   Message send, channel search, user directory

6. **Supabase Database REST API**  
   https://supabase.com/docs/api/overview  
   Schema, migrations, real-time subscriptions

7. **Claude Code MCP Integration Guide**  
   https://code.claude.com/docs/en/mcp-servers  
   Installation, configuration, troubleshooting

---

**Last Updated:** August 2026  
**MCP Server Count:** 25+ official servers + community integrations

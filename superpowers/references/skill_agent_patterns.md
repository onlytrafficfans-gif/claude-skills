# Building Custom Skills & Agents

## What's the Difference?

### Skill
A **skill** is a production-ready, reusable problem-solver packaged with:
- Master documentation (SKILL.md)
- Deterministic tools (Python scripts, no LLM calls)
- Knowledge base (reference documents)
- User templates (assets)
- Orchestration layer (cs-* agent + /cs:* command)

**Example:** `engineering/code-reviewer` skill
- Reads code + PR diff
- Runs 12 deterministic checks (complexity, security, style)
- Returns scored findings with fix recommendations
- Invoked via `/cs:code-review ./file.ts`

### Agent
An **agent** is a conversational orchestrator with:
- A system prompt defining persona + decision-making
- Tool access (skills, MCP servers, file I/O)
- Multi-turn conversation memory
- Context-aware routing logic

**Example:** `cs-code-reviewer` agent
- Persona: "I'm an exacting code reviewer"
- Tools: code-reviewer skill + GitHub MCP
- Flow: Ask questions → analyze code → request changes → auto-merge when resolved

**Key distinction:** Skills solve problems *deterministically*; agents solve them *conversationally*.

## Skill Authoring: The 11-File Template

### Directory Structure
```
my-skill/
├── SKILL.md                      # 1. Master documentation
├── plugin.json                   # 2. Manifest
├── scripts/
│   ├── tool_1.py                 # 3. First tool
│   ├── tool_2.py                 # 4. Second tool
│   └── tool_3.py                 # 5. Third tool
├── references/
│   ├── reference_1.md            # 6. Knowledge base 1
│   ├── reference_2.md            # 7. Knowledge base 2
│   └── reference_3.md            # 8. Knowledge base 3
├── assets/
│   └── template.md               # 9. User template
├── agents/
│   └── cs-my-skill.yaml          # 10. Agent manifest
└── commands/
    └── my-skill.md               # 11. Slash command docs
```

### File 1: SKILL.md (Master Documentation)
```markdown
# [Skill Name]

[1-2 sentence pitch]

**Use this skill when:** [3-5 use cases]

## Core Patterns

[Problem statement + decision tree]

## Workflows

### Workflow 1: [Common path]
[Step-by-step]

### Workflow 2: [Advanced path]
[Step-by-step]

## Quick Reference

[Commands, keyboard shortcuts, examples]

## References

[5-7 authoritative sources]
```

**Constraints:**
- Distinct from related skills (include "not:" line)
- Specific problem domain (no kitchen-sink skills)
- Actionable workflows (not generic advice)
- Mandatory references with source citations

### File 2: plugin.json (Manifest)
```json
{
  "name": "my-skill",
  "description": "Brief description (1-2 sentences)",
  "version": "1.0.0",
  "author": { "name": "Your Name" },
  "homepage": "https://github.com/...",
  "repository": "https://github.com/...",
  "license": "MIT",
  "skills": ["./"],
  "keywords": ["keyword1", "keyword2"],
  "category": "category"
}
```

### Files 3-5: Python Tools (scripts/)
```python
#!/usr/bin/env python3
"""
[Tool Name] - [One-line description]

[Philosophy + what makes this deterministic]
"""

import sys
from typing import Dict, Any

TOOL_CONFIG = {
    "name": "tool_1",
    "description": "What this tool does",
    "exits": {
        0: "Success",
        1: "Error condition A",
        2: "Error condition B",
    }
}

def run_analysis(input_data: str) -> Dict[str, Any]:
    """Core logic (deterministic, no LLM calls)."""
    # Your implementation
    return {"result": "..."}

def main():
    import argparse
    parser = argparse.ArgumentParser(
        description=TOOL_CONFIG["description"]
    )
    parser.add_argument("input", type=str, help="Input description")
    parser.add_argument("--json", action="store_true", help="JSON output")
    parser.add_argument("--sample", action="store_true", help="Show sample")
    
    args = parser.parse_args()
    
    if args.sample:
        print("Sample usage:")
        print("  python tool_1.py 'input'")
        print("  python tool_1.py --json 'input'")
        sys.exit(0)
    
    result = run_analysis(args.input)
    
    if args.json:
        import json
        print(json.dumps(result, indent=2))
    else:
        print(result)
    
    sys.exit(0)

if __name__ == "__main__":
    main()
```

**Requirements for all tools:**
- ✅ `--help` support (argparse built-in)
- ✅ `--sample` shows usage
- ✅ `--json` flag for machine output
- ✅ Exits 0 on success, non-zero on error
- ✅ No external dependencies (use stdlib only)
- ✅ No LLM calls (for portability & speed)
- ✅ Clear, deterministic logic
- ✅ Input validation + error messages

### Files 6-8: References (references/)
```markdown
# [Reference Topic]

[Introduction + scope]

## Section 1
[Content with citations]

## Section 2
[Content with citations]

## References

1. **[Author Name]**  
   [Full citation]  
   [URL]

2. **[Author Name]**  
   [Full citation]  
   [URL]

[... 5-7 total sources minimum]
```

**Constraints:**
- Each reference doc cites 5-7 authoritative sources
- No AI-generated content (write from primary sources)
- Cite specific chapters/sections (not whole books)
- Include URLs for verifiability
- No circular references (don't cite other skills)

### File 9: User Template (assets/)
```markdown
# [Skill Name] Template

Copy this template and fill in your details:

## Section 1: [User Input]
[Guidance + example]

## Section 2: [User Input]
[Guidance + example]

## Next Steps
1. [What to do with the output]
2. [Integration point]
```

### File 10: Agent Manifest (agents/cs-my-skill.yaml)
```yaml
name: "cs-my-skill"
displayName: "My Skill Agent"
description: "Conversational orchestrator for my-skill"
instructions: |
  You are [persona description].
  
  Your decision-making:
  - [Principle 1]
  - [Principle 2]
  - [Principle 3]
  
  Tools available:
  - Run `/cs:my-skill [input]` for the deterministic solver
  - [Other MCP tools as needed]
  
  Your approach:
  1. [Step 1]
  2. [Step 2]
  3. [Step 3]
  
  Never: [Anti-patterns]
  
  Always: [Best practices]

tools:
  - name: "Bash"
  - name: "Read"
  - name: "Write"
  # Add tools as needed
```

### File 11: Slash Command Docs (commands/my-skill.md)
```markdown
# /cs:my-skill

**Usage:** `/cs:my-skill [argument]`

**Description:** [One-line pitch]

**When to use:** [3-5 scenarios]

**Example:**
```
/cs:my-skill "input value"
→ [Example output]
```

**See also:** `/cs:related-skill`, `/skill-in-different-domain`
```

## Agent Authoring: Three Patterns

### Pattern 1: Orchestrator Agent (`context: fork`)
Routes complex tasks to specialist skills.

```yaml
name: "cs-chief-strategy-officer"
instructions: |
  You are a strategic orchestrator.
  
  When asked for a strategy, you:
  1. Ask clarifying questions (one per turn)
  2. Run specialized sub-skills as needed
  3. Synthesize findings into recommendation
  4. Route implementation to appropriate specialist

context: "fork"  # Each turn can spawn child agents
tools:
  - Bash
  - Read
  # Invoke sub-skills via /cs:*
```

**When to use:** Multi-step workflows involving different domains

### Pattern 2: Specialist Agent
Deep expertise in one domain with strong opinions.

```yaml
name: "cs-security-auditor"
instructions: |
  You are paranoid. Question every input/output boundary.
  
  Your approach:
  1. Ask: "What could go wrong?"
  2. Check: OWASP Top 10, CVE history
  3. Report: Risk score + mitigation

tools:
  - Read
  - Bash: security scan commands only
```

**When to use:** Deep domain expertise needed

### Pattern 3: Router Agent
Deterministic classification to appropriate handler.

```yaml
name: "cs-superpowers-router"
instructions: |
  Classify the user's request into one of 5 categories:
  - Plugin discovery → /cs:plugin-discover
  - MCP setup → /cs:mcp-onboard
  - Skill authoring → /cs:write-a-skill
  - Configuration → /config
  - Other → ask clarifying question
  
  Route with confidence score ≥ 0.8, else ask.

tools:
  - Bash
```

**When to use:** Requests span multiple domains

## Quality Gates: The Karpathy Discipline

Before publishing a skill, verify:

### 1. Scope Gate
- [ ] Solves one specific problem (not 5 things)
- [ ] 15-minute workflows (not 2-hour investigations)
- [ ] Distinct from existing skills (check `/cs:` commands)
- [ ] Clear use-case boundary

### 2. Documentation Gate
- [ ] SKILL.md: 1-2 sentence pitch in first line
- [ ] Workflows section: 2-3 step-by-step flows
- [ ] References: 5-7 cited sources (real citations)
- [ ] No generic advice (framework-specific)

### 3. Tool Gate (for each script)
- [ ] `--help` works
- [ ] `--sample` shows usage
- [ ] `--json` output available
- [ ] Exit codes: 0 success, non-zero errors
- [ ] No external dependencies
- [ ] No LLM calls
- [ ] Deterministic (same input → same output)
- [ ] Input validation + error messages

### 4. Reference Gate (for each doc)
- [ ] 5-7 sources minimum
- [ ] Each source cited with URL
- [ ] No AI-generated content
- [ ] Primary sources (avoid re-quotes)
- [ ] Specific citations (chapter/section, not "page 1-200")

### 5. Security Gate
- [ ] No hardcoded secrets
- [ ] No shell injection risks
- [ ] No unvalidated file operations
- [ ] MCP calls only via env var tokens

### 6. Integration Gate
- [ ] Agent manifest (cs-* agent exists)
- [ ] Command docs (/cs:* command documented)
- [ ] Related skills linked
- [ ] Prerequisite skills documented

### 7. Audit Gate (run tools)
```bash
python scripts/tool_1.py --help
python scripts/tool_1.py --sample
python scripts/tool_1.py --json "test input"
# All should exit 0
```

### 8. Marketplace Gate
- [ ] plugin.json valid JSON
- [ ] All skill paths relative (start with `./`)
- [ ] License specified (MIT recommended)
- [ ] Author name + URL

## Common Antipatterns

| Antipattern | Problem | Fix |
|---|---|---|
| LLM call in tool | Breaks portability + costs | Use deterministic logic |
| External API without env var | Can't share code | Add env var documentation |
| 50-page reference | Unmaintainable | Split into 3 focused docs |
| No usage examples | Unclear how to invoke | Add sample usage section |
| Tool with no `--json` | Hard to automate | Add JSON output mode |
| Generic advice ("be agile") | Not actionable | Use specific frameworks |
| Circular references | Confusion | Reference external sources only |
| Single-source reference | Unreliable | Cite 5-7 independent sources |
| Missing exit codes | Hard to script | Document all exit scenarios |
| Tool dependency bloat | Hard to deploy | Use stdlib only |

## References

1. **Matt Pocock — "Writing Skills"**  
   https://mattpocock.com/  
   Forcing-question discipline, one-turn execution, artifact-driven handoffs

2. **Andrej Karpathy — "The Simple Path to Good Software"**  
   https://karpathy.github.io/  
   Simplicity, testability, deterministic first principles

3. **GitHub Copilot Best Practices**  
   https://github.com/features/copilot  
   Skill composition, tool orchestration, agent patterns

4. **Claude Code Documentation**  
   https://code.claude.com/docs/en/plugins-development  
   Plugin manifest, tool API, agent YAML schema

5. **UNIX Philosophy**  
   McIlroy, Pinson, Tague (1978)  
   Single responsibility, composability, plain text interfaces

6. **Prompt Engineering for Systems**  
   Anthropic Research (2024)  
   Tool use, agent design, multi-turn conversation

7. **claude-skills Repository — SKILL-AUTHORING-STANDARD.md**  
   https://github.com/alirezarezvani/claude-skills  
   11-file template, quality checklist, examples

---

**Last Updated:** August 2026  
**Skill Count:** 354 production-ready skills in repository  
**Recommended Development Time:** 2-4 hours per skill

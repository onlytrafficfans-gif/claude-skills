#!/usr/bin/env python3
"""
Capability Matcher - Find the right skill/plugin combination for your workflow.

Analyzes user goals and matches them to plugins, skills, and MCP servers
from the claude-skills ecosystem.
"""

import json
import sys
from typing import List, Dict, Any, Tuple

# Workflow capability matrix
CAPABILITY_MAP = {
    "Code Review": {
        "skills": ["engineering/code-reviewer", "engineering/security-guidance"],
        "mcp": ["github"],
        "difficulty": "beginner",
        "time_to_value": "5m",
    },
    "API Design": {
        "skills": ["engineering/api-design-reviewer", "engineering/openapi-auditor"],
        "mcp": ["github"],
        "difficulty": "intermediate",
        "time_to_value": "15m",
    },
    "Database Design": {
        "skills": ["engineering-team/db-designer", "engineering/schema-auditor"],
        "mcp": ["supabase"],
        "difficulty": "intermediate",
        "time_to_value": "20m",
    },
    "SEO Optimization": {
        "skills": ["marketing/seo-auditor", "marketing/aeo"],
        "mcp": [],
        "difficulty": "beginner",
        "time_to_value": "10m",
    },
    "Content Strategy": {
        "skills": ["marketing/copywriting", "marketing/brand-voice"],
        "mcp": [],
        "difficulty": "beginner",
        "time_to_value": "15m",
    },
    "Product Planning": {
        "skills": ["product-team/jtbd-explorer", "product-team/rice-scorer"],
        "mcp": ["linear"],
        "difficulty": "intermediate",
        "time_to_value": "25m",
    },
    "Customer Research": {
        "skills": ["product-team/ux-researcher", "research-ops/product-research"],
        "mcp": [],
        "difficulty": "intermediate",
        "time_to_value": "30m",
    },
    "Performance Optimization": {
        "skills": ["engineering/performance-profiler", "engineering/slo-architect"],
        "mcp": [],
        "difficulty": "advanced",
        "time_to_value": "45m",
    },
    "Incident Response": {
        "skills": ["engineering/incident-commander", "engineering/incident-response"],
        "mcp": ["slack", "github"],
        "difficulty": "advanced",
        "time_to_value": "5m",
    },
    "Security Audit": {
        "skills": ["engineering/security-guidance", "engineering/threat-detection"],
        "mcp": ["github"],
        "difficulty": "advanced",
        "time_to_value": "30m",
    },
    "Team Building": {
        "skills": ["c-level-advisor/vpe-advisor", "c-level-advisor/organizational-design"],
        "mcp": ["linear"],
        "difficulty": "advanced",
        "time_to_value": "60m",
    },
    "Financial Planning": {
        "skills": ["finance/financial-analysis", "finance/saas-metrics"],
        "mcp": [],
        "difficulty": "intermediate",
        "time_to_value": "45m",
    },
}

# MCP server details
MCP_SERVERS = {
    "github": {
        "name": "GitHub",
        "capabilities": ["PR management", "Issue tracking", "Code search", "Deploy control"],
        "auth_required": True,
    },
    "slack": {
        "name": "Slack",
        "capabilities": ["Channel search", "DM history", "Message send"],
        "auth_required": True,
    },
    "linear": {
        "name": "Linear",
        "capabilities": ["Issue sync", "Team knowledge", "Status updates"],
        "auth_required": True,
    },
    "figma": {
        "name": "Figma",
        "capabilities": ["Design read", "Component mapping", "Screenshot export"],
        "auth_required": True,
    },
    "supabase": {
        "name": "Supabase",
        "capabilities": ["Database", "Migrations", "Edge functions"],
        "auth_required": True,
    },
}


def match_capabilities(goal: str, role: str = None) -> Dict[str, Any]:
    """
    Match user goal to recommended capabilities.

    Args:
        goal: User's objective (e.g., "Code Review", "SEO Optimization")
        role: Optional user role (e.g., "engineer", "marketer", "pm")

    Returns:
        Dictionary with skill recommendations, MCP servers, and setup steps
    """
    # Find closest match (case-insensitive)
    goal_normalized = goal.lower()
    matches = [
        (cap, score)
        for cap, score in [
            (k, len(set(goal_normalized.split()) & set(k.lower().split())))
            for k in CAPABILITY_MAP.keys()
        ]
        if score > 0
    ]

    if not matches:
        return {
            "status": "no_match",
            "message": f"No capability found for '{goal}'. Try one of: {', '.join(CAPABILITY_MAP.keys())}",
            "suggestions": list(CAPABILITY_MAP.keys())[:5],
        }

    best_match = max(matches, key=lambda x: x[1])
    capability = best_match[0]
    config = CAPABILITY_MAP[capability]

    # Prepare response
    mcp_required = [MCP_SERVERS[mcp] for mcp in config["mcp"]]

    setup_steps = []
    if config["mcp"]:
        setup_steps.append(f"1. Install MCP servers: {', '.join(config['mcp'])}")
    setup_steps.extend([
        f"2. Install skills: {', '.join(config['skills'][:2])}",
        f"3. Configure permissions in Claude Code settings",
        f"4. Run /cs:[skill-name] to begin",
    ])

    return {
        "status": "match_found",
        "capability": capability,
        "skills": config["skills"],
        "mcp_servers": mcp_required,
        "difficulty": config["difficulty"],
        "time_to_value": config["time_to_value"],
        "setup_steps": setup_steps,
        "recommendation": format_match_recommendation(capability, config),
    }


def format_match_recommendation(capability: str, config: Dict[str, Any]) -> str:
    """Format recommendation text."""
    mcp_text = f" + {len(config['mcp'])} MCP server(s)" if config["mcp"] else ""
    return (
        f"To accomplish '{capability}', install {len(config['skills'])} skill(s){mcp_text}.\n"
        f"Difficulty: {config['difficulty']} | Time to value: {config['time_to_value']}"
    )


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Match user goals to Claude Code capabilities")
    parser.add_argument(
        "goal",
        type=str,
        help="Your goal or objective (e.g., 'Code Review', 'SEO Optimization')"
    )
    parser.add_argument(
        "-r", "--role",
        type=str,
        choices=["engineer", "marketer", "pm", "executive", "designer"],
        help="Your role (optional, for filtered recommendations)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON"
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Show sample usage"
    )

    args = parser.parse_args()

    if args.sample:
        print("Sample usage:")
        print("  python capability_matcher.py 'Code Review'")
        print("    → Get setup steps to review code")
        print("")
        print("  python capability_matcher.py 'SEO Optimization' --role marketer")
        print("    → Marketer-specific SEO workflow")
        print("")
        print("  python capability_matcher.py 'Product Planning' --json")
        print("    → Product planning capabilities as JSON")
        sys.exit(0)

    result = match_capabilities(goal=args.goal, role=args.role)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["status"] == "match_found":
            print(f"\n✓ {result['recommendation']}\n")
            print("Setup steps:")
            for step in result["setup_steps"]:
                print(f"  {step}")
            print("")
        else:
            print(f"\n✗ {result['message']}\n")
            print("Available capabilities:")
            for i, cap in enumerate(result["suggestions"], 1):
                print(f"  {i}. {cap}")
            print("")

    sys.exit(0)


if __name__ == "__main__":
    main()

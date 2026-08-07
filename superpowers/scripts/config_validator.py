#!/usr/bin/env python3
"""
Configuration Validator - Audit and optimize your Claude Code setup.

Validates model settings, tool permissions, cache configuration, and MCP servers.
Provides actionable recommendations for performance and security.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Any, Tuple

# Recommended defaults
RECOMMENDED_CONFIG = {
    "model": "claude-opus-5",
    "model_fast": "claude-haiku-4-5-20251001",
    "cache_enabled": True,
    "prompt_cache_tokens_fraction": 0.25,
}

# Safe tools to allowlist (won't need permission prompts)
SAFE_TOOLS_ALLOWLIST = [
    "Read",  # File read (local only)
    "Glob",  # File pattern matching
    "Grep",  # Content search
    "Bash:git",  # Git operations
    "Bash:npm test",  # Test runs
    "Bash:npm start",  # Local server start
]

# Security checks
SECURITY_CHECKS = [
    {
        "name": "prompt_cache",
        "description": "Prompt caching enabled for large codebases",
        "benefit": "25-40% token savings on repeated analysis",
        "risk": "none",
    },
    {
        "name": "tool_allowlist",
        "description": "Read-only tools allowlisted",
        "benefit": "Reduces permission prompts for common read operations",
        "risk": "none",
    },
    {
        "name": "mcp_auth",
        "description": "MCP servers authenticated",
        "benefit": "Secure access to external services",
        "risk": "Medium if credentials exposed",
    },
    {
        "name": "git_hooks",
        "description": "Pre-commit hooks configured",
        "benefit": "Prevents accidental commits of secrets or bad code",
        "risk": "Low if hooks are sound",
    },
]


def validate_config(config_path: str = None) -> Dict[str, Any]:
    """
    Validate Claude Code configuration.

    Args:
        config_path: Path to settings.json (defaults to ~/.claude/settings.json)

    Returns:
        Dictionary with validation results, scores, and recommendations
    """
    if not config_path:
        config_path = str(Path.home() / ".claude" / "settings.json")

    config_file = Path(config_path)
    checks = []

    # 1. File exists
    if not config_file.exists():
        return {
            "status": "no_config",
            "message": f"Claude Code settings not found at {config_path}",
            "setup_url": "https://code.claude.com/docs/configure",
            "recommended_first_step": "Run: /config",
        }

    # Load config
    try:
        with open(config_file) as f:
            config = json.load(f)
    except json.JSONDecodeError:
        return {
            "status": "invalid_json",
            "message": f"Invalid JSON in {config_path}",
            "fix": "Manually edit the file or delete and run /config to regenerate",
        }

    # 2. Model check
    model = config.get("model")
    model_score = 0
    if model == RECOMMENDED_CONFIG["model"]:
        model_score = 10
        model_status = "optimal"
    elif model in ["claude-opus-5", "claude-sonnet-5"]:
        model_score = 8
        model_status = "good"
    elif model and "claude" in model.lower():
        model_score = 5
        model_status = "acceptable"
    else:
        model_score = 0
        model_status = "not_claude"

    checks.append({
        "name": "model_selection",
        "status": model_status,
        "current": model,
        "recommended": RECOMMENDED_CONFIG["model"],
        "score": model_score,
        "note": "Use latest Claude 5 for complex reasoning, Haiku 4.5 for speed",
    })

    # 3. Cache check
    cache_enabled = config.get("enable_prompt_cache", False)
    cache_score = 10 if cache_enabled else 3
    checks.append({
        "name": "prompt_cache",
        "status": "enabled" if cache_enabled else "disabled",
        "current": cache_enabled,
        "recommended": True,
        "score": cache_score,
        "benefit": "25-40% token savings on large codebase analysis",
    })

    # 4. Tool allowlist check
    allowed_tools = config.get("allowed_tools", [])
    safe_allowed = len([t for t in allowed_tools if any(
        safe in t for safe in ["Read", "Glob", "Grep", "git"]
    )])
    tools_score = min(10, safe_allowed * 2)
    checks.append({
        "name": "tool_allowlist",
        "status": "partial" if allowed_tools else "none",
        "current": len(allowed_tools),
        "score": tools_score,
        "recommendation": f"Add {len(SAFE_TOOLS_ALLOWLIST) - safe_allowed} more safe tools",
    })

    # 5. MCP servers check
    mcp_count = len(config.get("mcp_servers", {}))
    mcp_score = min(10, mcp_count * 2)
    checks.append({
        "name": "mcp_servers",
        "status": "configured" if mcp_count >= 1 else "none",
        "current": mcp_count,
        "score": mcp_score,
        "recommendation": "Recommended: GitHub, Linear, Figma, Slack, Supabase",
    })

    # Calculate overall score
    overall_score = sum(c["score"] for c in checks) / len(checks)

    # Generate recommendations
    recommendations = []
    for check in checks:
        if check["score"] < 8:
            if check["name"] == "model_selection":
                recommendations.append(f"Upgrade model to {check['recommended']}")
            elif check["name"] == "prompt_cache":
                recommendations.append("Enable prompt caching for large codebases")
            elif check["name"] == "tool_allowlist":
                recommendations.append(f"Allowlist safe tools: {', '.join(SAFE_TOOLS_ALLOWLIST[:3])}")
            elif check["name"] == "mcp_servers":
                recommendations.append("Install MCP servers: github, linear, figma")

    return {
        "status": "valid",
        "config_path": config_path,
        "overall_score": round(overall_score, 1),
        "checks": checks,
        "recommendations": recommendations,
        "summary": format_summary(overall_score, checks, recommendations),
    }


def format_summary(score: float, checks: List[Dict], recs: List[str]) -> str:
    """Format summary text."""
    if score >= 8:
        health = "✓ Excellent"
    elif score >= 6:
        health = "⚠ Good"
    else:
        health = "✗ Needs work"

    summary = f"{health} ({score}/10)\n"
    if recs:
        summary += f"\nTop 2 recommendations:\n"
        for i, rec in enumerate(recs[:2], 1):
            summary += f"  {i}. {rec}\n"

    return summary


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Validate Claude Code configuration")
    parser.add_argument(
        "-c", "--config",
        type=str,
        help="Path to settings.json (default: ~/.claude/settings.json)"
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
        print("  python config_validator.py")
        print("    → Validate default Claude Code settings")
        print("")
        print("  python config_validator.py -c ./project/.claude/settings.json")
        print("    → Validate project-specific settings")
        print("")
        print("  python config_validator.py --json")
        print("    → Output validation as JSON")
        sys.exit(0)

    result = validate_config(config_path=args.config)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        if result["status"] != "valid":
            print(f"\n✗ {result.get('message', 'Error')}\n")
            if "fix" in result:
                print(f"Fix: {result['fix']}\n")
        else:
            print(f"\nConfiguration Validation\n{result['summary']}")
            print("Detailed checks:")
            for check in result["checks"]:
                icon = "✓" if check["score"] >= 8 else "⚠" if check["score"] >= 5 else "✗"
                print(
                    f"  {icon} {check['name']:20} | "
                    f"Score: {check['score']}/10 | "
                    f"Current: {check.get('current', 'N/A')}"
                )

        sys.exit(0)


if __name__ == "__main__":
    main()

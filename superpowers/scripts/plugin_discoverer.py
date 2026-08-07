#!/usr/bin/env python3
"""
Plugin Discoverer - Find Claude Code plugins by capability.

Provides deterministic plugin matching based on keywords, domain, or capability.
Uses a curated catalog of 82 plugins across 18 domains in the claude-skills ecosystem.
"""

import json
import sys
from typing import List, Dict, Any

# Curated plugin catalog (sample; in production, sync from marketplace.json)
PLUGIN_CATALOG = {
    "productivity": [
        {
            "name": "superpowers",
            "slug": "superpowers",
            "description": "Master Claude Code capabilities and plugin ecosystem",
            "domain": "productivity",
            "keywords": ["plugins", "mcp", "integration", "workflow"],
            "use_when": ["new to Claude Code", "building custom skills", "need integrations"],
        },
        {
            "name": "capture",
            "slug": "capture",
            "description": "Brain-dump-to-action workspace for quick note capture",
            "domain": "productivity",
            "keywords": ["capture", "inbox", "notes", "workspace"],
            "use_when": ["managing ideas", "processing backlog", "quick capture"],
        },
        {
            "name": "email",
            "slug": "email",
            "description": "Email workflow automation and inbox triage system",
            "domain": "productivity",
            "keywords": ["email", "inbox", "automation", "triage"],
            "use_when": ["organizing email", "automation rules", "inbox zero"],
        },
    ],
    "engineering": [
        {
            "name": "ship-gate",
            "slug": "ship-gate",
            "description": "Pre-production audit (89 checks, 8 categories)",
            "domain": "engineering",
            "keywords": ["audit", "checklist", "production", "quality"],
            "use_when": ["before shipping", "production audit", "quality check"],
        },
        {
            "name": "autoresearch-agent",
            "slug": "autoresearch-agent",
            "description": "Karpathy file-optimization loop for codebase improvements",
            "domain": "engineering",
            "keywords": ["optimization", "refactoring", "analysis", "agent"],
            "use_when": ["improving codebase", "optimization search", "refactoring"],
        },
    ],
    "marketing": [
        {
            "name": "copywriting",
            "slug": "copywriting",
            "description": "Brand-voice copywriting and messaging frameworks",
            "domain": "marketing",
            "keywords": ["copy", "messaging", "brand", "content"],
            "use_when": ["writing marketing copy", "brand messaging", "headlines"],
        },
        {
            "name": "seo-auditor",
            "slug": "seo-auditor",
            "description": "On-page SEO audit and recommendation engine",
            "domain": "marketing",
            "keywords": ["seo", "audit", "optimization", "ranking"],
            "use_when": ["seo optimization", "content audit", "ranking improvement"],
        },
    ],
    "product": [
        {
            "name": "jtbd-explorer",
            "slug": "jtbd-explorer",
            "description": "Jobs-to-be-Done framework for product decisions",
            "domain": "product",
            "keywords": ["jtbd", "product", "research", "framework"],
            "use_when": ["user research", "product scoping", "feature decisions"],
        },
        {
            "name": "rice-scorer",
            "slug": "rice-scorer",
            "description": "RICE prioritization framework (Reach, Impact, Confidence, Effort)",
            "domain": "product",
            "keywords": ["prioritization", "roadmap", "scoring", "framework"],
            "use_when": ["prioritizing features", "roadmap planning", "capacity allocation"],
        },
    ],
}


def discover_plugins(keyword: str = None, domain: str = None, count: int = 5) -> Dict[str, Any]:
    """
    Discover plugins by keyword or domain.

    Args:
        keyword: Search term (e.g., "email", "seo", "git")
        domain: Domain filter (e.g., "marketing", "engineering", "productivity")
        count: Maximum results to return

    Returns:
        Dictionary with results, scores, and recommendations
    """
    results = []

    # Flatten catalog
    all_plugins = []
    for domain_name, plugins in PLUGIN_CATALOG.items():
        all_plugins.extend(plugins)

    # Filter by domain if specified
    if domain:
        all_plugins = [p for p in all_plugins if p["domain"].lower() == domain.lower()]

    # Score plugins by keyword match
    scored_plugins = []
    for plugin in all_plugins:
        score = 0
        if keyword:
            keyword_lower = keyword.lower()
            # Exact match in name
            if keyword_lower in plugin["name"].lower():
                score += 10
            # Match in keywords
            if any(keyword_lower in k.lower() for k in plugin["keywords"]):
                score += 5
            # Match in description
            if keyword_lower in plugin["description"].lower():
                score += 2
            # Match in use_when
            if any(keyword_lower in u.lower() for u in plugin["use_when"]):
                score += 3
        else:
            # No keyword: all plugins score equally
            score = 1

        if score > 0 or not keyword:
            scored_plugins.append({**plugin, "score": score})

    # Sort by score, take top N
    results = sorted(scored_plugins, key=lambda x: x["score"], reverse=True)[:count]

    return {
        "results": results,
        "total_found": len(results),
        "query": {"keyword": keyword, "domain": domain},
        "recommendation": format_recommendation(results),
    }


def format_recommendation(plugins: List[Dict[str, Any]]) -> str:
    """Format recommendation text for top result."""
    if not plugins:
        return "No plugins found matching your criteria."

    top = plugins[0]
    return f"Top match: {top['name']} — {top['description']}\n\nUse when: {', '.join(top['use_when'][:2])}"


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Discover Claude Code plugins by capability or domain"
    )
    parser.add_argument(
        "-k", "--keyword",
        type=str,
        help="Search keyword (e.g., 'email', 'seo', 'git')"
    )
    parser.add_argument(
        "-d", "--domain",
        type=str,
        choices=list(PLUGIN_CATALOG.keys()),
        help="Filter by domain"
    )
    parser.add_argument(
        "-c", "--count",
        type=int,
        default=5,
        help="Maximum results to return (default: 5)"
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
        print("  python plugin_discoverer.py -k email")
        print("    → Find email-related plugins")
        print("")
        print("  python plugin_discoverer.py -d marketing")
        print("    → Find all marketing plugins")
        print("")
        print("  python plugin_discoverer.py -k seo -d marketing -c 10")
        print("    → Find up to 10 marketing plugins matching 'seo'")
        print("")
        print("  python plugin_discoverer.py -k git --json")
        print("    → Find git-related plugins, output as JSON")
        sys.exit(0)

    result = discover_plugins(
        keyword=args.keyword,
        domain=args.domain,
        count=args.count
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"\nDiscovered {result['total_found']} plugin(s)")
        print(f"Query: keyword={result['query']['keyword']}, domain={result['query']['domain']}")
        print(f"\n{result['recommendation']}\n")

        if len(result['results']) > 1:
            print("Other matches:")
            for i, p in enumerate(result['results'][1:], 1):
                print(f"  {i}. {p['name']} ({p['domain']}) — {p['description']}")

        sys.exit(0)


if __name__ == "__main__":
    main()

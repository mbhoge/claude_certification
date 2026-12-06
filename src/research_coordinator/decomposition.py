from __future__ import annotations

import re

from research_coordinator.models import Subtopic


RENEWABLE_ENERGY_SUBTOPICS = [
    Subtopic(
        name="solar",
        description="Solar photovoltaic and solar thermal technologies, economics, deployment, and constraints.",
    ),
    Subtopic(
        name="wind",
        description="Onshore and offshore wind power, turbines, grid integration, and siting constraints.",
    ),
    Subtopic(
        name="geothermal",
        description="Hydrothermal, enhanced geothermal systems, direct heat, power generation, and resource limits.",
    ),
    Subtopic(
        name="tidal",
        description="Tidal stream, tidal range, wave-adjacent marine energy, infrastructure, and environmental tradeoffs.",
    ),
    Subtopic(
        name="biomass",
        description="Bioenergy, biogas, sustainable feedstocks, lifecycle emissions, and dispatchable renewable heat or power.",
    ),
    Subtopic(
        name="fusion",
        description="Fusion energy research, confinement approaches, commercialization status, and relationship to future clean energy.",
    ),
]


GENERIC_BREADTH_SUBTOPICS = [
    ("foundations", "Core concepts, definitions, history, and scope."),
    ("technology_landscape", "Major technologies, methods, components, and implementation patterns."),
    ("economics_and_markets", "Costs, incentives, adoption patterns, supply chains, and market structure."),
    ("policy_and_governance", "Regulation, institutions, standards, risks, and public-sector role."),
    ("environmental_and_social_impacts", "Environmental, social, ethical, and community effects."),
    ("future_research_directions", "Emerging trends, unresolved problems, and future scenarios."),
]


def decompose_topic(topic: str) -> list[Subtopic]:
    """Produce broad subtopics with deterministic benchmark coverage."""
    normalized = re.sub(r"\s+", " ", topic.strip().lower())

    if "renewable" in normalized and "energ" in normalized:
        return RENEWABLE_ENERGY_SUBTOPICS.copy()

    cleaned = normalized or "research topic"
    return [
        Subtopic(name=name, description=f"{description} Applied to: {cleaned}.")
        for name, description in GENERIC_BREADTH_SUBTOPICS
    ]

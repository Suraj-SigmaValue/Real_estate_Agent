"""
Query Preprocessor — Classifies user queries into intent categories
and extracts entities before the agent even starts reasoning.
This makes the agent smarter by giving it structured context upfront.
"""

import re
from dataclasses import dataclass

@dataclass
class ParsedQuery:
    original: str
    intent: str            # valuation, comparison, due_diligence, market_trends, calculator, infrastructure, general
    projects: list         # extracted project names
    locations: list        # extracted location/micro-market names
    cities: list           # extracted city names
    bhk: str              # extracted BHK config
    budget: float         # extracted budget number
    is_comparison: bool   # whether user wants to compare two things
    enriched_prompt: str  # enhanced version of the query for the agent

# Known project keywords for entity extraction
KNOWN_PROJECTS = [
    "vtp bellissimo", "godrej nirvaan", "kolte patil life republic",
    "puranik city reserva", "jai ganesh vision"
]

KNOWN_LOCATIONS = [
    "hinjewadi", "wakad", "akurdi", "baner", "kharadi", 
    "hadapsar", "viman nagar", "kiwale"
]

KNOWN_CITIES = [
    "pune", "thane", "mumbai", "bangalore", "hyderabad", "delhi"
]

VALUATION_KEYWORDS = ["valuation", "value", "worth", "rate", "price", "cost", "how much", "psf", "per sqft", "per sq ft"]
COMPARISON_KEYWORDS = ["compare", "vs", "versus", "better", "difference", "between"]
DUE_DILIGENCE_KEYWORDS = ["rera", "approved", "legal", "encumbrance", "clear title", "developer", "unsold", "inventory"]
TREND_KEYWORDS = ["trend", "market", "sentiment", "growth", "appreciate", "future", "forecast"]
CALC_KEYWORDS = ["stamp duty", "registration", "rental yield", "emi", "tax"]
INFRA_KEYWORDS = ["school", "hospital", "metro", "amenity", "nearby", "infrastructure", "location score"]

def classify_query(question: str) -> ParsedQuery:
    """Classify user query into intent and extract entities."""
    q = question.lower().strip()
    
    # Extract projects
    projects = []
    for p in KNOWN_PROJECTS:
        if p in q:
            projects.append(p.title())
    
    # Extract locations
    locations = []
    for loc in KNOWN_LOCATIONS:
        if loc in q:
            locations.append(loc.title())
            
    # Extract cities
    cities = []
    for city in KNOWN_CITIES:
        if city in q:
            cities.append(city.title())
    
    # Extract BHK
    bhk_match = re.search(r'(\d)\s*bhk', q)
    bhk = f"{bhk_match.group(1)}BHK" if bhk_match else None
    
    # Extract budget/price numbers
    budget = None
    budget_match = re.search(r'(\d+\.?\d*)\s*(cr|crore|lakh|lac|l)', q)
    if budget_match:
        num = float(budget_match.group(1))
        unit = budget_match.group(2)
        if unit in ('cr', 'crore'):
            budget = num * 10_000_000
        elif unit in ('lakh', 'lac', 'l'):
            budget = num * 100_000
    
    # Classify intent
    is_comparison = any(kw in q for kw in COMPARISON_KEYWORDS)
    
    if is_comparison:
        intent = "comparison"
    elif any(kw in q for kw in DUE_DILIGENCE_KEYWORDS):
        intent = "due_diligence"
    elif any(kw in q for kw in CALC_KEYWORDS):
        intent = "calculator"
    elif any(kw in q for kw in INFRA_KEYWORDS):
        intent = "infrastructure"
    elif any(kw in q for kw in TREND_KEYWORDS):
        intent = "market_trends"
    elif any(kw in q for kw in VALUATION_KEYWORDS):
        intent = "valuation"
    else:
        intent = "general"
    
    # Build enriched prompt with structured context
    enriched = f"[QUERY CLASSIFICATION]\n"
    enriched += f"Intent: {intent}\n"
    if projects:
        enriched += f"Detected Projects: {', '.join(projects)}\n"
    if locations:
        enriched += f"Detected Locations: {', '.join(locations)}\n"
    if cities:
        enriched += f"Detected Cities: {', '.join(cities)}\n"
    if bhk:
        enriched += f"BHK Filter: {bhk}\n"
    if budget:
        enriched += f"Budget: ₹{budget:,.0f}\n"
    if is_comparison:
        enriched += f"Mode: COMPARISON — compare the entities side by side\n"
    enriched += f"\n[USER QUESTION]\n{question}"
    
    return ParsedQuery(
        original=question,
        intent=intent,
        projects=projects,
        locations=locations,
        cities=cities,
        bhk=bhk,
        budget=budget,
        is_comparison=is_comparison,
        enriched_prompt=enriched
    )

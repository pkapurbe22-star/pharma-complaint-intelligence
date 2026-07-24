"""A transparent LangGraph complaint-triage workflow.

The workflow is deterministic in local demo mode. Add a Groq-backed decision node
using GROQ_API_KEY for production structured reasoning without changing the API.
"""
from typing import TypedDict
from langgraph.graph import END, StateGraph


class TriageState(TypedDict, total=False):
    product_name: str
    batch_no: str
    description: str
    severity: str
    category: str
    summary: str
    reasoning: str
    completeness: list[str]
    duplicate_candidates: list[str]
    capa_recommendation: str


def assess_risk(state: TriageState):
    text = state["description"].lower()
    critical = ("patient", "adverse", "contamination", "foreign particle", "sterility", "injury")
    high = ("broken", "leak", "missing", "wrong label", "discolor", "cracked")
    if any(term in text for term in critical):
        return {"severity": "Critical", "reasoning": "Potential patient-safety or contamination signal detected."}
    if any(term in text for term in high):
        return {"severity": "High", "reasoning": "Likely product-quality defect with market-impact potential."}
    return {"severity": "Medium", "reasoning": "Quality concern needs investigation; no immediate safety signal identified."}


def classify(state: TriageState):
    text = state["description"].lower()
    groups = {
        "Packaging defect": ("blister", "carton", "seal", "pack", "leak"),
        "Product appearance": ("discolor", "spot", "crack", "particle", "appearance"),
        "Labelling": ("label", "leaflet", "print", "expiry"),
        "Delivery / distribution": ("delivery", "transit", "received late"),
    }
    category = next((name for name, words in groups.items() if any(word in text for word in words)), "Product quality")
    return {"category": category}


def enrich(state: TriageState):
    guidance = []
    if len(state["description"]) < 80:
        guidance.append("Request photos and a detailed defect description.")
    guidance.append("Confirm sample availability and market distribution status.")
    return {
        "summary": f"{state['category']} complaint for {state['product_name']} (batch {state['batch_no']}). {state['description'][:180]}",
        "completeness": guidance,
        "duplicate_candidates": [],
        "capa_recommendation": "Open a deviation investigation, retain affected samples, review batch and packaging records, then define CAPA from the confirmed root cause.",
    }


workflow = StateGraph(TriageState)
workflow.add_node("assess_risk", assess_risk)
workflow.add_node("classify", classify)
workflow.add_node("enrich", enrich)
workflow.set_entry_point("assess_risk")
workflow.add_edge("assess_risk", "classify")
workflow.add_edge("classify", "enrich")
workflow.add_edge("enrich", END)
triage_graph = workflow.compile()


def analyze_complaint(payload: dict) -> dict:
    return triage_graph.invoke(payload)

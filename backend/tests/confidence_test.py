import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.retrieval.hybrid_search import hybrid_search

results = hybrid_search(
    query="How often are employee access reviews conducted?",
    tenant_id="company_001",
    k=4,
)

print(f"Results: {len(results)}")
for i, doc in enumerate(results, 1):
    m = doc.metadata
    print(
        f"  [{i}] confidence={m.get('confidence')}"
        f"  freshness={m.get('score_freshness')}"
        f"  trust={m.get('score_trust')}"
        f"  overlap={m.get('score_overlap')}"
        f"  chunk={m.get('chunk_index')}"
    )
    print(f"       {doc.page_content[:120]}")

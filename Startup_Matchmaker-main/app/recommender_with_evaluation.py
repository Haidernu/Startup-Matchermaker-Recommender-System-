import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics.pairwise import cosine_similarity
import random
import logging

# Simulated dummy data
def generate_vector(size=8):
    vec = np.random.rand(size)
    return vec / np.linalg.norm(vec)

def encode_entity(entity_id):
    return {
        "industry_vec": generate_vector(),
        "stage_vec": generate_vector(),
        "location_vec": generate_vector(),
        "team_vec": generate_vector(),
        "year_vec": generate_vector(),
        "business_model_vec": generate_vector(),
        "revenue_stage_vec": generate_vector(),
        "customer_segment_vec": generate_vector()
    }

# Dummy investor data
INVESTORS = [
    {
        "id": i,
        "Name": f"Investor {i}",
        "Location": "CityX",
        "processed": {"encoded": encode_entity(i)},
        "Investor Bio": "Some bio",
        "Past Investment Types": "Tech, Health",
        "Investment Stages": "Seed, Series A"
    }
    for i in range(20)
]

# Dummy startup data
STARTUPS = [
    {
        "startup_id": i,
        "Startup Name": f"Startup {i}",
        "Industry": "Tech",
        "Location": "CityY",
        "Funding Stage": "Seed",
        "processed": {"encoded": encode_entity(i)},
        "investor_name": f"Investor {random.randint(0, 19)}"
    }
    for i in range(10)
]

# Dummy interaction data (startup_id -> list of investor ids)
INTERACTIONS = {
    s["startup_id"]: random.sample([inv["id"] for inv in INVESTORS], k=3)
    for s in STARTUPS
}

def compute_similarity(vec1, vec2):
    try:
        return float(cosine_similarity([vec1], [vec2])[0][0])
    except Exception as e:
        logging.warning(f"Similarity error: {e}")
        return 0.0

def calculate_similarity_score(encoded_input, encoded_target):
    base_weights = {
        "industry_vec": 0.35,
        "stage_vec": 0.15,
        "location_vec": 0.1,
        "team_vec": 0.05,
        "year_vec": 0.05,
        "business_model_vec": 0.1,
        "revenue_stage_vec": 0.1,
        "customer_segment_vec": 0.1
    }
    active_keys = [k for k in base_weights if any(encoded_input.get(k, []))]
    total_weight = sum(base_weights[k] for k in active_keys)
    score = 0.0
    for key in active_keys:
        weight = base_weights[key] / total_weight
        sim = compute_similarity(encoded_input.get(key, []), encoded_target.get(key, []))
        score += weight * sim
    return score

def recommend_by_content(encoded_input, top_k=10):
    scores = []
    for inv in INVESTORS:
        score = calculate_similarity_score(encoded_input, inv["processed"]["encoded"])
        if score > 0.1:
            scores.append((score, inv))
    return [inv["id"] for score, inv in sorted(scores, key=lambda x: x[0], reverse=True)[:top_k]]

def recommend_by_collaborative(encoded_input, top_k=10):
    score_map = {}
    for startup in STARTUPS:
        sim = calculate_similarity_score(encoded_input, startup["processed"]["encoded"])
        if sim > 0.1:
            for inv_id in INTERACTIONS.get(startup["startup_id"], []):
                score_map[inv_id] = score_map.get(inv_id, 0) + sim
    return [inv_id for inv_id, _ in sorted(score_map.items(), key=lambda x: x[1], reverse=True)[:top_k]]

def recommend_by_hybrid(encoded_input, top_k=10, a=0.5, b=0.5):
    c_scores = recommend_by_content(encoded_input, top_k * 2)
    collab_scores = recommend_by_collaborative(encoded_input, top_k * 2)
    score_dict = {}
    for inv_id in set(c_scores + collab_scores):
        c = 1 if inv_id in c_scores else 0
        co = 1 if inv_id in collab_scores else 0
        score_dict[inv_id] = a * c + b * co
    return [inv_id for inv_id, _ in sorted(score_dict.items(), key=lambda x: x[1], reverse=True)[:top_k]]

# Precision@K
def precision_at_k(predicted, actual, k):
    return len(set(predicted[:k]) & set(actual)) / k

# Evaluation logic
def evaluate_recommenders():
    strategies = {
        "Content": recommend_by_content,
        "Collaborative": recommend_by_collaborative,
        "Hybrid": recommend_by_hybrid
    }
    K_values = [1, 3, 5, 10]
    results = {s: [] for s in strategies}

    for name, recommender in strategies.items():
        for K in K_values:
            precisions = []
            for s in STARTUPS:
                encoded = s["processed"]["encoded"]
                actual = INTERACTIONS[s["startup_id"]]
                preds = recommender(encoded, top_k=K)
                precisions.append(precision_at_k(preds, actual, K))
            avg_precision = np.mean(precisions)
            results[name].append(avg_precision)
            print(f"{name} — Precision@{K}: {avg_precision:.3f}")
    
    return results, K_values

# Plotting
def plot_precision(results, Ks):
    plt.figure(figsize=(8, 5))
    for name, values in results.items():
        plt.plot(Ks, values, marker='o', label=name)
    plt.xlabel("K")
    plt.ylabel("Precision@K")
    plt.title("Precision@K for Recommender Strategies")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("precision_graph.png")
    plt.show()

if __name__ == "__main__":
    results, Ks = evaluate_recommenders()
    plot_precision(results, Ks)

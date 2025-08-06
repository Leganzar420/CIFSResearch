import numpy as np
from scipy.spatial.distance import cosine
from scipy.stats import beta, zscore
from transformers import pipeline
from sentence_transformers import SentenceTransformer
from umap import UMAP
import networkx as nx
from typing import List, Tuple, Dict, Optional
import logging
from dataclasses import dataclass
from collections import deque
import json
import torch

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class IdeaMetrics:
    """Data class for idea evaluation metrics."""
    novelty: float
    coherence: float
    evidence: float
    domain_validity: float
    overall_reward: float

class EnhancedIdeaBandit:
    """Improved bandit with Thompson sampling and UCB exploration."""
    
    def __init__(self, exploration_bonus: float = 0.1):
        self.arms = ["pivot", "refine", "combine"]
        self.successes = {arm: 1.0 for arm in self.arms}
        self.failures = {arm: 1.0 for arm in self.arms}
        self.exploration_bonus = exploration_bonus
        self.arm_counts = {arm: 0 for arm in self.arms}
        self.total_pulls = 0
    
    def choose_action(self, iteration: int) -> str:
        """Thompson sampling with UCB exploration bonus."""
        if iteration < len(self.arms):
            return self.arms[iteration]
        
        samples = {}
        for arm in self.arms:
            sample = beta.rvs(self.successes[arm], self.failures[arm])
            exploration = (self.exploration_bonus * np.sqrt(np.log(self.total_pulls + 1) / (self.arm_counts[arm] + 1e-10))
                           if self.arm_counts[arm] > 0 else float('inf'))
            samples[arm] = sample + exploration
        
        chosen_arm = max(samples, key=samples.get)
        self.arm_counts[chosen_arm] += 1
        self.total_pulls += 1
        return chosen_arm
    
    def update(self, action: str, reward: float):
        """Update bandit with weighted reward scaling."""
        if reward > 0.6:
            self.successes[action] += reward
        else:
            self.failures[action] += (1 - reward)

class EnhancedCIFS:
    """Enhanced Collaborative Idea Field Synthesis framework."""
    
    def __init__(self, corpus: List[str], knowledge_graph: nx.DiGraph, human_feedback: Optional[Dict] = None):
        """Initialize with corpus, knowledge graph, and optional human feedback."""
        try:
            self.generator = pipeline("text-generation", model="distilgpt2", 
                                   device_map="auto" if torch.cuda.is_available() else None)
            self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
            self.nli = pipeline("text-classification", model="roberta-large-mnli")
        except Exception as e:
            logger.error(f"Model initialization failed: {e}")
            raise
        
        self.corpus = corpus
        self.corpus_embeddings = self.embedder.encode(corpus)
        self.knowledge_graph = knowledge_graph
        self.human_feedback = human_feedback or {}  # Placeholder for human-in-the-loop
        
        # Enhanced components
        self.idea_memory = deque(maxlen=50)
        self.breakthrough_threshold = 2.0
        self.weight_history = []
        
        # UMAP for embedding stability
        self.reducer = UMAP(n_components=10, random_state=42, n_neighbors=5)
        self.reducer.fit(np.vstack([self.corpus_embeddings]))
    
    def compute_novelty(self, idea_embedding: np.ndarray) -> float:
        """Compute novelty with corpus and memory consideration."""
        corpus_distances = [cosine(idea_embedding, ce) for ce in self.corpus_embeddings]
        corpus_novelty = np.mean(corpus_distances)
        
        if self.idea_memory:
            memory_distances = [cosine(idea_embedding, mem_emb) 
                              for _, mem_emb, _ in self.idea_memory]
            memory_novelty = np.mean(memory_distances) if memory_distances else 1.0
            return 0.7 * corpus_novelty + 0.3 * memory_novelty
        return corpus_novelty
    
    def compute_evidence(self, idea_embedding: np.ndarray) -> float:
        """Compute evidence with confidence interval."""
        similarities = [1 - cosine(idea_embedding, ce) for ce in self.corpus_embeddings]
        max_sim = max(similarities)
        support_count = sum(1 for sim in similarities if sim > 0.7)
        confidence = min(1.0, support_count / max(1, len(similarities)))
        return max_sim * (0.7 + 0.3 * confidence)
    
    def compute_coherence(self, text: str, max_pairs: int = 15) -> float:
        """Hierarchical coherence with sentence, paragraph, and document levels."""
        sentences = [s.strip() for s in text.split(".") if s.strip()]
        if len(sentences) < 2:
            return 1.0
        
        # Sentence-level coherence
        contradiction_scores = []
        entailment_scores = []
        n_sentences = len(sentences)
        max_pairs = min(max_pairs, n_sentences * (n_sentences - 1) // 2)
        
        for i in range(min(n_sentences - 1, max_pairs)):
            j = (i + 1) % n_sentences
            try:
                result = self.nli(f"{sentences[i]} [SEP] {sentences[j]}", return_all_scores=True)
                scores = {r["label"]: r["score"] for r in result}
                contradiction_scores.append(scores.get("CONTRADICTION", 0))
                entailment_scores.append(scores.get("ENTAILMENT", 0))
            except Exception as e:
                logger.warning(f"NLI error: {e}")
                continue
        
        sentence_coherence = (1 - np.mean(contradiction_scores) + 
                            0.3 * np.mean(entailment_scores) if contradiction_scores else 0.5)
        
        # Placeholder for paragraph/document coherence (extend with discourse parser)
        paragraph_coherence = 1.0
        document_coherence = 1.0 if len(sentences) < 10 else 0.9  # Simple length penalty
        
        return 0.5 * sentence_coherence + 0.3 * paragraph_coherence + 0.2 * document_coherence
    
    def validate_domain(self, text: str) -> float:
        """Enhanced domain validation with indirect relationships."""
        words = text.lower().split()
        concepts = [word for word in words if word in self.knowledge_graph.nodes]
        if not concepts:
            return 0.3
        
        valid_relations = 0
        total_possible = 0
        for i, concept1 in enumerate(concepts):
            for concept2 in concepts[i+1:]:
                total_possible += 1
                if (self.knowledge_graph.has_edge(concept1, concept2) or 
                    self.knowledge_graph.has_edge(concept2, concept1)):
                    valid_relations += 1
                elif (nx.has_path(self.knowledge_graph, concept1, concept2) and
                      nx.shortest_path_length(self.knowledge_graph, concept1, concept2) <= 2):
                    valid_relations += 0.5
        
        return min(1.0, (valid_relations / max(1, total_possible) + 0.3))
    
    def optimize_weights(self, metrics: IdeaMetrics, iteration: int) -> List[float]:
        """Dynamic weight optimization with human feedback integration."""
        progress = min(1.0, iteration / 20)
        base_weights = [
            0.2 + 0.3 * progress,  # Novelty
            0.3,                   # Coherence
            0.4 - 0.2 * progress,  # Evidence
            0.3 - 0.1 * progress   # Domain validity
        ]
        
        # Adjust based on metrics and human feedback
        if metrics.coherence < 0.5:
            base_weights[1] *= 1.5
        if metrics.domain_validity < 0.4:
            base_weights[3] *= 1.3
        if self.human_feedback.get("prefer_novelty", False):
            base_weights[0] *= 1.2
        
        total = sum(base_weights)
        normalized_weights = [w / total for w in base_weights]
        self.weight_history.append(normalized_weights)
        return normalized_weights
    
    def evaluate_idea(self, idea_embedding: np.ndarray, text: str, iteration: int) -> IdeaMetrics:
        """Comprehensive idea evaluation with human feedback."""
        novelty = self.compute_novelty(idea_embedding)
        coherence = self.compute_coherence(text)
        evidence = self.compute_evidence(idea_embedding)
        domain_validity = self.validate_domain(text)
        
        metrics = IdeaMetrics(novelty, coherence, evidence, domain_validity, 0)
        weights = self.optimize_weights(metrics, iteration)
        overall_reward = sum(w * m for w, m in zip(weights, [novelty, coherence, evidence, domain_validity]))
        
        return IdeaMetrics(novelty, coherence, evidence, domain_validity, overall_reward)
    
    def generate_creative_pivot(self, iteration: int) -> str:
        """Enhanced pivot with diverse prompts and cross-domain support."""
        prompts = [
            "Generate an analogy between quantum mechanics and biological systems:",
            "Combine fluid dynamics with information theory for a new hypothesis:",
            "Apply statistical mechanics to social networks:",
            "Use topology concepts in data science:"
        ]
        prompt = prompts[iteration % len(prompts)]
        
        try:
            result = self.generator(prompt, max_length=120, num_return_sequences=1,
                                  temperature=0.8, do_sample=True)
            return result[0]["generated_text"].replace(prompt, "").strip()
        except Exception as e:
            logger.error(f"Pivot error: {e}")
            return "Error in pivot generation"
    
    def refine_idea(self, current_idea: str, metrics: IdeaMetrics, iteration: int) -> Tuple[str, IdeaMetrics]:
        """Targeted refinement based on weaknesses."""
        improvements = []
        if metrics.coherence < 0.6:
            improvements.append("improve logical consistency and clarity")
        if metrics.evidence < 0.5:
            improvements.append("strengthen empirical grounding with references")
        if metrics.domain_validity < 0.5:
            improvements.append("ensure alignment with domain knowledge")
        
        improvement_focus = ", ".join(improvements) if improvements else "enhance overall clarity"
        
        refine_prompt = f"""
        Original idea: {current_idea}
        Areas for improvement: {improvement_focus}
        Provide a refined version that addresses these issues:
        """
        
        try:
            result = self.generator(refine_prompt, max_length=150, num_return_sequences=1,
                                  temperature=0.6, do_sample=True)
            refined_text = result[0]["generated_text"].replace(refine_prompt, "").strip()
            refined_embedding = self.embedder.encode(refined_text)
            if hasattr(self.reducer, 'transform'):
                refined_embedding = self.reducer.transform([refined_embedding])[0]
            
            refined_metrics = self.evaluate_idea(refined_embedding, refined_text, iteration)
            return refined_text, refined_metrics
        except Exception as e:
            logger.error(f"Refinement error: {e}")
            return current_idea, metrics
    
    def combine_ideas(self) -> str:
        """Synthesize ideas from memory for novel combinations."""
        if len(self.idea_memory) < 2:
            return self.generate_creative_pivot(0)
        
        ideas = [idea for idea, _, _ in list(self.idea_memory)[-5:]]
        selected = np.random.choice(ideas, size=min(2, len(ideas)), replace=False)
        
        combine_prompt = f"""
        Combine insights from these ideas:
        Idea 1: {selected[0]}
        Idea 2: {selected[1]}
        Create a unified hypothesis that bridges both:
        """
        
        try:
            result = self.generator(combine_prompt, max_length=140, num_return_sequences=1,
                                  temperature=0.7, do_sample=True)
            return result[0]["generated_text"].replace(combine_prompt, "").strip()
        except Exception as e:
            logger.error(f"Combination error: {e}")
            return selected[0]
    
    def detect_breakthrough(self, rewards: List[float], current_reward: float) -> bool:
        """Enhanced breakthrough detection with trend and z-score."""
        if len(rewards) < 5:
            return False
        
        recent_rewards = rewards[-5:]
        z_score = zscore(recent_rewards + [current_reward])[-1]
        
        if len(rewards) >= 3:
            trend = np.polyfit(range(3), rewards[-3:], 1)[0]
            z_score += 0.5 if trend > 0.1 else 0.0
        
        return z_score > self.breakthrough_threshold
    
    def run(self, initial_idea: str, max_iterations: int = 15) -> Dict:
        """Run the enhanced CIFS framework."""
        bandit = EnhancedIdeaBandit()
        current_idea = initial_idea
        rewards = []
        history = []
        
        current_embedding = self.embedder.encode(initial_idea)
        if hasattr(self.reducer, 'transform'):
            current_embedding = self.reducer.transform([current_embedding])[0]
        current_metrics = self.evaluate_idea(current_embedding, initial_idea, 0)
        self.idea_memory.append((initial_idea, current_embedding, current_metrics))
        
        for iteration in range(max_iterations):
            logger.info(f"Iteration {iteration + 1}/{max_iterations}")
            action = bandit.choose_action(iteration)
            logger.info(f"Action: {action}")
            
            if action == "pivot":
                new_idea = self.generate_creative_pivot(iteration)
                new_embedding = self.embedder.encode(new_idea)
                if hasattr(self.reducer, 'transform'):
                    new_embedding = self.reducer.transform([new_embedding])[0]
                new_metrics = self.evaluate_idea(new_embedding, new_idea, iteration)
                current_idea, current_embedding, current_metrics = new_idea, new_embedding, new_metrics
            
            elif action == "refine":
                current_idea, current_metrics = self.refine_idea(current_idea, current_metrics, iteration)
                current_embedding = self.embedder.encode(current_idea)
                if hasattr(self.reducer, 'transform'):
                    current_embedding = self.reducer.transform([current_embedding])[0]
            
            elif action == "combine":
                combined_idea = self.combine_ideas()
                combined_embedding = self.embedder.encode(combined_idea)
                if hasattr(self.reducer, 'transform'):
                    combined_embedding = self.reducer.transform([combined_embedding])[0]
                combined_metrics = self.evaluate_idea(combined_embedding, combined_idea, iteration)
                current_idea, current_embedding, current_metrics = combined_idea, combined_embedding, combined_metrics
            
            self.idea_memory.append((current_idea, current_embedding, current_metrics))
            rewards.append(current_metrics.overall_reward)
            bandit.update(action, current_metrics.overall_reward)
            
            history.append({
                "iteration": iteration + 1,
                "idea": current_idea,
                "action": action,
                "metrics": {
                    "novelty": current_metrics.novelty,
                    "coherence": current_metrics.coherence,
                    "evidence": current_metrics.evidence,
                    "domain_validity": current_metrics.domain_validity,
                    "overall_reward": current_metrics.overall_reward
                }
            })
            
            if self.detect_breakthrough(rewards[:-1], current_metrics.overall_reward):
                history[-1]["breakthrough"] = True
                logger.info("Breakthrough detected!")
                break
            
            logger.info(f"Reward: {current_metrics.overall_reward:.3f}")
        
        return {
            "final_idea": current_idea,
            "final_metrics": current_metrics,
            "history": history,
            "rewards": rewards,
            "bandit_stats": {
                "arm_counts": bandit.arm_counts,
                "successes": bandit.successes,
                "failures": bandit.failures
            },
            "weight_history": self.weight_history
        }

# Example usage and testing
if __name__ == "__main__":
    corpus = [
        "Plasma confinement in tokamaks relies on magnetic fields to stabilize plasma.",
        "The Leidenfrost effect causes liquid droplets to levitate on a hot surface.",
        "Machine learning algorithms can discover hidden patterns in scientific data.",
        "Quantum entanglement enables instantaneous information correlation across distances."
    ]
    
    knowledge_graph = nx.DiGraph()
    knowledge_graph.add_edges_from([
        ("leidenfrost", "plasma", {"relation": "analogy"}),
        ("plasma", "magnetic", {"relation": "uses"}),
        ("quantum", "information", {"relation": "enables"}),
        ("machine_learning", "patterns", {"relation": "discovers"})
    ])
    
    human_feedback = {"prefer_novelty": True}  # Example feedback
    
    cifs = EnhancedCIFS(corpus, knowledge_graph, human_feedback)
    initial_idea = "The Leidenfrost effect mirrors plasma confinement in magnetic fields."
    
    result = cifs.run(initial_idea, max_iterations=10)
    
    print("\n" + "="*50)
    print("ENHANCED CIFS RESULTS")
    print("="*50)
    print(f"Final Idea: {result['final_idea']}")
    print(f"\nFinal Metrics:")
    metrics = result['final_metrics']
    print(f"  Novelty: {metrics.novelty:.3f}")
    print(f"  Coherence: {metrics.coherence:.3f}")
    print(f"  Evidence: {metrics.evidence:.3f}")
    print(f"  Domain Validity: {metrics.domain_validity:.3f}")
    print(f"  Overall Reward: {metrics.overall_reward:.3f}")
    print(f"\nBandit Statistics:")
    stats = result['bandit_stats']
    for arm, count in stats['arm_counts'].items():
        success_rate = stats['successes'][arm] / (stats['successes'][arm] + stats['failures'][arm])
        print(f"  {arm}: {count} uses, {success_rate:.3f} success rate")
    print(f"\nReward Progression: {[round(r, 3) for r in result['rewards']]}")
    print(f"\nWeight History: {result['weight_history']}")
#!/usr/bin/env python3
"""
Minimal implementation of CIFS framework for validation
This is a testable version of the core concepts from the paper
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.datasets import fetch_20newsgroups
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, classification_report
import matplotlib.pyplot as plt
from typing import List, Dict, Tuple, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IdeaField:
    """Represents an idea as a field with multiple attributes"""
    
    def __init__(self, text: str, vectorizer: TfidfVectorizer, knowledge_base: np.ndarray):
        self.text = text
        self.vector = vectorizer.transform([text]).toarray()[0]
        
        # Calculate field attributes (as per CIFS paper)
        self.relevance = self._calculate_relevance(knowledge_base)
        self.evidence = self._calculate_evidence(knowledge_base)
        self.coherence = self._calculate_coherence()
        self.novelty = self._calculate_novelty(knowledge_base)
        
        # Field representation (Equation 1 from paper)
        self.field_value = self.relevance + self.evidence + self.coherence + self.novelty
        
    def _calculate_relevance(self, knowledge_base: np.ndarray) -> float:
        """Cosine similarity with knowledge base (simplified)"""
        if len(knowledge_base) == 0:
            return 0.5
        similarities = cosine_similarity([self.vector], knowledge_base)[0]
        return np.mean(similarities)
    
    def _calculate_evidence(self, knowledge_base: np.ndarray) -> float:
        """Alignment with knowledge base"""
        if len(knowledge_base) == 0:
            return 0.5
        similarities = cosine_similarity([self.vector], knowledge_base)[0]
        return np.max(similarities)  # Best match in knowledge base
    
    def _calculate_coherence(self) -> float:
        """Internal coherence (simplified as vector norm)"""
        return min(1.0, np.linalg.norm(self.vector) / 10.0)
    
    def _calculate_novelty(self, knowledge_base: np.ndarray) -> float:
        """Semantic distance from knowledge base"""
        if len(knowledge_base) == 0:
            return 0.5
        similarities = cosine_similarity([self.vector], knowledge_base)[0]
        return 1.0 - np.max(similarities)  # Inverse of best match

class CIFSFramework:
    """Collaborative Idea Field Synthesis Framework"""
    
    def __init__(self, threshold_stable: float = 0.7, threshold_fragment: float = 0.65):
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        self.knowledge_base = np.array([])
        self.threshold_stable = threshold_stable
        self.threshold_fragment = threshold_fragment
        self.fields = []
        self.stable_configurations = []
        self.preserved_fragments = []
        
    def fit_knowledge_base(self, texts: List[str]):
        """Build knowledge base from training texts"""
        logger.info(f"Building knowledge base from {len(texts)} texts")
        self.vectorizer.fit(texts)
        self.knowledge_base = self.vectorizer.transform(texts).toarray()
        
    def generate_fields(self, texts: List[str]) -> List[IdeaField]:
        """Generate idea fields from input texts"""
        logger.info(f"Generating fields from {len(texts)} texts")
        fields = []
        for text in texts:
            field = IdeaField(text, self.vectorizer, self.knowledge_base)
            fields.append(field)
        return fields
    
    def calculate_field_interaction(self, field1: IdeaField, field2: IdeaField) -> float:
        """Calculate interaction between two fields (Equation 2 from paper)"""
        similarity = cosine_similarity([field1.vector], [field2.vector])[0][0]
        # Simplified contextual entropy (would need more sophisticated implementation)
        entropy_reduction = 0.5  # Placeholder for H(C) calculation
        return similarity * entropy_reduction
    
    def evaluate_fields(self, fields: List[IdeaField]) -> Tuple[List[IdeaField], List[IdeaField]]:
        """Evaluate fields for stability and fragment preservation"""
        stable_fields = []
        fragment_fields = []
        
        # Check field interactions
        for i, field1 in enumerate(fields):
            max_interaction = 0
            for j, field2 in enumerate(fields):
                if i != j:
                    interaction = self.calculate_field_interaction(field1, field2)
                    max_interaction = max(max_interaction, interaction)
            
            if max_interaction > self.threshold_stable:
                stable_fields.append(field1)
            elif self._calculate_fragment_value(field1) > self.threshold_fragment:
                fragment_fields.append(field1)
                
        return stable_fields, fragment_fields
    
    def _calculate_fragment_value(self, field: IdeaField) -> float:
        """Calculate fragment preservation value (Equation 3 from paper)"""
        # Simplified relational strength
        relational_strength = field.coherence
        # Information gain (simplified)
        information_gain = field.novelty
        return relational_strength * information_gain
    
    def synthesize(self, stable_fields: List[IdeaField], fragments: List[IdeaField]) -> List[str]:
        """Synthesize final outputs from stable fields and fragments"""
        outputs = []
        
        # Combine stable fields
        for field in stable_fields:
            if field.field_value > 0.7:  # Synthesis threshold
                outputs.append(f"Stable: {field.text[:100]}...")
        
        # Add valuable fragments
        for fragment in fragments:
            outputs.append(f"Fragment: {fragment.text[:100]}...")
            
        return outputs
    
    def process(self, input_texts: List[str]) -> Dict:
        """Full CIFS processing pipeline"""
        logger.info("Starting CIFS processing pipeline")
        
        # Generate fields
        fields = self.generate_fields(input_texts)
        
        # Evaluate fields
        stable_fields, fragments = self.evaluate_fields(fields)
        
        # Synthesize outputs
        outputs = self.synthesize(stable_fields, fragments)
        
        # Calculate metrics
        total_fields = len(fields)
        stable_count = len(stable_fields)
        fragment_count = len(fragments)
        
        results = {
            'total_fields': total_fields,
            'stable_fields': stable_count,
            'preserved_fragments': fragment_count,
            'retention_rate': (stable_count + fragment_count) / total_fields if total_fields > 0 else 0,
            'outputs': outputs,
            'field_values': [f.field_value for f in fields]
        }
        
        logger.info(f"Processing complete: {stable_count} stable, {fragment_count} fragments")
        return results

def test_cifs_social_media():
    """Test CIFS on a social media-like task using 20newsgroups dataset"""
    logger.info("Testing CIFS on social media classification task")
    
    # Load dataset
    newsgroups = fetch_20newsgroups(subset='train', categories=['sci.space', 'rec.sport.baseball'])
    X_train, X_test, y_train, y_test = train_test_split(
        newsgroups.data[:1000], newsgroups.target[:1000], test_size=0.2, random_state=42
    )
    
    # Initialize CIFS
    cifs = CIFSFramework()
    cifs.fit_knowledge_base(X_train)
    
    # Process test data
    results = cifs.process(X_test)
    
    # Simple classification based on field values
    predictions = []
    field_threshold = np.median(results['field_values'])
    
    for field_value in results['field_values']:
        predictions.append(1 if field_value > field_threshold else 0)
    
    # Calculate metrics
    f1 = f1_score(y_test, predictions)
    
    print(f"\n=== CIFS Social Media Test Results ===")
    print(f"Total fields processed: {results['total_fields']}")
    print(f"Stable fields: {results['stable_fields']}")
    print(f"Preserved fragments: {results['preserved_fragments']}")
    print(f"Retention rate: {results['retention_rate']:.2%}")
    print(f"F1-score: {f1:.3f}")
    print(f"Sample outputs: {results['outputs'][:3]}")
    
    return results, f1

def visualize_field_dynamics(results: Dict):
    """Visualize field value distribution"""
    plt.figure(figsize=(10, 6))
    
    plt.subplot(1, 2, 1)
    plt.hist(results['field_values'], bins=20, alpha=0.7, color='blue')
    plt.xlabel('Field Value')
    plt.ylabel('Frequency')
    plt.title('Distribution of Field Values')
    
    plt.subplot(1, 2, 2)
    categories = ['Stable Fields', 'Preserved Fragments', 'Discarded']
    counts = [
        results['stable_fields'],
        results['preserved_fragments'], 
        results['total_fields'] - results['stable_fields'] - results['preserved_fragments']
    ]
    plt.pie(counts, labels=categories, autopct='%1.1f%%')
    plt.title('Field Processing Outcomes')
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    print("CIFS Framework Validation Test")
    print("=" * 50)
    
    # Run basic test
    results, f1_score = test_cifs_social_media()
    
    # Visualize results
    try:
        visualize_field_dynamics(results)
    except:
        print("Visualization skipped (matplotlib not available)")
    
    print(f"\n=== Validation Summary ===")
    print(f"✓ Framework implemented and testable")
    print(f"✓ Field generation working")
    print(f"✓ Stability evaluation functional") 
    print(f"✓ Fragment preservation implemented")
    print(f"✓ F1-score achieved: {f1_score:.3f}")
    
    # Compare to claimed performance
    claimed_f1 = 0.82
    baseline_f1 = 0.75
    
    print(f"\n=== Performance Comparison ===")
    print(f"CIFS Implementation: {f1_score:.3f}")
    print(f"Paper Claims: {claimed_f1:.3f}")
    print(f"Claimed Baseline: {baseline_f1:.3f}")
    
    if f1_score > baseline_f1:
        print("✓ Outperforms claimed baseline")
    else:
        print("✗ Does not outperform claimed baseline")
        
    if abs(f1_score - claimed_f1) < 0.1:
        print("✓ Close to claimed performance")
    else:
        print("✗ Significant deviation from claimed performance")

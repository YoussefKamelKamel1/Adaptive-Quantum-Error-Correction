"""
Performance Analyzer Module

Analyzes and tracks performance metrics of adaptive error correction systems.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class PerformanceMetrics:
    """Metrics for error correction performance."""
    timestamp: int
    logical_error_rate: float
    physical_error_rate: float
    code_used: str
    code_distance: int
    resource_overhead: float
    encoding_cost: int
    decoding_cost: int
    syndrome_extraction_time: float


class PerformanceAnalyzer:
    """
    Analyzes performance of error correction systems.
    
    Tracks metrics to evaluate:
    - Logical error rates
    - Resource usage
    - Adaptive control effectiveness
    - Code comparison
    """
    
    def __init__(self):
        """Initialize analyzer."""
        self.metrics_history: List[PerformanceMetrics] = []
        self.code_statistics: Dict[str, Dict] = defaultdict(lambda: {
            "usage_count": 0,
            "total_error_rate": 0,
            "min_error_rate": float('inf'),
            "max_error_rate": 0,
            "total_overhead": 0
        })
    
    def record_metric(
        self,
        logical_error_rate: float,
        physical_error_rate: float,
        code_name: str,
        code_distance: int,
        resource_overhead: float,
        encoding_cost: int = 0,
        decoding_cost: int = 0,
        syndrome_time: float = 0.0,
        timestamp: Optional[int] = None
    ):
        """
        Record a performance metric.
        
        Args:
            logical_error_rate: Logical error rate
            physical_error_rate: Physical error rate
            code_name: Name of error correction code used
            code_distance: Distance of code
            resource_overhead: Resource overhead ratio
            encoding_cost: Gate cost for encoding
            decoding_cost: Gate cost for decoding
            syndrome_time: Time for syndrome extraction
            timestamp: Timestamp (auto-assigned if None)
        """
        if timestamp is None:
            timestamp = len(self.metrics_history)
        
        metric = PerformanceMetrics(
            timestamp=timestamp,
            logical_error_rate=logical_error_rate,
            physical_error_rate=physical_error_rate,
            code_used=code_name,
            code_distance=code_distance,
            resource_overhead=resource_overhead,
            encoding_cost=encoding_cost,
            decoding_cost=decoding_cost,
            syndrome_extraction_time=syndrome_time
        )
        
        self.metrics_history.append(metric)
        
        # Update statistics
        stats = self.code_statistics[code_name]
        stats["usage_count"] += 1
        stats["total_error_rate"] += logical_error_rate
        stats["min_error_rate"] = min(stats["min_error_rate"], logical_error_rate)
        stats["max_error_rate"] = max(stats["max_error_rate"], logical_error_rate)
        stats["total_overhead"] += resource_overhead
    
    def compute_metrics(
        self,
        code,
        noise_profile,
        distance: int = 5
    ) -> Dict:
        """
        Compute metrics for a code under given noise.
        
        Args:
            code: Error correction code
            noise_profile: Noise profile
            distance: Code distance
            
        Returns:
            Dictionary with computed metrics
        """
        logical_error = code.estimate_logical_error_rate(noise_profile.error_rate)
        
        metrics = {
            "logical_error_rate": logical_error,
            "physical_error_rate": noise_profile.error_rate,
            "threshold_margin": noise_profile.error_rate / code.properties.threshold if code.properties.threshold > 0 else float('inf'),
            "resource_overhead": code.properties.overhead,
            "encoding_cost": code.properties.encoding_cost,
            "decoding_cost": code.properties.decoding_cost,
            "total_cost": code.properties.encoding_cost + code.properties.decoding_cost
        }
        
        return metrics
    
    def compare_codes(self, codes: List, noise_profile) -> Dict[str, Dict]:
        """
        Compare multiple codes under given noise.
        
        Args:
            codes: List of error correction codes
            noise_profile: Noise profile
            
        Returns:
            Dictionary mapping code names to metrics
        """
        results = {}
        for code in codes:
            metrics = self.compute_metrics(code, noise_profile)
            results[code.name] = metrics
        
        return results
    
    def get_statistics(self, code_name: Optional[str] = None) -> Dict:
        """
        Get statistics for code usage.
        
        Args:
            code_name: Specific code name (if None, return all)
            
        Returns:
            Statistics dictionary
        """
        if code_name:
            stats = self.code_statistics.get(code_name, {})
            if stats.get("usage_count", 0) > 0:
                stats["average_error_rate"] = stats["total_error_rate"] / stats["usage_count"]
                stats["average_overhead"] = stats["total_overhead"] / stats["usage_count"]
            return stats
        else:
            all_stats = {}
            for name, stats in self.code_statistics.items():
                if stats.get("usage_count", 0) > 0:
                    stats["average_error_rate"] = stats["total_error_rate"] / stats["usage_count"]
                    stats["average_overhead"] = stats["total_overhead"] / stats["usage_count"]
                all_stats[name] = stats
            return all_stats
    
    def get_summary(self) -> Dict:
        """
        Get summary of all performance data.
        
        Returns:
            Summary dictionary
        """
        if not self.metrics_history:
            return {}
        
        error_rates = [m.logical_error_rate for m in self.metrics_history]
        physical_rates = [m.physical_error_rate for m in self.metrics_history]
        overheads = [m.resource_overhead for m in self.metrics_history]
        
        summary = {
            "total_measurements": len(self.metrics_history),
            "average_logical_error": np.mean(error_rates),
            "min_logical_error": np.min(error_rates),
            "max_logical_error": np.max(error_rates),
            "std_logical_error": np.std(error_rates),
            "average_physical_error": np.mean(physical_rates),
            "average_overhead": np.mean(overheads),
            "total_codes_used": len(self.code_statistics),
            "most_used_code": max(
                self.code_statistics.items(),
                key=lambda x: x[1]["usage_count"]
            )[0] if self.code_statistics else None
        }
        
        return summary
    
    def export_metrics(self, filename: str):
        """
        Export metrics to CSV file.
        
        Args:
            filename: Output CSV filename
        """
        import csv
        
        if not self.metrics_history:
            return
        
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'timestamp', 'logical_error_rate', 'physical_error_rate',
                'code_used', 'code_distance', 'resource_overhead',
                'encoding_cost', 'decoding_cost', 'syndrome_time'
            ])
            
            writer.writeheader()
            for metric in self.metrics_history:
                writer.writerow({
                    'timestamp': metric.timestamp,
                    'logical_error_rate': metric.logical_error_rate,
                    'physical_error_rate': metric.physical_error_rate,
                    'code_used': metric.code_used,
                    'code_distance': metric.code_distance,
                    'resource_overhead': metric.resource_overhead,
                    'encoding_cost': metric.encoding_cost,
                    'decoding_cost': metric.decoding_cost,
                    'syndrome_time': metric.syndrome_extraction_time
                })
    
    def reset(self):
        """Reset all accumulated data."""
        self.metrics_history = []
        self.code_statistics = defaultdict(lambda: {
            "usage_count": 0,
            "total_error_rate": 0,
            "min_error_rate": float('inf'),
            "max_error_rate": 0,
            "total_overhead": 0
        })


class ComparisonAnalyzer:
    """Analyzes comparison between adaptive and static error correction."""
    
    def __init__(self):
        """Initialize comparison analyzer."""
        self.results: Dict = {}
    
    def compare_approaches(
        self,
        adaptive_metrics: List[Dict],
        static_metrics_list: Dict[str, List[Dict]]
    ) -> Dict:
        """
        Compare adaptive approach with multiple static approaches.
        
        Args:
            adaptive_metrics: Metrics from adaptive approach
            static_metrics_list: Dict mapping code name to metrics list
            
        Returns:
            Comparison results
        """
        results = {}
        
        # Summarize adaptive
        adaptive_error_rates = [m["logical_error_rate"] for m in adaptive_metrics]
        results["adaptive"] = {
            "average_error": np.mean(adaptive_error_rates),
            "min_error": np.min(adaptive_error_rates),
            "max_error": np.max(adaptive_error_rates),
            "std_error": np.std(adaptive_error_rates),
            "overhead": np.mean([m.get("resource_overhead", 1) for m in adaptive_metrics])
        }
        
        # Summarize static approaches
        for code_name, metrics in static_metrics_list.items():
            error_rates = [m["logical_error_rate"] for m in metrics]
            results[f"static_{code_name}"] = {
                "average_error": np.mean(error_rates),
                "min_error": np.min(error_rates),
                "max_error": np.max(error_rates),
                "std_error": np.std(error_rates),
                "overhead": np.mean([m.get("resource_overhead", 1) for m in metrics])
            }
        
        # Compute improvements
        for approach, approach_metrics in results.items():
            if approach != "adaptive":
                improvement = (
                    (results["adaptive"]["average_error"] - approach_metrics["average_error"]) /
                    approach_metrics["average_error"]
                ) * 100 if approach_metrics["average_error"] != 0 else 0
                results[approach]["improvement_vs_adaptive"] = improvement
        
        self.results = results
        return results
    
    def get_summary(self) -> Dict:
        """Get summary of comparison."""
        return self.results

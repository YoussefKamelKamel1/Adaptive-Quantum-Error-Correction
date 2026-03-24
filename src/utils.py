"""
Utility Functions

Helper functions and utilities for Adaptive Quantum Error Correction system.
"""

import numpy as np
import yaml
from typing import Dict, Any, List, Optional
from pathlib import Path


def load_config(config_path: str) -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
    """
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    return config or {}


def save_config(config: Dict[str, Any], output_path: str):
    """
    Save configuration to YAML file.
    
    Args:
        config: Configuration dictionary
        output_path: Output file path
    """
    with open(output_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)


def create_output_directories(base_path: str) -> Dict[str, Path]:
    """
    Create standard output directory structure.
    
    Args:
        base_path: Base output directory path
        
    Returns:
        Dictionary mapping directory names to Path objects
    """
    base = Path(base_path)
    base.mkdir(parents=True, exist_ok=True)
    
    dirs = {
        "results": base / "results",
        "figures": base / "figures",
        "data": base / "data",
        "logs": base / "logs"
    }
    
    for dir_path in dirs.values():
        dir_path.mkdir(exist_ok=True)
    
    return dirs


def compute_error_rate_reduction(
    original_error: float,
    improved_error: float
) -> float:
    """
    Compute percentage reduction in error rate.
    
    Args:
        original_error: Original error rate
        improved_error: Improved error rate
        
    Returns:
        Percentage reduction
    """
    if original_error == 0:
        return 0
    
    reduction = ((original_error - improved_error) / original_error) * 100
    return max(reduction, 0)


def compute_resource_cost(
    num_physical_qubits: int,
    encoding_gates: int,
    decoding_gates: int,
    syndrome_measurement_time: float = 1.0
) -> float:
    """
    Compute total resource cost.
    
    Args:
        num_physical_qubits: Number of physical qubits
        encoding_gates: Number of encoding gates
        decoding_gates: Number of decoding gates
        syndrome_measurement_time: Time for syndrome measurement
        
    Returns:
        Total cost metric
    """
    qubit_cost = num_physical_qubits * 1.0
    gate_cost = (encoding_gates + decoding_gates) * 0.5
    time_cost = syndrome_measurement_time * 2.0
    
    total_cost = qubit_cost + gate_cost + time_cost
    return total_cost


def generate_noise_sweep(
    min_error: float,
    max_error: float,
    num_points: int
) -> np.ndarray:
    """
    Generate sweeping noise profile for testing.
    
    Args:
        min_error: Minimum error rate
        max_error: Maximum error rate
        num_points: Number of points in sweep
        
    Returns:
        Array of error rates
    """
    return np.linspace(min_error, max_error, num_points)


def compute_threshold_statistics(
    error_rates: List[float],
    thresholds: Dict[str, float]
) -> Dict[str, Dict]:
    """
    Compute statistics relative to code thresholds.
    
    Args:
        error_rates: List of error rates
        thresholds: Dictionary mapping code names to thresholds
        
    Returns:
        Statistics dictionary
    """
    stats = {}
    
    for code_name, threshold in thresholds.items():
        margins = [min(e / threshold, 10.0) for e in error_rates]  # Cap at 10
        
        stats[code_name] = {
            "average_margin": np.mean(margins),
            "min_margin": np.min(margins),
            "max_margin": np.max(margins),
            "times_below_threshold": sum(1 for m in margins if m < 1.0),
            "times_above_threshold": sum(1 for m in margins if m >= 1.0)
        }
    
    return stats


def flatten_nested_dict(nested_dict: Dict, parent_key: str = '', sep: str = '_') -> Dict:
    """
    Flatten nested dictionary.
    
    Args:
        nested_dict: Nested dictionary
        parent_key: Parent key prefix
        sep: Separator for keys
        
    Returns:
        Flattened dictionary
    """
    items = []
    
    for k, v in nested_dict.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        
        if isinstance(v, dict):
            items.extend(flatten_nested_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    
    return dict(items)


def normalize_metrics(
    metrics: Dict[str, float],
    reference_value: Optional[float] = None
) -> Dict[str, float]:
    """
    Normalize metrics to 0-1 range.
    
    Args:
        metrics: Metrics dictionary
        reference_value: Reference value for normalization
        
    Returns:
        Normalized metrics
    """
    normalized = {}
    
    if reference_value is None:
        max_value = max(metrics.values()) if metrics else 1.0
    else:
        max_value = reference_value
    
    for key, value in metrics.items():
        normalized[key] = min(value / max_value, 1.0) if max_value > 0 else 0
    
    return normalized


class ProgressTracker:
    """Track progress of long-running experiments."""
    
    def __init__(self, total_steps: int):
        """
        Initialize progress tracker.
        
        Args:
            total_steps: Total number of steps
        """
        self.total_steps = total_steps
        self.current_step = 0
        self.start_time = None
    
    def start(self):
        """Start tracking."""
        import time
        self.start_time = time.time()
        self.current_step = 0
    
    def update(self, steps: int = 1):
        """Update progress."""
        self.current_step += steps
    
    def get_progress(self) -> float:
        """Get progress as percentage."""
        if self.total_steps == 0:
            return 0.0
        return (self.current_step / self.total_steps) * 100
    
    def get_eta(self) -> Optional[float]:
        """Get estimated time to completion in seconds."""
        if self.start_time is None or self.current_step == 0:
            return None
        
        import time
        elapsed = time.time() - self.start_time
        if self.current_step == 0:
            return None
        
        rate = self.current_step / elapsed
        remaining = self.total_steps - self.current_step
        
        return remaining / rate if rate > 0 else None
    
    def print_progress(self):
        """Print progress bar."""
        progress = self.get_progress()
        eta = self.get_eta()
        
        bar_length = 40
        filled = int(bar_length * progress / 100)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        eta_str = f" ETA: {eta:.1f}s" if eta is not None else ""
        print(f"\r[{bar}] {progress:.1f}% ({self.current_step}/{self.total_steps}){eta_str}", end='')


class ExperimentLogger:
    """Logs experiment execution details."""
    
    def __init__(self, log_file: str):
        """
        Initialize logger.
        
        Args:
            log_file: Path to log file
        """
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        self.entries: List[str] = []
    
    def log(self, message: str, level: str = "INFO"):
        """
        Log a message.
        
        Args:
            message: Message to log
            level: Log level (INFO, WARNING, ERROR)
        """
        from datetime import datetime
        
        timestamp = datetime.now().isoformat()
        entry = f"[{timestamp}] [{level}] {message}"
        self.entries.append(entry)
        print(entry)
    
    def save(self):
        """Save logs to file."""
        with open(self.log_file, 'w') as f:
            f.write('\n'.join(self.entries))
    
    def log_config(self, config: Dict):
        """Log configuration."""
        self.log("Configuration:")
        for key, value in config.items():
            self.log(f"  {key}: {value}")
    
    def log_results(self, results: Dict):
        """Log results."""
        self.log("Results:")
        for key, value in results.items():
            if isinstance(value, float):
                self.log(f"  {key}: {value:.6f}")
            else:
                self.log(f"  {key}: {value}")

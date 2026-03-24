"""
Noise Simulator Module

Implements various quantum channel noise models for simulating realistic
quantum computing environments with changing noise characteristics.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class NoiseProfile:
    """Represents noise characteristics of a quantum channel."""
    error_rate: float
    noise_type: str
    parameters: Dict[str, float]
    timestamp: int


class NoiseSimulator:
    """
    Simulates quantum channel noise with various models.
    
    Supports:
    - Depolarizing noise
    - Amplitude damping
    - Thermal noise
    - Time-varying noise
    """
    
    def __init__(
        self,
        noise_type: str = "depolarizing",
        base_error_rate: float = 0.01,
        seed: Optional[int] = None
    ):
        """
        Initialize noise simulator.
        
        Args:
            noise_type: Type of noise model
            base_error_rate: Base error rate for noise model
            seed: Random seed for reproducibility
        """
        self.noise_type = noise_type
        self.base_error_rate = base_error_rate
        self.current_step = 0
        
        if seed is not None:
            np.random.seed(seed)
    
    def get_current_noise(self) -> NoiseProfile:
        """
        Get current noise profile.
        
        Returns:
            NoiseProfile: Current noise characteristics
        """
        parameters = self._get_noise_parameters()
        
        profile = NoiseProfile(
            error_rate=self.base_error_rate,
            noise_type=self.noise_type,
            parameters=parameters,
            timestamp=self.current_step
        )
        
        self.current_step += 1
        return profile
    
    def _get_noise_parameters(self) -> Dict[str, float]:
        """Get parameters for the current noise model."""
        if self.noise_type == "depolarizing":
            return {
                "depolarizing_rate": self.base_error_rate * np.random.uniform(0.8, 1.2)
            }
        elif self.noise_type == "amplitude_damping":
            return {
                "gamma": self.base_error_rate * np.random.uniform(0.9, 1.1)
            }
        elif self.noise_type == "thermal":
            return {
                "temperature": 1 + self.base_error_rate * 10,
                "excitation_rate": self.base_error_rate
            }
        else:
            return {"error_rate": self.base_error_rate}
    
    def simulate_step(self, num_qubits: int) -> np.ndarray:
        """
        Simulate one step of quantum evolution with noise.
        
        Args:
            num_qubits: Number of qubits
            
        Returns:
            Error matrix for this step
        """
        errors = np.zeros((num_qubits, num_qubits))
        noise_profile = self.get_current_noise()
        
        for i in range(num_qubits):
            if np.random.rand() < noise_profile.error_rate:
                errors[i, i] = 1
        
        return errors


class VariableNoiseSimulator:
    """
    Simulates time-varying quantum noise.
    
    Noise characteristics change over time following various patterns
    to test adaptive error correction effectiveness.
    """
    
    def __init__(
        self,
        base_error_rate: float = 0.01,
        variation_pattern: str = "periodic",
        variation_amplitude: float = 0.5,
        seed: Optional[int] = None
    ):
        """
        Initialize variable noise simulator.
        
        Args:
            base_error_rate: Base error rate
            variation_pattern: Pattern of variation ('periodic', 'random', 'step')
            variation_amplitude: Amplitude of variation (0-1)
            seed: Random seed
        """
        self.base_error_rate = base_error_rate
        self.variation_pattern = variation_pattern
        self.variation_amplitude = variation_amplitude
        self.current_step = 0
        
        if seed is not None:
            np.random.seed(seed)
    
    def get_error_rate(self) -> float:
        """
        Get error rate for current time step.
        
        Returns:
            float: Current error rate
        """
        if self.variation_pattern == "periodic":
            # Sinusoidal variation
            variation = np.sin(2 * np.pi * self.current_step / 100)
            error_rate = self.base_error_rate * (
                1 + self.variation_amplitude * variation
            )
        elif self.variation_pattern == "random":
            # Random walk variation
            variation = np.random.uniform(-1, 1)
            error_rate = self.base_error_rate * (
                1 + self.variation_amplitude * variation
            )
        elif self.variation_pattern == "step":
            # Step function - changes every N steps
            step_number = self.current_step // 50
            if step_number % 2 == 0:
                error_rate = self.base_error_rate * (1 - self.variation_amplitude)
            else:
                error_rate = self.base_error_rate * (1 + self.variation_amplitude)
        else:
            error_rate = self.base_error_rate
        
        self.current_step += 1
        
        # Clamp error rate between 0 and 1
        return np.clip(error_rate, 0, 1)
    
    def get_noise_profile(self) -> NoiseProfile:
        """Get current complete noise profile."""
        return NoiseProfile(
            error_rate=self.get_error_rate(),
            noise_type="variable",
            parameters={"pattern": self.variation_pattern},
            timestamp=self.current_step - 1
        )


def create_noise_simulator(config: Dict) -> NoiseSimulator:
    """
    Factory function to create noise simulator from configuration.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        NoiseSimulator: Configured simulator instance
    """
    noise_type = config.get("noise_type", "depolarizing")
    error_rate = config.get("error_rate", 0.01)
    
    return NoiseSimulator(
        noise_type=noise_type,
        base_error_rate=error_rate,
        seed=config.get("seed")
    )

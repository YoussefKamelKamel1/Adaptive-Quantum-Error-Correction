"""
Unit tests for Noise Simulator Module
"""

import pytest
import numpy as np
from src.noise_simulator import (
    NoiseSimulator,
    VariableNoiseSimulator,
    NoiseProfile,
    create_noise_simulator
)


class TestNoiseProfile:
    """Test NoiseProfile dataclass."""
    
    def test_noise_profile_creation(self):
        """Test creating a noise profile."""
        profile = NoiseProfile(
            error_rate=0.01,
            noise_type="depolarizing",
            parameters={"rate": 0.01},
            timestamp=0
        )
        
        assert profile.error_rate == 0.01
        assert profile.noise_type == "depolarizing"
        assert profile.timestamp == 0


class TestNoiseSimulator:
    """Test NoiseSimulator class."""
    
    def test_initialization(self):
        """Test simulator initialization."""
        sim = NoiseSimulator(noise_type="depolarizing", base_error_rate=0.05, seed=42)
        
        assert sim.noise_type == "depolarizing"
        assert sim.base_error_rate == 0.05
        assert sim.current_step == 0
    
    def test_get_noise_profile(self):
        """Test getting noise profile."""
        sim = NoiseSimulator(seed=42)
        profile = sim.get_current_noise()
        
        assert isinstance(profile, NoiseProfile)
        assert profile.error_rate >= 0
        assert profile.timestamp == 0
    
    def test_noise_type_parameters(self):
        """Test different noise type parameters."""
        for noise_type in ["depolarizing", "amplitude_damping", "thermal"]:
            sim = NoiseSimulator(noise_type=noise_type)
            profile = sim.get_current_noise()
            
            assert profile.noise_type == noise_type
            assert len(profile.parameters) > 0
    
    def test_simulate_step(self):
        """Test single simulation step."""
        sim = NoiseSimulator(base_error_rate=0.1, seed=42)
        errors = sim.simulate_step(num_qubits=5)
        
        assert errors.shape == (5, 5)
        assert np.all((errors == 0) | (errors == 1))


class TestVariableNoiseSimulator:
    """Test VariableNoiseSimulator class."""
    
    def test_initialization(self):
        """Test variable simulator initialization."""
        sim = VariableNoiseSimulator(
            base_error_rate=0.01,
            variation_pattern="periodic",
            variation_amplitude=0.5,
            seed=42
        )
        
        assert sim.base_error_rate == 0.01
        assert sim.variation_pattern == "periodic"
        assert sim.current_step == 0
    
    def test_periodic_variation(self):
        """Test periodic noise variation."""
        sim = VariableNoiseSimulator(
            base_error_rate=0.01,
            variation_pattern="periodic",
            variation_amplitude=0.3,
            seed=42
        )
        
        # Collect error rates
        error_rates = []
        for _ in range(100):
            rate = sim.get_error_rate()
            error_rates.append(rate)
        
        # Check variation exists
        assert len(set(error_rates)) > 1  # Not all identical
        assert all(0 <= r <= 1 for r in error_rates)
    
    def test_random_variation(self):
        """Test random noise variation."""
        sim = VariableNoiseSimulator(
            base_error_rate=0.01,
            variation_pattern="random",
            seed=42
        )
        
        rates = [sim.get_error_rate() for _ in range(50)]
        assert all(0 <= r <= 1 for r in rates)
    
    def test_step_variation(self):
        """Test step function noise variation."""
        sim = VariableNoiseSimulator(
            base_error_rate=0.01,
            variation_pattern="step",
            variation_amplitude=0.5,
            seed=42
        )
        
        rates = [sim.get_error_rate() for _ in range(100)]
        assert all(0 <= r <= 1 for r in rates)


class TestCreateNoiseSimulator:
    """Test factory function."""
    
    def test_factory_creation(self):
        """Test creating simulator via factory."""
        config = {
            "noise_type": "depolarizing",
            "error_rate": 0.02,
            "seed": 42
        }
        
        sim = create_noise_simulator(config)
        
        assert isinstance(sim, NoiseSimulator)
        assert sim.base_error_rate == 0.02


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

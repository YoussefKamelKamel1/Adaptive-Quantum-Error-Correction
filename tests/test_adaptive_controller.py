"""
Unit tests for Adaptive Controller Module
"""

import pytest
import numpy as np
from src.adaptive_controller import (
    AdaptiveController,
    ControlStrategy,
    ControlDecision,
    AdaptiveControlManager
)
from src.noise_simulator import NoiseProfile


class TestControlDecision:
    """Test ControlDecision dataclass."""
    
    def test_decision_creation(self):
        """Test creating a control decision."""
        decision = ControlDecision(
            selected_code="Surface Code",
            distance=5,
            confidence=0.95,
            timestamp=0,
            reasoning="Test"
        )
        
        assert decision.selected_code == "Surface Code"
        assert decision.distance == 5
        assert decision.confidence == 0.95


class TestAdaptiveController:
    """Test AdaptiveController class."""
    
    def test_initialization(self):
        """Test controller initialization."""
        controller = AdaptiveController(
            available_codes=["surface", "stabilizer"],
            strategy=ControlStrategy.REACTIVE,
            max_distance=7
        )
        
        assert controller.available_codes == ["surface", "stabilizer"]
        assert controller.strategy == ControlStrategy.REACTIVE
        assert controller.current_step == 0
    
    def test_select_code_reactive(self):
        """Test reactive code selection."""
        controller = AdaptiveController(strategy=ControlStrategy.REACTIVE)
        
        noise_profile = NoiseProfile(
            error_rate=0.01,
            noise_type="depolarizing",
            parameters={},
            timestamp=0
        )
        
        decision = controller.select_code(noise_profile)
        
        assert isinstance(decision, ControlDecision)
        assert decision.selected_code is not None
        assert decision.confidence > 0
        assert decision.timestamp == 0
    
    def test_select_code_predictive(self):
        """Test predictive code selection."""
        controller = AdaptiveController(strategy=ControlStrategy.PREDICTIVE)
        
        # Run multiple steps to build history
        for i in range(10):
            noise_profile = NoiseProfile(
                error_rate=0.01 + 0.001 * i,
                noise_type="depolarizing",
                parameters={},
                timestamp=i
            )
            decision = controller.select_code(noise_profile)
            assert isinstance(decision, ControlDecision)
    
    def test_should_reevaluate(self):
        """Test reevaluation check."""
        controller = AdaptiveController(reeval_interval=10)
        
        # Create noise profiles
        for i in range(15):
            noise_profile = NoiseProfile(
                error_rate=0.01,
                noise_type="depolarizing",
                parameters={},
                timestamp=i
            )
            controller.select_code(noise_profile)
        
        # Should reevaluate after 10 steps
        assert controller.should_reevaluate()
    
    def test_history_tracking(self):
        """Test that decisions are tracked."""
        controller = AdaptiveController()
        
        for i in range(5):
            noise_profile = NoiseProfile(
                error_rate=0.01,
                noise_type="depolarizing",
                parameters={},
                timestamp=i
            )
            controller.select_code(noise_profile)
        
        assert len(controller.history) == 5
        assert len(controller.noise_history) == 5
    
    def test_performance_metrics(self):
        """Test getting performance metrics."""
        controller = AdaptiveController()
        
        for i in range(50):
            noise_profile = NoiseProfile(
                error_rate=0.01,
                noise_type="depolarizing",
                parameters={},
                timestamp=i
            )
            controller.select_code(noise_profile)
        
        metrics = controller.get_performance_metrics()
        
        assert "total_decisions" in metrics
        assert "code_switches" in metrics
        assert "average_confidence" in metrics
        assert metrics["total_decisions"] == 50
    
    def test_reset(self):
        """Test controller reset."""
        controller = AdaptiveController()
        
        # Add some data
        for i in range(10):
            noise_profile = NoiseProfile(
                error_rate=0.01,
                noise_type="depolarizing",
                parameters={},
                timestamp=i
            )
            controller.select_code(noise_profile)
        
        assert len(controller.history) > 0
        
        # Reset
        controller.reset()
        
        assert controller.current_step == 0
        assert len(controller.history) == 0
        assert len(controller.noise_history) == 0


class TestAdaptiveControlManager:
    """Test AdaptiveControlManager class."""
    
    def test_create_controller(self):
        """Test creating controllers."""
        manager = AdaptiveControlManager()
        
        ctrl1 = manager.create_controller("test1")
        ctrl2 = manager.create_controller("test2")
        
        assert manager.get_controller("test1") is ctrl1
        assert manager.get_controller("test2") is ctrl2
    
    def test_get_all_controllers(self):
        """Test getting all controllers."""
        manager = AdaptiveControlManager()
        
        manager.create_controller("ctrl1")
        manager.create_controller("ctrl2")
        manager.create_controller("ctrl3")
        
        all_ctrls = manager.get_all_controllers()
        assert len(all_ctrls) == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

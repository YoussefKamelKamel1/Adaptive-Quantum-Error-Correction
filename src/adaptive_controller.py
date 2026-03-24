"""
Adaptive Controller Module

Implements the adaptive strategy selection engine that chooses and switches
between error correction codes based on current and predicted noise conditions.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from .noise_simulator import NoiseProfile
from .error_codes import QuantumErrorCorrectionCode, CodeLibrary


class ControlStrategy(Enum):
    """Enumeration of adaptive control strategies."""
    REACTIVE = "reactive"  # Select code based on current noise only
    PREDICTIVE = "predictive"  # Predict future noise and select proactively
    HYBRID = "hybrid"  # Combination of reactive and predictive


@dataclass
class ControlDecision:
    """Represents a control decision made by the adaptive controller."""
    selected_code: str
    distance: int
    confidence: float
    timestamp: int
    reasoning: str = ""
    predicted_error_rate: Optional[float] = None
    alternatives: Dict[str, float] = field(default_factory=dict)


class AdaptiveController:
    """
    Adaptive error correction controller.
    
    Monitors noise conditions and selects optimal error correction codes
    to minimize logical error rates while managing resource overhead.
    """
    
    def __init__(
        self,
        available_codes: List[str] = None,
        strategy: ControlStrategy = ControlStrategy.REACTIVE,
        max_distance: int = 7,
        reeval_interval: int = 100,
        lookahead_window: int = 50
    ):
        """
        Initialize adaptive controller.
        
        Args:
            available_codes: List of available code types to use
            strategy: Control strategy to employ
            max_distance: Maximum code distance to consider
            reeval_interval: Steps between strategy reevaluation
            lookahead_window: Future window for predictive analysis
        """
        if available_codes is None:
            available_codes = ["surface", "stabilizer", "rotated_surface"]
        
        self.available_codes = available_codes
        self.strategy = strategy
        self.max_distance = max_distance
        self.reeval_interval = reeval_interval
        self.lookahead_window = lookahead_window
        
        self.current_step = 0
        self.current_code = None
        self.history: List[ControlDecision] = []
        self.noise_history: List[float] = []
    
    def select_code(
        self,
        noise_profile: NoiseProfile,
        current_distance: int = 5
    ) -> ControlDecision:
        """
        Select optimal error correction code for current conditions.
        
        Args:
            noise_profile: Current noise characteristics
            current_distance: Current codeword distance
            
        Returns:
            Control decision with selected code and parameters
        """
        self.noise_history.append(noise_profile.error_rate)
        
        if self.strategy == ControlStrategy.REACTIVE:
            decision = self._reactive_selection(noise_profile, current_distance)
        elif self.strategy == ControlStrategy.PREDICTIVE:
            decision = self._predictive_selection(noise_profile, current_distance)
        else:  # HYBRID
            decision = self._hybrid_selection(noise_profile, current_distance)
        
        decision.timestamp = self.current_step
        self.history.append(decision)
        self.current_code = decision.selected_code
        self.current_step += 1
        
        return decision
    
    def _reactive_selection(
        self,
        noise_profile: NoiseProfile,
        current_distance: int
    ) -> ControlDecision:
        """
        Reactive selection: choose code based on current noise only.
        
        Args:
            noise_profile: Current noise characteristics
            current_distance: Current distance
            
        Returns:
            Control decision
        """
        best_code, best_error = CodeLibrary.get_best_code(
            noise_profile.error_rate,
            self.available_codes,
            current_distance
        )
        
        # Evaluate alternative distances
        alternatives = {}
        for distance in range(1, self.max_distance + 1):
            for code_type in self.available_codes:
                code = CodeLibrary.create_code(code_type, distance)
                error_rate = code.estimate_logical_error_rate(noise_profile.error_rate)
                alternatives[f"{code_type}_{distance}"] = error_rate
        
        return ControlDecision(
            selected_code=best_code.name,
            distance=current_distance,
            confidence=1.0 - min(best_error, 0.5),
            timestamp=self.current_step,
            reasoning=f"Reactive selection: low error rate for current noise",
            predicted_error_rate=best_error,
            alternatives=alternatives
        )
    
    def _predictive_selection(
        self,
        noise_profile: NoiseProfile,
        current_distance: int
    ) -> ControlDecision:
        """
        Predictive selection: predict future noise and select proactively.
        
        Args:
            noise_profile: Current noise characteristics
            current_distance: Current distance
            
        Returns:
            Control decision
        """
        # Predict future noise rate
        predicted_error_rate = self._predict_future_noise()
        
        # Select code for predicted condition
        best_code, best_error = CodeLibrary.get_best_code(
            predicted_error_rate,
            self.available_codes,
            current_distance
        )
        
        confidence = 1.0 - abs(predicted_error_rate - noise_profile.error_rate)
        
        return ControlDecision(
            selected_code=best_code.name,
            distance=current_distance,
            confidence=np.clip(confidence, 0, 1),
            timestamp=self.current_step,
            reasoning=f"Predictive: preparing for predicted error rate {predicted_error_rate:.4f}",
            predicted_error_rate=predicted_error_rate
        )
    
    def _hybrid_selection(
        self,
        noise_profile: NoiseProfile,
        current_distance: int
    ) -> ControlDecision:
        """
        Hybrid selection: combine reactive and predictive strategies.
        
        Args:
            noise_profile: Current noise characteristics
            current_distance: Current distance
            
        Returns:
            Control decision
        """
        # Get both reactive and predictive recommendations
        reactive_code, reactive_error = CodeLibrary.get_best_code(
            noise_profile.error_rate,
            self.available_codes,
            current_distance
        )
        
        predicted_error_rate = self._predict_future_noise()
        predictive_code, predictive_error = CodeLibrary.get_best_code(
            predicted_error_rate,
            self.available_codes,
            current_distance
        )
        
        # Average the two approaches
        if reactive_error < predictive_error:
            decision_code = reactive_code
            decision_error = reactive_error
            reasoning = "Hybrid: favoring reactive (low current error)"
        else:
            decision_code = predictive_code
            decision_error = predictive_error
            reasoning = "Hybrid: favoring predictive (anticipated change)"
        
        return ControlDecision(
            selected_code=decision_code.name,
            distance=current_distance,
            confidence=1.0 - min(decision_error, 0.5),
            timestamp=self.current_step,
            reasoning=reasoning,
            predicted_error_rate=predicted_error_rate
        )
    
    def _predict_future_noise(self) -> float:
        """
        Predict future noise rate based on history.
        
        Returns:
            Predicted error rate for lookahead_window
        """
        if len(self.noise_history) < 2:
            return self.noise_history[-1] if self.noise_history else 0.01
        
        # Simple trend-based prediction
        recent_history = self.noise_history[-self.lookahead_window:]
        
        if len(recent_history) < 2:
            return recent_history[-1]
        
        # Linear extrapolation
        x = np.arange(len(recent_history))
        y = np.array(recent_history)
        
        try:
            coeffs = np.polyfit(x, y, 1)
            # Predict next value
            next_value = coeffs[0] * len(recent_history) + coeffs[1]
            return np.clip(next_value, 0.001, 0.1)
        except:
            return np.mean(recent_history)
    
    def should_reevaluate(self) -> bool:
        """Check if it's time to reevaluate strategy."""
        return self.current_step % self.reeval_interval == 0
    
    def get_performance_metrics(self) -> Dict:
        """
        Get performance metrics of adaptive control.
        
        Returns:
            Dictionary with performance metrics
        """
        if not self.history:
            return {}
        
        code_switches = 0
        if len(self.history) > 1:
            for i in range(1, len(self.history)):
                if self.history[i].selected_code != self.history[i-1].selected_code:
                    code_switches += 1
        
        average_confidence = np.mean([d.confidence for d in self.history])
        average_error_rate = np.mean([
            d.predicted_error_rate or 0.01 for d in self.history
        ])
        
        return {
            "total_decisions": len(self.history),
            "code_switches": code_switches,
            "average_confidence": average_confidence,
            "average_predicted_error": average_error_rate,
            "current_code": self.current_code
        }
    
    def reset(self):
        """Reset controller state."""
        self.current_step = 0
        self.history = []
        self.noise_history = []
        self.current_code = None


class AdaptiveControlManager:
    """
    Manages multiple adaptive controllers for different scenarios.
    """
    
    def __init__(self):
        """Initialize manager."""
        self.controllers: Dict[str, AdaptiveController] = {}
    
    def create_controller(
        self,
        name: str,
        available_codes: List[str] = None,
        strategy: ControlStrategy = ControlStrategy.REACTIVE,
        **kwargs
    ) -> AdaptiveController:
        """
        Create a new adaptive controller.
        
        Args:
            name: Controller identifier
            available_codes: Available codes for this controller
            strategy: Control strategy
            **kwargs: Additional arguments for controller
            
        Returns:
            Created AdaptiveController
        """
        controller = AdaptiveController(
            available_codes=available_codes,
            strategy=strategy,
            **kwargs
        )
        self.controllers[name] = controller
        return controller
    
    def get_controller(self, name: str) -> Optional[AdaptiveController]:
        """Get controller by name."""
        return self.controllers.get(name)
    
    def get_all_controllers(self) -> Dict[str, AdaptiveController]:
        """Get all managed controllers."""
        return self.controllers.copy()

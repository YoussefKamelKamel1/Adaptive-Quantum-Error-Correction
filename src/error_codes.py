"""
Error Correction Codes Module

Implements various quantum error correction codes and their properties.
Supports comparison and selection of optimal codes for given noise conditions.
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from abc import ABC, abstractmethod


@dataclass
class CodeProperties:
    """Properties of an error correction code."""
    name: str
    distance: int
    logical_qubits: int
    physical_qubits: int
    threshold: float  # Error correction threshold
    overhead: float  # Resource overhead
    encoding_cost: int  # Gates needed for encoding
    decoding_cost: int  # Gates needed for decoding


class QuantumErrorCorrectionCode(ABC):
    """Abstract base class for quantum error correction codes."""
    
    def __init__(self, distance: int):
        """
        Initialize error correction code.
        
        Args:
            distance: Code distance (capability to correct t-qubit errors where t = floor((d-1)/2))
        """
        self.distance = distance
        self.properties = self._compute_properties()
    
    @abstractmethod
    def _compute_properties(self) -> CodeProperties:
        """Compute and return code properties."""
        pass
    
    @abstractmethod
    def encode(self, logical_state: np.ndarray) -> np.ndarray:
        """
        Encode logical state into physical qubits.
        
        Args:
            logical_state: Logical qubit state
            
        Returns:
            Physical qubit state (encoded)
        """
        pass
    
    @abstractmethod
    def decode(self, physical_state: np.ndarray, syndrome: np.ndarray) -> np.ndarray:
        """
        Decode physical state using syndrome measurements.
        
        Args:
            physical_state: Physical qubit state
            syndrome: Measured syndrome
            
        Returns:
            Recovered logical state
        """
        pass
    
    @abstractmethod
    def estimate_logical_error_rate(self, physical_error_rate: float) -> float:
        """
        Estimate logical error rate given physical error rates.
        
        Args:
            physical_error_rate: Error rate of physical qubits
            
        Returns:
            Estimated logical error rate
        """
        pass
    
    @property
    def name(self) -> str:
        """Return code name."""
        return self.properties.name
    
    @property
    def overhead(self) -> float:
        """Return resource overhead ratio."""
        return self.properties.overhead


class SurfaceCode(QuantumErrorCorrectionCode):
    """
    Surface Code implementation.
    
    The surface code is one of the most promising topological error correction codes,
    with relatively high error thresholds (~1%) and naturally adapted to 2D connectivity.
    """
    
    def _compute_properties(self) -> CodeProperties:
        """Compute surface code properties."""
        # https://arxiv.org/abs/1110.5133
        logical_qubits = 1
        physical_qubits = 2 * self.distance ** 2 - 1
        threshold = 0.011
        overhead = physical_qubits / logical_qubits
        
        return CodeProperties(
            name="Surface Code",
            distance=self.distance,
            logical_qubits=logical_qubits,
            physical_qubits=physical_qubits,
            threshold=threshold,
            overhead=overhead,
            encoding_cost=physical_qubits * 10,
            decoding_cost=physical_qubits * 15
        )
    
    def encode(self, logical_state: np.ndarray) -> np.ndarray:
        """Surface code encoding approximation."""
        physical_qubits = self.properties.physical_qubits
        encoded = np.zeros(physical_qubits, dtype=complex)
        encoded[0] = logical_state[0]
        return encoded
    
    def decode(self, physical_state: np.ndarray, syndrome: np.ndarray) -> np.ndarray:
        """Surface code decoding approximation."""
        logical_state = np.array([physical_state[0]], dtype=complex)
        return logical_state
    
    def estimate_logical_error_rate(self, physical_error_rate: float) -> float:
        """
        Estimate logical error rate for surface code.
        
        Based on: Fowler et al., "Surface codes: Towards practical large-scale quantum computation"
        """
        if physical_error_rate >= self.properties.threshold:
            return 1.0
        
        scaling_factor = 0.3  # Empirical scaling
        threshold = self.properties.threshold
        
        # Sub-threshold logical error rate
        logical_error = scaling_factor * (physical_error_rate / threshold) ** ((self.distance + 1) / 2)
        
        return min(logical_error, 1.0)


class StabilizerCode(QuantumErrorCorrectionCode):
    """
    Stabilizer Code implementation (Categorical Codes).
    
    General stabilizer codes based on sparse parity check matrices.
    Good for understanding code properties and flexibility.
    """
    
    def _compute_properties(self) -> CodeProperties:
        """Compute stabilizer code properties."""
        logical_qubits = 1
        physical_qubits = self.distance ** 2
        threshold = 0.008
        overhead = physical_qubits / logical_qubits
        
        return CodeProperties(
            name="Stabilizer Code",
            distance=self.distance,
            logical_qubits=logical_qubits,
            physical_qubits=physical_qubits,
            threshold=threshold,
            overhead=overhead,
            encoding_cost=physical_qubits * 8,
            decoding_cost=physical_qubits * 12
        )
    
    def encode(self, logical_state: np.ndarray) -> np.ndarray:
        """Stabilizer code encoding approximation."""
        physical_qubits = self.properties.physical_qubits
        encoded = np.zeros(physical_qubits, dtype=complex)
        encoded[0] = logical_state[0]
        return encoded
    
    def decode(self, physical_state: np.ndarray, syndrome: np.ndarray) -> np.ndarray:
        """Stabilizer code decoding approximation."""
        logical_state = np.array([physical_state[0]], dtype=complex)
        return logical_state
    
    def estimate_logical_error_rate(self, physical_error_rate: float) -> float:
        """Estimate logical error rate for stabilizer code."""
        if physical_error_rate >= self.properties.threshold:
            return 1.0
        
        scaling_factor = 0.25
        threshold = self.properties.threshold
        
        logical_error = scaling_factor * (physical_error_rate / threshold) ** ((self.distance + 1) / 2)
        
        return min(logical_error, 1.0)


class RotatedSurfaceCode(QuantumErrorCorrectionCode):
    """
    Rotated Surface Code.
    
    Rotated variant of surface code with improved connectivity properties.
    Requires fewer physical qubits while maintaining good performance.
    """
    
    def _compute_properties(self) -> CodeProperties:
        """Compute rotated surface code properties."""
        logical_qubits = 1
        physical_qubits = self.distance ** 2
        threshold = 0.0095
        overhead = physical_qubits / logical_qubits
        
        return CodeProperties(
            name="Rotated Surface Code",
            distance=self.distance,
            logical_qubits=logical_qubits,
            physical_qubits=physical_qubits,
            threshold=threshold,
            overhead=overhead,
            encoding_cost=physical_qubits * 9,
            decoding_cost=physical_qubits * 14
        )
    
    def encode(self, logical_state: np.ndarray) -> np.ndarray:
        """Rotated surface code encoding approximation."""
        physical_qubits = self.properties.physical_qubits
        encoded = np.zeros(physical_qubits, dtype=complex)
        encoded[0] = logical_state[0]
        return encoded
    
    def decode(self, physical_state: np.ndarray, syndrome: np.ndarray) -> np.ndarray:
        """Rotated surface code decoding approximation."""
        logical_state = np.array([physical_state[0]], dtype=complex)
        return logical_state
    
    def estimate_logical_error_rate(self, physical_error_rate: float) -> float:
        """Estimate logical error rate for rotated surface code."""
        if physical_error_rate >= self.properties.threshold:
            return 1.0
        
        scaling_factor = 0.28
        threshold = self.properties.threshold
        
        logical_error = scaling_factor * (physical_error_rate / threshold) ** ((self.distance + 1) / 2)
        
        return min(logical_error, 1.0)


class CodeLibrary:
    """
    Library of available error correction codes.
    
    Manages creation, comparison, and selection of codes.
    """
    
    AVAILABLE_CODES = {
        "surface": SurfaceCode,
        "stabilizer": StabilizerCode,
        "rotated_surface": RotatedSurfaceCode,
    }
    
    @staticmethod
    def create_code(code_type: str, distance: int) -> QuantumErrorCorrectionCode:
        """
        Create error correction code instance.
        
        Args:
            code_type: Type of code
            distance: Code distance
            
        Returns:
            Initialized error correction code
            
        Raises:
            ValueError: If code type not supported
        """
        if code_type not in CodeLibrary.AVAILABLE_CODES:
            raise ValueError(f"Unknown code type: {code_type}")
        
        code_class = CodeLibrary.AVAILABLE_CODES[code_type]
        return code_class(distance)
    
    @staticmethod
    def get_best_code(
        physical_error_rate: float,
        available_types: List[str] = None,
        distance: int = 5
    ) -> Tuple[QuantumErrorCorrectionCode, float]:
        """
        Select best error correction code for given error rate.
        
        Args:
            physical_error_rate: Current physical error rate
            available_types: List of available code types
            distance: Code distance to use
            
        Returns:
            Tuple of (selected_code, logical_error_rate)
        """
        if available_types is None:
            available_types = list(CodeLibrary.AVAILABLE_CODES.keys())
        
        best_code = None
        best_error_rate = float('inf')
        
        for code_type in available_types:
            code = CodeLibrary.create_code(code_type, distance)
            logical_error = code.estimate_logical_error_rate(physical_error_rate)
            
            if logical_error < best_error_rate:
                best_error_rate = logical_error
                best_code = code
        
        return best_code, best_error_rate
    
    @staticmethod
    def compare_codes(
        physical_error_rate: float,
        available_types: List[str] = None,
        distance: int = 5
    ) -> Dict[str, float]:
        """
        Compare all available codes for given error rate.
        
        Args:
            physical_error_rate: Current physical error rate
            available_types: List of available code types
            distance: Code distance
            
        Returns:
            Dictionary mapping code name to logical error rate
        """
        if available_types is None:
            available_types = list(CodeLibrary.AVAILABLE_CODES.keys())
        
        results = {}
        
        for code_type in available_types:
            code = CodeLibrary.create_code(code_type, distance)
            logical_error = code.estimate_logical_error_rate(physical_error_rate)
            results[code.name] = logical_error
        
        return results

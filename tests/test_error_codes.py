"""
Unit tests for Error Codes Module
"""

import pytest
import numpy as np
from src.error_codes import (
    SurfaceCode,
    StabilizerCode,
    RotatedSurfaceCode,
    CodeLibrary,
    CodeProperties
)


class TestSurfaceCode:
    """Test Surface Code implementation."""
    
    def test_initialization(self):
        """Test surface code initialization."""
        code = SurfaceCode(distance=5)
        
        assert code.distance == 5
        assert code.name == "Surface Code"
    
    def test_properties(self):
        """Test code properties computation."""
        code = SurfaceCode(distance=5)
        props = code.properties
        
        assert isinstance(props, CodeProperties)
        assert props.distance == 5
        assert props.logical_qubits == 1
        assert props.physical_qubits ==49  # 2*5^2 - 1
        assert props.threshold > 0
    
    def test_logical_error_estimation(self):
        """Test logical error rate estimation."""
        code = SurfaceCode(distance=5)
        
        # Below threshold
        low_error = code.estimate_logical_error_rate(0.005)
        assert 0 <= low_error <= 1
        
        # At threshold
        threshold_error = code.estimate_logical_error_rate(code.properties.threshold)
        assert 0 <= threshold_error <= 1
        
        # Above threshold
        high_error = code.estimate_logical_error_rate(0.05)
        assert 0 <= high_error <= 1


class TestStabilizerCode:
    """Test Stabilizer Code implementation."""
    
    def test_initialization(self):
        """Test stabilizer code initialization."""
        code = StabilizerCode(distance=5)
        
        assert code.distance == 5
        assert code.name == "Stabilizer Code"
    
    def test_properties(self):
        """Test stabilizer code properties."""
        code = StabilizerCode(distance=5)
        props = code.properties
        
        assert props.physical_qubits == 25  # d^2
        assert props.threshold > 0


class TestRotatedSurfaceCode:
    """Test Rotated Surface Code implementation."""
    
    def test_initialization(self):
        """Test rotated surface code initialization."""
        code = RotatedSurfaceCode(distance=5)
        
        assert code.distance == 5
        assert code.name == "Rotated Surface Code"


class TestCodeLibrary:
    """Test CodeLibrary class."""
    
    def test_create_code(self):
        """Test creating codes from library."""
        for code_type in ["surface", "stabilizer", "rotated_surface"]:
            code = CodeLibrary.create_code(code_type, 5)
            assert code is not None
            assert code.distance == 5
    
    def test_create_unknown_code(self):
        """Test error on unknown code type."""
        with pytest.raises(ValueError):
            CodeLibrary.create_code("unknown_code", 5)
    
    def test_get_best_code(self):
        """Test selecting best code."""
        physical_error = 0.01
        code, logical_error = CodeLibrary.get_best_code(
            physical_error,
            available_types=["surface", "stabilizer"],
            distance=5
        )
        
        assert code is not None
        assert logical_error >= 0
    
    def test_compare_codes(self):
        """Test code comparison."""
        physical_error = 0.01
        results = CodeLibrary.compare_codes(
            physical_error,
            available_types=["surface", "stabilizer", "rotated_surface"],
            distance=5
        )
        
        assert len(results) == 3
        for code_name, error_rate in results.items():
            assert 0 <= error_rate <= 1


class TestCodeProperties:
    """Test CodeProperties dataclass."""
    
    def test_properties_creation(self):
        """Test creating code properties."""
        props = CodeProperties(
            name="Test Code",
            distance=5,
            logical_qubits=1,
            physical_qubits=25,
            threshold=0.01,
            overhead=25.0,
            encoding_cost=100,
            decoding_cost=150
        )
        
        assert props.name == "Test Code"
        assert props.distance == 5
        assert props.threshold == 0.01


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

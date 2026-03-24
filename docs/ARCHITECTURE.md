# Architecture Overview

## System Design

```
┌─────────────────────────────────────────────────────┐
│        Adaptive Quantum Error Correction (AQEC)     │
└─────────────────────────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
   ┌─────────┐      ┌──────────┐      ┌──────────────┐
   │  Noise  │      │  Error   │      │  Adaptive    │
   │Simulator│      │  Codes   │      │ Controller   │
   └─────────┘      └──────────┘      └──────────────┘
        │                 │                 │
        └─────────────────┼─────────────────┘
                          │
                          ▼
              ┌──────────────────────┐
              │  Performance         │
              │  Analyzer            │
              └──────────────────────┘
```

## Core Components

### 1. Noise Simulator (`noise_simulator.py`)
Generates realistic quantum channel noise for testing.

**Key Classes:**
- `NoiseSimulator`: Static noise generation
- `VariableNoiseSimulator`: Time-varying noise
- `NoiseProfile`: Data structure for noise state

**Supported Noise Types:**
- Depolarizing channels
- Amplitude damping
- Thermal noise

### 2. Error Correction Codes (`error_codes.py`)
Implementations of quantum error correction codes.

**Implemented Codes:**
- Surface Code: High threshold (~1.1%), good for 2D connectivity
- Stabilizer Code: Flexible framework, lower overhead
- Rotated Surface Code: Improved connectivity, lower qubit count

**Key Class:**
- `CodeLibrary`: Factory and code selection interface

### 3. Adaptive Controller (`adaptive_controller.py`)
Core control logic for adaptive strategy selection.

**Control Strategies:**
- **Reactive**: Selects code based on current noise only
- **Predictive**: Predicts future noise and selects proactively
- **Hybrid**: Combines reactive and predictive approaches

**Key Classes:**
- `AdaptiveController`: Main controller logic
- `ControlDecision`: Encapsulates controller decisions
- `ControlStrategy`: Strategy enumeration

### 4. Performance Analyzer (`performance_analyzer.py`)
Tracks and analyzes system performance metrics.

**Key Metrics:**
- Logical error rates
- Physical error rates
- Resource overhead
- Code switching frequency
- Threshold margins

**Key Classes:**
- `PerformanceAnalyzer`: Metrics collection and analysis
- `PerformanceMetrics`: Individual measurement dataclass
- `ComparisonAnalyzer`: Comparative analysis of approaches

## Data Flow

```
Quantum Hardware
      │
      ▼
  Noise Simulator
      │
      ▼
  Noise Profile
      │
      ├──────────────────────┐
      │                      │
      ▼                      ▼
  Adaptive          Error Correction
  Controller        Code Library
      │                      │
      │         ┌────────────┘
      │         │
      ▼         ▼
  Control       Code Selection
  Decision      &amp; Metrics
      │         │
      └────────────┬────────┘
                   │
                   ▼
          Performance Analyzer
                   │
                   ▼
              Metrics Update
                   │
                   ▼
              Results/Logs
```

## Key Algorithms

### Adaptive Selection Algorithm

```python
For each time step:
  1. Measure current noise conditions
  2. If predictive strategy:
     - Predict future noise
     - Select code for predicted conditions
  3. If reactive strategy:
     - Select code for current conditions
  4. If hybrid strategy:
     - Compare both strategies
     - Select better option
  5. Apply error correction code
  6. Measure and record metrics
```

### Predictive Noise Model

Uses polynomial extrapolation:
```
error_rate(t+1) = a*t + b
where a, b fitted from recent history
```

### Code Selection Cost Function

```
cost = logical_error_rate + λ * resource_overhead

where λ balances error rate against resource usage
```

## Configuration System

Configuration hierarchy (from `default_config.yaml`):

```yaml
noise:
  - type (depolarizing, amplitude_damping, thermal)
  - base_error_rate
  - time_variation
  - variation_pattern (periodic, random, step)

error_correction:
  - available_codes (list of code types)
  - max_distance

adaptive_control:
  - strategy (reactive, predictive, hybrid)
  - reeval_interval
  - lookahead_window
```

## Performance Tracking

### Metrics Collected
1. **Per-step metrics:**
   - Logical error rate
   - Physical error rate
   - Code used
   - Resource overhead

2. **Aggregate metrics:**
   - Average error rates
   - Code usage statistics
   - Control strategy effectiveness
   - Threshold margins

### Analysis Capabilities
- Time-series analysis
- Code comparison
- Adaptive vs. static analysis
- Performance summary statistics

## Integration Points

### External Libraries
- NumPy: Numerical computations
- SciPy: Scientific algorithms
- PyYAML: Configuration parsing
- Matplotlib: Visualization

### Extensibility
- Easy to add new error correction codes
- Pluggable noise models
- Customizable control strategies
- Modular analyzer components

## Design Patterns

1. **Factory Pattern**: CodeLibrary for creating codes
2. **Strategy Pattern**: Different control strategies
3. **Observer Pattern**: Performance tracking
4. **Template Method**: Base code class
5. **Manager Pattern**: AdaptiveControlManager

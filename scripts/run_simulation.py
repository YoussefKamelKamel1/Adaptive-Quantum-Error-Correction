#!/usr/bin/env python3
"""
Main Simulation Script

Runs adaptive quantum error correction simulation with configurable parameters.
"""

import argparse
import sys
import numpy as np
from pathlib import Path

from src.noise_simulator import VariableNoiseSimulator, NoiseSimulator
from src.error_codes import CodeLibrary, SurfaceCode
from src.adaptive_controller import AdaptiveController, ControlStrategy
from src.performance_analyzer import PerformanceAnalyzer
from src.utils import load_config, create_output_directories, ExperimentLogger


def run_adaptive_simulation(config: dict, logger: ExperimentLogger) -> dict:
    """
    Run adaptive error correction simulation.
    
    Args:
        config: Configuration dictionary
        logger: Experiment logger
        
    Returns:
        Results dictionary
    """
    logger.log("Starting Adaptive QEC Simulation")
    logger.log_config(config)
    
    # Setup
    noise_config = config.get("noise", {})
    ctrl_config = config.get("adaptive_control", {})
    sim_config = config.get("simulation", {})
    
    num_steps = sim_config.get("num_steps", 1000)
    seed = sim_config.get("seed", 42)
    
    if seed is not None:
        np.random.seed(seed)
    
    # Initialize components
    if noise_config.get("time_variation", False):
        noise_sim = VariableNoiseSimulator(
            base_error_rate=noise_config.get("base_error_rate", 0.01),
            variation_pattern=noise_config.get("variation_pattern", "periodic"),
            variation_amplitude=noise_config.get("variation_amplitude", 0.5),
            seed=seed
        )
    else:
        noise_sim = NoiseSimulator(
            noise_type=noise_config.get("type", "depolarizing"),
            base_error_rate=noise_config.get("base_error_rate", 0.01),
            seed=seed
        )
    
    strategy = ControlStrategy(ctrl_config.get("strategy", "reactive"))
    
    controller = AdaptiveController(
        available_codes=config.get("error_correction", {}).get("available_codes"),
        strategy=strategy,
        max_distance=config.get("error_correction", {}).get("max_distance", 7),
        reeval_interval=ctrl_config.get("reeval_interval", 100),
        lookahead_window=ctrl_config.get("lookahead_window", 50)
    )
    
    analyzer = PerformanceAnalyzer()
    
    logger.log(f"Simulation parameters: {num_steps} steps, {strategy.value} strategy")
    
    # Run simulation
    for step in range(num_steps):
        # Get current noise
        if isinstance(noise_sim, VariableNoiseSimulator):
            noise_profile = noise_sim.get_noise_profile()
        else:
            noise_profile = noise_sim.get_current_noise()
        
        # Select code
        distance = config.get("error_correction", {}).get("default_distance", 5)
        decision = controller.select_code(noise_profile, distance)
        
        # Create code and measure metrics
        code = CodeLibrary.create_code(decision.selected_code.lower().replace(" code", ""), distance)
        metrics = analyzer.compute_metrics(code, noise_profile, distance)
        
        # Record metrics
        analyzer.record_metric(
            logical_error_rate=metrics["logical_error_rate"],
            physical_error_rate=noise_profile.error_rate,
            code_name=decision.selected_code,
            code_distance=distance,
            resource_overhead=metrics["resource_overhead"],
            encoding_cost=metrics["encoding_cost"],
            decoding_cost=metrics["decoding_cost"],
            timestamp=step
        )
        
        if (step + 1) % 100 == 0:
            logger.log(f"Step {step + 1}/{num_steps}: Using {decision.selected_code}, Error={metrics['logical_error_rate']:.6f}")
    
    # Get results
    summary = analyzer.get_summary()
    code_stats = analyzer.get_statistics()
    control_metrics = controller.get_performance_metrics()
    
    logger.log_results(summary)
    logger.log(f"Control Strategy Metrics: {control_metrics}")
    
    results = {
        "summary": summary,
        "code_statistics": code_stats,
        "control_metrics": control_metrics,
        "analyzer": analyzer,
        "controller": controller
    }
    
    return results


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Adaptive Quantum Error Correction Simulation")
    parser.add_argument("--config", type=str, default="configs/default_config.yaml",
                       help="Path to configuration file")
    parser.add_argument("--output-dir", type=str, default="outputs",
                       help="Output directory for results")
    parser.add_argument("--num-steps", type=int, help="Override number of simulation steps")
    parser.add_argument("--strategy", choices=["reactive", "predictive", "hybrid"],
                       help="Override adaptive strategy")
    
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    
    # Override with command line args
    if args.num_steps:
        config["simulation"]["num_steps"] = args.num_steps
    if args.strategy:
        config["adaptive_control"]["strategy"] = args.strategy
    
    # Create output directories
    output_dirs = create_output_directories(args.output_dir)
    
    # Setup logger
    logger = ExperimentLogger(str(output_dirs["logs"] / "simulation.log"))
    
    try:
        # Run simulation
        results = run_adaptive_simulation(config, logger)
        
        # Export results
        if config.get("output", {}).get("export_csv", False):
            csv_path = output_dirs["data"] / "metrics.csv"
            results["analyzer"].export_metrics(str(csv_path))
            logger.log(f"Exported metrics to {csv_path}")
        
        logger.log("Simulation completed successfully")
        logger.save()
        
        print("\n" + "="*50)
        print("SIMULATION COMPLETE")
        print("="*50)
        print(f"\nResults saved to: {args.output_dir}")
        print(f"\nSummary:")
        for key, value in results["summary"].items():
            print(f"  {key}: {value}")
        
        return 0
        
    except Exception as e:
        logger.log(f"Error: {str(e)}", level="ERROR")
        logger.save()
        print(f"\nError: {str(e)}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

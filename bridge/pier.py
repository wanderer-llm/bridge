"""Pier and Foundation classes for bridge structural supports."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Material:
    """Material properties for structural components."""
    strength: float  # Maximum stress in MPa (N/mm²)
    density: float  # Density in kg/m³
    elasticity: float  # Young's modulus in GPa
    
    def __str__(self):
        return f"Material(strength={self.strength}, density={self.density}, elasticity={self.elasticity})"


class Pier:
    """A vertical structural support for a bridge."""
    
    def __init__(self, x: float, y: float, width: float, height: float,
                 material: Optional[Material] = None):
        """
        Create a pier.
        
        Args:
            x: Horizontal position in meters
            y: Vertical position (height from foundation) in meters
            width: Width of pier in meters
            height: Height of pier in meters
            material: Material properties (default: concrete)
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.material = material or Material(
            strength=30.0,  # Concrete in MPa
            density=2400.0,  # kg/m³
            elasticity=30.0  # GPa
        )
    
    @property
    def area(self) -> float:
        """Cross-sectional area in m²."""
        return self.width * self.width
    
    @property
    def volume(self) -> float:
        """Volume in m³."""
        return self.area * self.height
    
    def compression_force(self, load: float) -> float:
        """
        Calculate compression force in the pier.
        
        Args:
            load: Load applied at top in Newtons
            
        Returns:
            Compression force in Newtons
        """
        # F = load (compression force equals applied load)
        return load
    
    def stress(self, load: float) -> float:
        """
        Calculate stress in the pier.
        
        Args:
            load: Load applied at top in Newtons
            
        Returns:
            Stress in MPa
        """
        # σ = F / A
        area_m2 = self.area
        stress_pa = load / area_m2
        return stress_pa / 1e6  # Convert to MPa
    
    def check_safety(self, load: float) -> tuple[bool, float]:
        """
        Check if pier can safely support the load.
        
        Args:
            load: Load in Newtons
            
        Returns:
            (is_safe, safety_factor)
        """
        stress = self.stress(load)
        max_stress = self.material.strength
        is_safe = stress <= max_stress
        safety_factor = max_stress / stress if stress > 0 else float('inf')
        return is_safe, safety_factor
    
    def __str__(self) -> str:
        return f"Pier(x={self.x}, y={self.y}, w={self.width}m, h={self.height}m, material={self.material})"


class Foundation:
    """Foundation for a pier."""
    
    def __init__(self, x: float, y: float, width: float, depth: float,
                 bearing_capacity: float = 100.0):
        """
        Create a foundation.
        
        Args:
            x: Horizontal position in meters
            y: Top of foundation in meters
            width: Width of foundation in meters
            depth: Depth of foundation in meters
            bearing_capacity: Maximum bearing pressure in kPa
        """
        self.x = x
        self.y = y
        self.width = width
        self.depth = depth
        self.bearing_capacity = bearing_capacity
    
    @property
    def area(self) -> float:
        """Foundation area in m²."""
        return self.width * self.width
    
    @property
    def volume(self) -> float:
        """Foundation volume in m³."""
        return self.area * self.depth
    
    def settlement(self, load: float) -> float:
        """
        Calculate foundation settlement under load.
        
        Args:
            load: Load in Newtons
            
        Returns:
            Settlement in meters
        """
        # Simplified settlement formula: S = (q * H) / (E_s * (1 - ν²))
        # q = load/area in kPa, H = depth in m, E_s = soil modulus (assume 20 MPa), ν = 0.3
        q = load / self.area / 1000.0  # kPa
        E_s = 20000.0  # Soil modulus in kPa (20 MPa)
        nu = 0.3
        settlement_m = (q * self.depth) / (E_s * (1 - nu**2))
        return settlement_m
    
    def check_bearing(self, load: float) -> tuple[bool, float]:
        """
        Check if foundation can support the load.
        
        Args:
            load: Load in Newtons
            
        Returns:
            (is_safe, utilization_ratio)
        """
        pressure_kpa = (load / self.area) / 1000.0  # kPa
        is_safe = pressure_kpa <= self.bearing_capacity
        utilization = pressure_kpa / self.bearing_capacity if self.bearing_capacity > 0 else 0.0
        return is_safe, utilization
    
    def __str__(self) -> str:
        return f"Foundation(x={self.x}, y={self.y}, w={self.width}m, d={self.depth}m, bearing={self.bearing_capacity}kPa)"

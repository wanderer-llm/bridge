"""
Cable component for bridge simulation.

Implements Cable class with tension calculation, sag analysis, and
parabolic approximation for cable-stayed bridge cables.
"""

import math
from dataclasses import dataclass
from typing import Optional, Tuple

from .material import Material


@dataclass
class Material:
    """Material properties for cable."""
    strength: float = 1700.0  # MPa (default high-strength steel)
    density: float = 7850.0   # kg/m³ (steel)
    elasticity: float = 200.0  # GPa (Young's modulus)

    def __str__(self) -> str:
        return f"Material(strength={self.strength} MPa, density={self.density} kg/m³, elasticity={self.elasticity} GPa)"


class Cable:
    """
    Cable component for bridge simulation.
    
    Models a cable with parabolic shape under distributed load.
    Calculates tension, sag, and other geometric properties.
    """
    
    def __init__(
        self,
        x1: float, y1: float,
        x2: float, y2: float,
        area: float = 0.0005,  # m²
        material: Optional[Material] = None
    ) -> None:
        """
        Create a cable between two anchor points.
        
        Args:
            x1, y1: Coordinates of first anchor (m)
            x2, y2: Coordinates of second anchor (m)
            area: Cross-sectional area (m²), defaults to 0.0005 m²
            material: Material properties, defaults to high-strength steel
        """
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        
        if material is None:
            self.material = Material()
        else:
            self.material = material
        
        self.area = area
        
        # Internal state
        self._sag: float = 0.0
        self._length: float = 0.0
        self._parabola_a: float = 0.0
        self._parabola_b: float = 0.0
        self._parabola_c: float = 0.0
        self._vertex_x: float = 0.0
        self._calculated: bool = False
        
        # Tension values (kN)
        self._tension_max: float = 0.0
        self._tension_min: float = 0.0
    
    @property
    def length(self) -> float:
        """Get cable length in meters."""
        return self._length
    
    @property
    def sag(self) -> float:
        """Get cable sag (dip from chord) in meters."""
        return self._sag
    
    @property
    def tension_max(self) -> float:
        """Get maximum tension in kN."""
        return self._tension_max
    
    @property
    def tension_min(self) -> float:
        """Get minimum tension in kN."""
        return self._tension_min
    
    @property
    def tension(self) -> float:
        """Get average tension in kN."""
        if self._calculated:
            return (self._tension_max + self._tension_min) / 2.0
        return 0.0
    
    def calculate_geometry(self) -> None:
        """Calculate cable geometry (length, sag, parabolic coefficients)."""
        L = abs(self.x2 - self.x1)
        H = abs(self.y2 - self.y1)
        
        # Chord length (straight line between anchors)
        chord_length = math.sqrt(L*L + H*H)
        
        # Determine sag
        if H <= 0.01:
            # Nearly equal height - use minimal sag for numerical stability
            self._sag = L * 0.0005  # 0.05% sag
        else:
            # Unequal heights: sag is the dip from the chord
            self._sag = H*H / (8.0 * L)
        
        # Calculate actual cable length based on sag
        # For small sag-to-span ratios, use approximation:
        # L_cable ≈ chord_length + (8*sag)² / (12*chord_length)
        if self._sag > 0:
            self._length = chord_length + (8.0*self._sag)**2 / (12.0*chord_length)
        else:
            self._length = chord_length
        
        # Calculate parabolic coefficients
        if L <= 0:
            self._parabola_a = 0.0
            self._parabola_b = 0.0
            self._parabola_c = self.y1
            self._vertex_x = 0.0
            return
        
        if self.y1 == self.y2:
            # Equal height case - vertex at mid-span
            vertex_x = (self.x1 + self.x2) / 2.0
            y_vertex = self.y1 - self._sag
            
            # a = 4*sag / L²
            self._parabola_a = 4.0 * self._sag / (L * L)
            self._parabola_b = -2.0 * self._parabola_a * vertex_x
            self._parabola_c = self._parabola_a * vertex_x**2 + y_vertex
            self._vertex_x = vertex_x
        else:
            # Unequal heights - parabola passing through both points
            a = 4.0 * self._sag / (L * L)
            
            # Solve for parabola y = a*x² + b*x + c passing through both points
            det = self.x2 - self.x1
            if det != 0:
                b = ((self.y2 - a*self.x2**2) - (self.y1 - a*self.x1**2)) / det
                c = (self.y1 - a*self.x1**2) - b*self.x1
            else:
                b = 0.0
                c = self.y1 - a*self.x1**2
            
            self._parabola_a = a
            self._parabola_b = b
            self._parabola_c = c
            self._vertex_x = -self._parabola_b / (2.0 * self._parabola_a) if self._parabola_a != 0 else 0.0
    
    def calculate_tension(self, load_per_length: float = 0.1) -> None:
        """
        Calculate cable tension.
        
        Args:
            load_per_length: Distributed load per unit length (kN/m)
                Positive = downward load (weight of deck, etc.)
        """
        L = abs(self.x2 - self.x1)
        
        if L <= 0:
            self._tension_max = 0.0
            self._tension_min = 0.0
            self._calculated = True
            return
        
        # For a parabolic cable with uniform load w:
        # Horizontal component: H = w * L² / (8 * sag)
        # where w = load_per_length (kN/m)
        
        if self._sag > 0.001:  # Avoid division by zero
            horizontal_tension = load_per_length * L * L / (8.0 * self._sag)
        else:
            # If sag is zero (perfectly straight), tension is infinite
            # Use a minimum reasonable value
            horizontal_tension = 100.0  # kN minimum
        
        # For symmetric cable (equal anchors):
        # Vertical component at each end: V = w * L / 2
        if self.y1 == self.y2:
            vertical_tension = load_per_length * L / 2.0
            self._tension_max = math.sqrt(horizontal_tension**2 + vertical_tension**2)
            self._tension_min = horizontal_tension
        else:
            # For unequal heights, the max tension is at the higher anchor
            # The vertical component varies along the cable
            # Simplified: max tension occurs where both H and V contribute maximally
            # Use the same formula as equal height for simplicity
            vertical_tension = load_per_length * L / 2.0
            self._tension_max = math.sqrt(horizontal_tension**2 + vertical_tension**2)
            self._tension_min = horizontal_tension
        
        self._calculated = True
    
    def get_tension_at(self, x: float) -> float:
        """
        Get tension at a given x position along the cable.
        
        Args:
            x: Position along the cable (between x1 and x2)
        
        Returns:
            Tension in kN at that position
        """
        if not self._calculated:
            return 0.0
        
        L = abs(self.x2 - self.x1)
        if L <= 0:
            return 0.0
        
        # Find the horizontal distance from the lowest point
        vertex_x = (self.x1 + self.x2) / 2.0
        dx = x - vertex_x
        
        # Tension at position x: T = H * sqrt(1 + (dy/dx)²)
        # For parabola y = a*x² + c, dy/dx = 2*a*x
        # But we want dy/dx relative to vertex
        
        # Actually, for the cable shape y = a*(x-vertex_x)² + y_vertex
        # dy/dx = 2*a*(x-vertex_x)
        
        slope = 2.0 * self._parabola_a * dx
        tension = self._tension_min * math.sqrt(1.0 + slope**2)
        
        return tension
    
    def is_safe(self) -> Tuple[bool, float]:
        """
        Check if cable is within safe stress limits.
        
        Returns:
            Tuple of (is_safe, safety_factor)
            is_safe: True if tension_max < material strength
            safety_factor: ratio of strength to actual tension
        """
        if not self._calculated or self._tension_max <= 0:
            return (True, float('inf'))
        
        is_safe = self._tension_max < self.material.strength
        safety_factor = self.material.strength / self._tension_max
        
        return (is_safe, safety_factor)
    
    def get_parabolic_y(self, x: float) -> float:
        """
        Get the y-coordinate of the cable at position x.
        
        Args:
            x: Position along x-axis (m)
        
        Returns:
            Y-coordinate of cable at that x position (m)
        """
        return self._parabola_a * x**2 + self._parabola_b * x + self._parabola_c
    
    def __str__(self) -> str:
        if self._calculated:
            return (f"Cable: ({self.x1}, {self.y1}) - ({self.x2}, {self.y2}), "
                    f"Length: {self._length:.2f} m, Sag: {self._sag:.2f} m, "
                    f"Tension: {self._tension_max:.1f} kN, "
                    f"Material: {self.material}")
        else:
            return (f"Cable: ({self.x1}, {self.y1}) - ({self.x2}, {self.y2}), "
                    f"Length: {self._length:.2f} m, Sag: {self._sag:.2f} m, "
                    f"Material: {self.material}")

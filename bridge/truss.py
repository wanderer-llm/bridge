"""Truss system classes for bridge truss structure."""

from dataclasses import dataclass
from typing import List, Optional, Tuple
import math


@dataclass
class TrussNode:
    """A node (connection point) in a truss."""
    
    x: float  # Horizontal position in meters
    y: float  # Vertical position in meters
    
    def __init__(self, x: float = 0.0, y: float = 0.0):
        self.x = x
        self.y = y
    
    @property
    def position(self) -> Tuple[float, float]:
        """Return node position as (x, y)."""
        return (self.x, self.y)
    
    def distance_to(self, other: 'TrussNode') -> float:
        """Calculate distance to another node."""
        dx = self.x - other.x
        dy = self.y - other.y
        return math.sqrt(dx*dx + dy*dy)
    
    def __str__(self) -> str:
        return f"Node(x={self.x}, y={self.y})"


@dataclass
class Material:
    """Material properties for truss elements."""
    strength: float  # Yield strength in MPa
    density: float  # Density in kg/m³
    elasticity: float  # Young's modulus in GPa
    
    def __str__(self):
        return f"Material(strength={self.strength}, density={self.density}, elasticity={self.elasticity})"


class TrussElement:
    """A truss element (beam) connecting two nodes."""
    
    def __init__(self, node1: TrussNode, node2: TrussNode, 
                 area: float = 0.01, material: Optional[Material] = None):
        """
        Create a truss element.
        
        Args:
            node1: First connection node
            node2: Second connection node
            area: Cross-sectional area in m²
            material: Material properties (default: steel)
        """
        self.node1 = node1
        self.node2 = node2
        self.area = area  # m²
        self.material = material or Material(
            strength=250.0,  # Steel yield strength in MPa
            density=7850.0,  # Steel density in kg/m³
            elasticity=200.0  # Steel Young's modulus in GPa
        )
        self._force = 0.0  # Internal force in Newtons (positive = tension)
        self._calculated = False
    
    @property
    def length(self) -> float:
        """Length of the element in meters."""
        return self.node1.distance_to(self.node2)
    
    @property
    def strain(self) -> float:
        """Strain (dimensionless) = force / (A * E)."""
        if self._calculated and self.area > 0 and self.material.elasticity > 0:
            stress_pa = self.force / self.area
            E_pa = self.material.elasticity * 1e9  # Convert GPa to Pa
            return stress_pa / E_pa
        return 0.0
    
    @property
    def stress(self) -> float:
        """Stress in MPa."""
        if self._calculated and self.area > 0:
            return self.force / self.area / 1e6
        return 0.0
    
    @property
    def force(self) -> float:
        """Internal force in Newtons (positive = tension, negative = compression)."""
        return self._force
    
    @force.setter
    def force(self, value: float):
        """Set internal force."""
        self._force = value
        self._calculated = True
    
    def check_safety(self) -> tuple[bool, float]:
        """
        Check if element is within safe stress limits.
        
        Returns:
            (is_safe, safety_factor)
        """
        stress = self.stress
        max_stress = self.material.strength
        is_safe = abs(stress) <= max_stress
        safety_factor = max_stress / abs(stress) if stress != 0 else float('inf')
        return is_safe, safety_factor
    
    def __str__(self) -> str:
        return f"Element({self.node1}, {self.node2}, L={self.length:.2f}m, A={self.area:.4f}m²)"


class SimpleTruss:
    """A simple truss with predefined geometry and load analysis."""
    
    def __init__(self):
        """Create an empty truss."""
        self.nodes: List[TrussNode] = []
        self.elements: List[TrussElement] = []
        self._node_map: dict[Tuple[float, float], TrussNode] = {}
    
    def add_node(self, x: float, y: float) -> TrussNode:
        """Add a node at given position."""
        node = TrussNode(x, y)
        self.nodes.append(node)
        self._node_map[(x, y)] = node
        return node
    
    def get_node(self, x: float, y: float) -> Optional[TrussNode]:
        """Get node at given position (with tolerance)."""
        tol = 0.01
        for node in self.nodes:
            if abs(node.x - x) < tol and abs(node.y - y) < tol:
                return node
        return None
    
    def add_element(self, node1: TrussNode, node2: TrussNode,
                    area: float = 0.01, material: Optional[Material] = None) -> TrussElement:
        """Add a truss element between two nodes."""
        element = TrussElement(node1, node2, area, material)
        self.elements.append(element)
        return element
    
    def analyze(self, loads: dict[Tuple[float, float], float]) -> None:
        """
        Analyze truss for given loads.
        
        Loads are applied at nodes as vertical forces (positive = downward).
        This is a simplified analysis assuming a simple truss configuration.
        """
        # For now, use method of joints for a simple triangular truss
        # This is a placeholder - full analysis would require matrix methods
        self._analyze_simple_truss(loads)
    
    def _analyze_simple_truss(self, loads: dict[Tuple[float, float], float]) -> None:
        """
        Analyze a simple triangular truss.
        
        Configuration:
        - Node 0: (0, 0) - left support
        - Node 1: (L, 0) - right support  
        - Node 2: (L/2, H) - top apex
        
        Loads applied at nodes as vertical forces.
        """
        if len(self.nodes) < 3:
            return
        
        # Find the three main nodes
        L = self.nodes[1].x - self.nodes[0].x  # Span
        H = self.nodes[2].y  # Height
        
        # Get loads at each node (default 0)
        load_0 = loads.get((self.nodes[0].x, self.nodes[0].y), 0.0)
        load_1 = loads.get((self.nodes[1].x, self.nodes[1].y), 0.0)
        load_2 = loads.get((self.nodes[2].x, self.nodes[2].y), 0.0)
        
        # Element indices for simple triangle
        e0 = 0  # bottom left
        e1 = 1  # bottom right
        e2 = 2  # diagonal
        
        # Method of joints at apex (node 2)
        # Sum of forces in y-direction = 0
        # F_diagonal_y + load_2 = 0
        # F_diagonal_y = -load_2
        
        # Calculate diagonal angle
        half_span = L / 2.0
        diagonal_length = math.sqrt(H*H + half_span*half_span)
        sin_theta = H / diagonal_length
        cos_theta = half_span / diagonal_length
        
        # Force in diagonal element (tension if pulling up on apex)
        # F2_y = F2 * sin(theta) = -load_2
        # F2 = -load_2 / sin(theta)
        if abs(sin_theta) > 1e-10:
            force_e2 = -load_2 / sin_theta
            self.elements[e2].force = force_e2
        
        # Horizontal component of diagonal
        force_e2_x = force_e2 * cos_theta
        
        # At left support (node 0):
        # F0 + F2_x = 0 => F0 = -F2_x
        self.elements[e0].force = -force_e2_x
        
        # At right support (node 1):
        # F1 + F2_x = 0 => F1 = -F2_x
        self.elements[e1].force = -force_e2_x
    
    def get_element_force(self, index: int) -> float:
        """Get force in element at given index."""
        if 0 <= index < len(self.elements):
            return self.elements[index].force
        return 0.0
    
    def __str__(self) -> str:
        lines = ["Truss:"]
        lines.append(f"  Nodes: {len(self.nodes)}")
        for node in self.nodes:
            lines.append(f"    {node}")
        lines.append(f"  Elements: {len(self.elements)}")
        for elem in self.elements:
            lines.append(f"    {elem}")
        return "\n".join(lines)


if __name__ == "__main__":
    # Demo
    truss = SimpleTruss()
    
    # Add nodes: left support, right support, apex
    n0 = truss.add_node(0.0, 0.0)
    n1 = truss.add_node(10.0, 0.0)
    n2 = truss.add_node(5.0, 5.0)
    
    # Add elements (all with 0.01 m² area)
    e0 = truss.add_element(n0, n1, 0.01)
    e1 = truss.add_element(n0, n2, 0.01)
    e2 = truss.add_element(n1, n2, 0.01)
    
    # Apply load at apex (100 kN downward)
    loads = {(5.0, 5.0): 100000.0}
    
    # Analyze
    truss.analyze(loads)
    
    print(truss)
    print(f"\nElement forces:")
    for i, elem in enumerate(truss.elements):
        print(f"  Element {i}: {elem.force/1000:.2f} kN")

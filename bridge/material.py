"""Material properties for bridge components."""

from dataclasses import dataclass


@dataclass
class Material:
    """Material properties for bridge components."""
    strength: float = 1750.0  # MPa (typical high-strength steel)
    density: float = 7850.0   # kg/m³ (steel)
    elasticity: float = 200000.0  # MPa (Young's modulus)

    def __str__(self) -> str:
        return f"Material(strength={self.strength} MPa, density={self.density} kg/m³, elasticity={self.elasticity} MPa)"

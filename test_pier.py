"""Tests for Pier and Foundation classes."""

import pytest
from bridge.pier import Pier, Foundation, Material


def test_pier_creation():
    """Test pier creation with default material."""
    p = Pier(10.0, 20.0, 2.0, 15.0)
    assert p.x == 10.0
    assert p.y == 20.0
    assert p.width == 2.0
    assert p.height == 15.0
    assert isinstance(p.material, Material)


def test_pier_creation_with_custom_material():
    """Test pier creation with custom material."""
    mat = Material(strength=50.0, density=2800.0, elasticity=40.0)
    p = Pier(10.0, 20.0, 2.0, 15.0, material=mat)
    assert p.material.strength == 50.0
    assert p.material.density == 2800.0
    assert p.material.elasticity == 40.0


def test_pier_area():
    """Test area calculation for square pier."""
    p = Pier(10.0, 20.0, 2.0, 15.0)
    assert p.area == 4.0  # 2 * 2


def test_pier_volume():
    """Test volume calculation."""
    p = Pier(10.0, 20.0, 2.0, 15.0)
    assert p.volume == 60.0  # 4 * 15 (area = 2*2 = 4)


def test_pier_compression_force():
    """Test compression force calculation."""
    p = Pier(10.0, 20.0, 2.0, 15.0)
    force = p.compression_force(100000.0)  # 100 kN
    assert force == 100000.0


def test_pier_stress():
    """Test stress calculation."""
    p = Pier(10.0, 20.0, 2.0, 15.0)
    # Load of 100 kN on 4 m² area = 25 kPa = 0.025 MPa
    stress = p.stress(100000.0)
    assert abs(stress - 0.025) < 0.001


def test_pier_check_safety():
    """Test safety check."""
    p = Pier(10.0, 20.0, 2.0, 15.0)  # Concrete with 30 MPa strength
    
    # 100 kN load: stress = 0.025 MPa, well within safety margin
    is_safe, factor = p.check_safety(100000.0)
    assert is_safe is True
    assert factor > 1000  # 30 / 0.025 = 1200
    
    # 2400 kN load: stress = 0.6 MPa, safety factor = 50
    is_safe, factor = p.check_safety(2400000.0)  # 2400 kN
    assert is_safe is True
    assert abs(factor - 50.0) < 0.1
    
    # 30 MPa load: stress = 7.5 MPa, safety factor = 4
    is_safe, factor = p.check_safety(30000000.0)  # 30 MN
    assert is_safe is True
    assert abs(factor - 4.0) < 0.01


def test_pier_str():
    """Test string representation."""
    p = Pier(10.0, 20.0, 2.0, 15.0)
    s = str(p)
    assert "Pier" in s
    assert "x=10.0" in s
    assert "y=20.0" in s


def test_foundation_creation():
    """Test foundation creation."""
    f = Foundation(10.0, 0.0, 4.0, 1.0, bearing_capacity=50.0)
    assert f.x == 10.0
    assert f.y == 0.0
    assert f.width == 4.0
    assert f.depth == 1.0
    assert f.bearing_capacity == 50.0


def test_foundation_area():
    """Test area calculation for square foundation."""
    f = Foundation(10.0, 0.0, 4.0, 1.0)
    assert f.area == 16.0  # 4 * 4


def test_foundation_volume():
    """Test volume calculation."""
    f = Foundation(10.0, 0.0, 4.0, 1.0)
    assert f.volume == 16.0  # 16 * 1


def test_foundation_settlement():
    """Test settlement calculation."""
    f = Foundation(10.0, 0.0, 4.0, 1.0)
    settlement = f.settlement(100000.0)  # 100 kN
    # q = 100000 / 16 = 6250 Pa = 6.25 kPa
    # S = (6.25 * 1) / (20 * 0.91) * 1e-3 ≈ 0.00034 m
    assert settlement > 0
    assert settlement < 0.01


def test_foundation_check_bearing():
    """Test bearing capacity check."""
    f = Foundation(10.0, 0.0, 4.0, 1.0, bearing_capacity=50.0)
    
    # 100 kN load: pressure = 6.25 kPa, within capacity
    is_safe, util = f.check_bearing(100000.0)
    assert is_safe is True
    assert util < 1.0
    
    # 3000 kN load: pressure = 187.5 kPa, exceeds capacity
    is_safe, util = f.check_bearing(3000000.0)
    assert is_safe is False
    assert util > 1.0


def test_foundation_str():
    """Test string representation."""
    f = Foundation(10.0, 0.0, 4.0, 1.0)
    s = str(f)
    assert "Foundation" in s
    assert "x=10.0" in s


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

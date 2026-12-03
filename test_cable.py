"""Tests for cable system."""

import pytest
from bridge.cable import Material, Cable


def test_material_properties():
    """Test Material class."""
    m = Material(strength=1700.0, density=7850.0, elasticity=200.0)
    assert m.strength == 1700.0
    assert m.density == 7850.0
    assert m.elasticity == 200.0


def test_material_str():
    """Test Material string representation."""
    m = Material(1500.0, 8000.0, 190.0)
    s = str(m)
    assert "strength=1500.0" in s
    assert "density=8000.0" in s
    assert "elasticity=190.0" in s


def test_cable_creation():
    """Test Cable creation."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    assert c.x1 == 0.0
    assert c.y1 == 10.0
    assert c.x2 == 20.0
    assert c.y2 == 10.0
    
    # Default area
    assert c.area == 0.0005


def test_cable_creation_with_material():
    """Test Cable creation with custom material."""
    mat = Material(strength=1600.0, density=7800.0, elasticity=195.0)
    c = Cable(0.0, 10.0, 20.0, 10.0, area=0.0006, material=mat)
    
    assert c.area == 0.0006
    assert c.material.strength == 1600.0


def test_cable_length():
    """Test Cable length calculation."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    c.calculate_geometry()
    
    # For equal height anchors, length = chord length
    chord = 20.0
    assert abs(c.length - chord) < 0.01


def test_cable_length_unequal_height():
    """Test Cable length with unequal anchor heights."""
    c = Cable(0.0, 10.0, 20.0, 5.0)
    c.calculate_geometry()
    
    # Chord length
    chord = (20.0**2 + 5.0**2)**0.5
    # Length should be slightly longer than chord due to sag
    assert c.length > chord
    assert c.length < chord * 1.1  # Less than 10% longer


def test_cable_sag_equal_height():
    """Test Cable sag with equal height anchors."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    c.calculate_geometry()
    
    # For equal heights, sag is determined by cable tension
    # With no load specified, sag is small
    assert c.sag > 0
    assert c.sag < 5.0  # Reasonable sag


def test_cable_sag_unequal_height():
    """Test Cable sag with unequal anchor heights."""
    c = Cable(0.0, 10.0, 20.0, 5.0)
    c.calculate_geometry()
    
    # Sag is the dip from the chord
    assert c.sag > 0


def test_cable_tension_equal_height():
    """Test Cable tension with equal height anchors."""
    c = Cable(0.0, 10.0, 20.0, 10.0, area=0.0005)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    assert c._calculated is True
    assert c.tension_max > 0
    assert c.tension_min > 0
    assert c.tension_max >= c.tension_min


def test_cable_tension_unequal_height():
    """Test Cable tension with unequal height anchors."""
    c = Cable(0.0, 10.0, 20.0, 5.0, area=0.0005)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    assert c._calculated is True
    assert c.tension_max > 0


def test_cable_tension_zero_load():
    """Test Cable tension with zero load."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.0)
    
    # With no load, tension should be minimal
    assert c.tension_max >= 0


def test_cable_tension_higher_load():
    """Test Cable tension with higher load."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    c.calculate_geometry()
    
    # Light load
    c.calculate_tension(load_per_length=0.1)
    tension_light = c.tension_max
    
    # Heavy load
    c.calculate_tension(load_per_length=0.5)
    tension_heavy = c.tension_max
    
    assert tension_heavy > tension_light


def test_cable_tension_at_position():
    """Test Cable.get_tension_at()."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    # Tension at mid-span
    tension_mid = c.get_tension_at(10.0)
    assert tension_mid > 0
    
    # Tension at anchor
    tension_anchor = c.get_tension_at(0.0)
    assert tension_anchor > 0
    
    # Tension at mid-span should be minimum (horizontal component only)
    assert tension_mid <= c.tension_max


def test_cable_is_safe():
    """Test Cable safety check."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    is_safe, factor = c.is_safe()
    assert is_safe is True  # Default strength is 1700 kN
    
    # Calculate expected safety factor
    expected_factor = 1700.0 / c.tension_max
    assert abs(factor - expected_factor) < 0.001


def test_cable_is_safe_overloaded():
    """Test Cable safety check when overloaded."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    c.calculate_geometry()
    # Very heavy load to exceed strength
    c.calculate_tension(load_per_length=20.0)
    
    is_safe, factor = c.is_safe()
    assert is_safe is False
    assert factor < 1.0


def test_cable_parabolic_y():
    """Test Cable.get_parabolic_y()."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    c.calculate_geometry()
    
    # At anchor positions
    y1 = c.get_parabolic_y(0.0)
    y2 = c.get_parabolic_y(20.0)
    
    assert abs(y1 - 10.0) < 0.01
    assert abs(y2 - 10.0) < 0.01
    
    # Mid-span should be lower (sag)
    y_mid = c.get_parabolic_y(10.0)
    assert y_mid < 10.0


def test_cable_str_equal_height():
    """Test Cable string representation with equal height anchors."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    s = str(c)
    assert "Cable:" in s
    assert "(0.0, 10.0)" in s
    assert "(20.0, 10.0)" in s
    assert "Length:" in s
    assert "Sag:" in s
    assert "Tension:" in s


def test_cable_str_unequal_height():
    """Test Cable string representation with unequal height anchors."""
    c = Cable(0.0, 10.0, 20.0, 5.0)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    s = str(c)
    assert "Cable:" in s
    assert "(0.0, 10.0)" in s
    assert "(20.0, 5.0)" in s


def test_cable_properties():
    """Test Cable property getters."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    
    assert c.x1 == 0.0
    assert c.y1 == 10.0
    assert c.x2 == 20.0
    assert c.y2 == 10.0
    
    c.calculate_geometry()
    assert c.length > 0
    assert c.sag >= 0
    
    c.calculate_tension(load_per_length=0.1)
    assert c.tension_max > 0
    assert c.tension_min >= 0
    assert c.tension > 0


def test_cable_material_defaults():
    """Test Cable default material."""
    c = Cable(0.0, 10.0, 20.0, 10.0)
    
    assert c.material.strength == 1700.0
    assert c.material.density == 7850.0
    assert c.material.elasticity == 200.0


def test_cable_weak_material():
    """Test Cable with weaker material."""
    weak_mat = Material(strength=100.0, density=7000.0, elasticity=150.0)
    c = Cable(0.0, 10.0, 20.0, 10.0, material=weak_mat)
    
    assert c.material.strength == 100.0
    
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    is_safe, factor = c.is_safe()
    assert is_safe is False  # Should be unsafe with weak material


def test_cable_long_span():
    """Test Cable with long span."""
    c = Cable(0.0, 50.0, 100.0, 50.0)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    assert c.length > 50.0
    assert c.tension_max > 0


def test_cable_short_span():
    """Test Cable with short span."""
    c = Cable(0.0, 10.0, 5.0, 10.0)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    assert c.length < 10.0


def test_cable_steep_angle():
    """Test Cable with steep angle."""
    c = Cable(0.0, 0.0, 5.0, 20.0)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    assert c.length > 20.0
    assert c.sag > 0


def test_cable_horizontal():
    """Test Cable that is perfectly horizontal."""
    c = Cable(0.0, 10.0, 50.0, 10.0)
    c.calculate_geometry()
    c.calculate_tension(load_per_length=0.1)
    
    # Should have reasonable tension
    assert c.tension_max > 0
    assert c.tension_min > 0

"""Tests for truss system."""

import pytest
from bridge.truss import TrussNode, Material, TrussElement, SimpleTruss


def test_truss_node_position():
    """Test TrussNode position."""
    n = TrussNode(3.0, 4.0)
    assert n.x == 3.0
    assert n.y == 4.0
    assert n.position == (3.0, 4.0)


def test_truss_node_distance():
    """Test TrussNode distance calculation."""
    n1 = TrussNode(0.0, 0.0)
    n2 = TrussNode(3.0, 4.0)
    dist = n1.distance_to(n2)
    assert abs(dist - 5.0) < 0.001  # Pythagorean: 3-4-5 triangle


def test_truss_node_str():
    """Test TrussNode string representation."""
    n = TrussNode(1.0, 2.0)
    s = str(n)
    assert "Node" in s
    assert "x=1.0" in s
    assert "y=2.0" in s


def test_material_properties():
    """Test Material class."""
    m = Material(strength=250.0, density=7850.0, elasticity=200.0)
    assert m.strength == 250.0
    assert m.density == 7850.0
    assert m.elasticity == 200.0


def test_material_str():
    """Test Material string representation."""
    m = Material(300.0, 8000.0, 210.0)
    s = str(m)
    assert "strength=300.0" in s
    assert "density=8000.0" in s
    assert "elasticity=210.0" in s


def test_truss_element_length():
    """Test TrussElement length calculation."""
    n1 = TrussNode(0.0, 0.0)
    n2 = TrussNode(3.0, 4.0)
    elem = TrussElement(n1, n2)
    assert abs(elem.length - 5.0) < 0.001


def test_truss_element_area():
    """Test TrussElement area."""
    n1 = TrussNode(0.0, 0.0)
    n2 = TrussNode(10.0, 0.0)
    elem = TrussElement(n1, n2, area=0.02)
    assert elem.area == 0.02


def test_truss_element_str():
    """Test TrussElement string representation."""
    n1 = TrussNode(0.0, 0.0)
    n2 = TrussNode(3.0, 4.0)
    elem = TrussElement(n1, n2)
    s = str(elem)
    assert "Element" in s
    assert "L=5.00" in s
    assert "A=0.0100" in s


def test_truss_element_stress():
    """Test TrussElement stress calculation."""
    n1 = TrussNode(0.0, 0.0)
    n2 = TrussNode(10.0, 0.0)
    elem = TrussElement(n1, n2, area=0.01)
    elem.force = 10000.0  # 10 kN tension
    
    stress = elem.stress
    # stress = force / area in MPa = 10000 N / 0.01 m² / 1e6 = 1.0 MPa
    assert abs(stress - 1.0) < 0.001


def test_truss_element_strain():
    """Test TrussElement strain calculation."""
    n1 = TrussNode(0.0, 0.0)
    n2 = TrussNode(10.0, 0.0)
    elem = TrussElement(n1, n2, area=0.01)
    elem.force = 10000.0  # 10 kN tension
    
    strain = elem.strain
    # strain = stress / E = 1.0 MPa / 200 GPa = 1e6 / (200e9) = 5e-6
    expected = 1.0 / (200.0 * 1000.0)  # 1 MPa / 200 GPa
    assert abs(strain - expected) < 1e-10


def test_truss_element_check_safety():
    """Test TrussElement safety check."""
    n1 = TrussNode(0.0, 0.0)
    n2 = TrussNode(10.0, 0.0)
    elem = TrussElement(n1, n2, area=0.01)
    elem.force = 10000.0  # 10 kN tension
    
    is_safe, factor = elem.check_safety()
    # stress = 1 MPa, strength = 250 MPa, so safe with factor 250
    assert is_safe is True
    assert abs(factor - 250.0) < 0.001


def test_truss_element_compression():
    """Test TrussElement under compression."""
    n1 = TrussNode(0.0, 0.0)
    n2 = TrussNode(10.0, 0.0)
    elem = TrussElement(n1, n2, area=0.01)
    elem.force = -5000.0  # 5 kN compression
    
    stress = elem.stress
    assert abs(stress - (-0.5)) < 0.001  # negative = compression


def test_simple_truss_creation():
    """Test SimpleTruss creation."""
    truss = SimpleTruss()
    assert len(truss.nodes) == 0
    assert len(truss.elements) == 0
    
    # Add nodes
    n0 = truss.add_node(0.0, 0.0)
    n1 = truss.add_node(10.0, 0.0)
    n2 = truss.add_node(5.0, 5.0)
    
    assert len(truss.nodes) == 3
    
    # Add elements
    e0 = truss.add_element(n0, n1)
    e1 = truss.add_element(n0, n2)
    e2 = truss.add_element(n1, n2)
    
    assert len(truss.elements) == 3


def test_simple_truss_str():
    """Test SimpleTruss string representation."""
    truss = SimpleTruss()
    n0 = truss.add_node(0.0, 0.0)
    n1 = truss.add_node(10.0, 0.0)
    truss.add_element(n0, n1)
    
    s = str(truss)
    assert "Truss:" in s
    assert "Nodes: 2" in s
    assert "Elements: 1" in s


def test_simple_truss_analyze():
    """Test SimpleTruss analysis."""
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
    
    # Check that forces were calculated
    # Element 2 (diagonal) should be in compression
    # Element 0 and 1 (bottom) should be in tension
    assert e2.force < 0  # compression
    assert e0.force > 0  # tension
    assert e1.force > 0  # tension
def test_simple_truss_analyze_no_load():
    """Test SimpleTruss analysis with no load."""
    truss = SimpleTruss()
    
    n0 = truss.add_node(0.0, 0.0)
    n1 = truss.add_node(10.0, 0.0)
    n2 = truss.add_node(5.0, 5.0)
    
    e0 = truss.add_element(n0, n1, 0.01)
    e1 = truss.add_element(n0, n2, 0.01)
    e2 = truss.add_element(n1, n2, 0.01)
    
    loads = {}  # No loads
    
    truss.analyze(loads)
    
    # With no load, all forces should be zero
    assert abs(e0.force) < 0.001
    assert abs(e1.force) < 0.001
    assert abs(e2.force) < 0.001


def test_simple_truss_get_element_force():
    """Test SimpleTruss.get_element_force()."""
    truss = SimpleTruss()
    n0 = truss.add_node(0.0, 0.0)
    n1 = truss.add_node(10.0, 0.0)
    e0 = truss.add_element(n0, n1)
    
    # Add more elements
    n2 = truss.add_node(5.0, 5.0)
    e1 = truss.add_element(n0, n2)
    e2 = truss.add_element(n1, n2)
    
    # Get force from element 0
    force = truss.get_element_force(0)
    assert force == e0.force
    
    # Invalid index should return 0
    force_invalid = truss.get_element_force(10)
    assert force_invalid == 0.0

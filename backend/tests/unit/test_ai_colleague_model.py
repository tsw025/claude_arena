"""Unit tests for AIColleague model."""
import pytest
from src.models.ai_colleague import (
    AIColleague,
    AIColleagueState,
    create_random_colleague,
    COLLEAGUE_NAMES
)


class TestAIColleague:
    """Test AIColleague Pydantic model."""

    def test_valid_colleague_creation(self):
        """Test creating a valid AI colleague."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=50,
            state=AIColleagueState.NORMAL
        )

        assert colleague.id == "akalanka"
        assert colleague.name == "akalanka"
        assert colleague.base_hp == 100
        assert colleague.current_hp == 100
        assert colleague.state == AIColleagueState.NORMAL

    def test_id_must_match_name(self):
        """Test that ID must match name for simplicity."""
        with pytest.raises(ValueError, match="ID must match colleague name"):
            AIColleague(
                id="different_id",
                name="akalanka",
                base_hp=100,
                base_attack=20,
                base_defense=10,
                current_hp=100,
                current_stamina=50
            )

    def test_current_hp_cannot_exceed_base(self):
        """Test that current HP cannot exceed base HP."""
        with pytest.raises(ValueError, match="Current HP cannot exceed base HP"):
            AIColleague(
                id="akalanka",
                name="akalanka",
                base_hp=100,
                base_attack=20,
                base_defense=10,
                current_hp=150,  # Invalid: exceeds base_hp
                current_stamina=50
            )

    def test_reset_for_battle(self):
        """Test resetting colleague stats for battle."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=50,
            current_stamina=20,
            state=AIColleagueState.DEFEATED
        )

        colleague.reset_for_battle()

        assert colleague.current_hp == colleague.base_hp
        assert colleague.current_stamina == 50
        assert colleague.state == AIColleagueState.NORMAL

    def test_take_damage(self):
        """Test damage calculation with defense."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=50
        )

        # Attack with 25 damage against 10 defense = 15 actual damage
        actual_damage = colleague.take_damage(25)

        assert actual_damage == 15
        assert colleague.current_hp == 85

    def test_minimum_damage(self):
        """Test that minimum damage is always 1."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=20,  # High defense
            current_hp=100,
            current_stamina=50
        )

        # Attack with 5 damage against 20 defense = should be 1 minimum
        actual_damage = colleague.take_damage(5)

        assert actual_damage == 1
        assert colleague.current_hp == 99

    def test_defeat_on_zero_hp(self):
        """Test colleague is marked defeated when HP reaches 0."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=0,
            current_hp=10,
            current_stamina=50
        )

        colleague.take_damage(15)

        assert colleague.current_hp == 0
        assert colleague.state == AIColleagueState.DEFEATED
        assert colleague.is_defeated()

    def test_can_attack_with_stamina(self):
        """Test attack availability based on stamina."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=50
        )

        assert colleague.can_attack()

        # Reduce stamina below threshold
        colleague.current_stamina = 5
        assert not colleague.can_attack()

    def test_perform_attack(self):
        """Test performing an attack action."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=50
        )

        damage = colleague.perform_attack()

        assert damage == 20
        assert colleague.current_stamina == 40  # Reduced by 10

    def test_perform_attack_without_stamina(self):
        """Test attacking without sufficient stamina."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=5  # Insufficient
        )

        damage = colleague.perform_attack()

        assert damage == 0
        assert colleague.current_stamina == 5  # Unchanged

    def test_restore_stamina(self):
        """Test stamina restoration."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=20
        )

        colleague.restore_stamina(10)
        assert colleague.current_stamina == 30

        # Test max stamina cap
        colleague.restore_stamina(25)
        assert colleague.current_stamina == 50  # Capped at maximum

    def test_set_victorious(self):
        """Test marking colleague as victorious."""
        colleague = AIColleague(
            id="akalanka",
            name="akalanka",
            base_hp=100,
            base_attack=20,
            base_defense=10,
            current_hp=100,
            current_stamina=50
        )

        colleague.set_victorious()
        assert colleague.state == AIColleagueState.VICTORIOUS


class TestCreateRandomColleague:
    """Test random colleague creation function."""

    def test_create_random_colleague(self):
        """Test creating colleague with randomized stats."""
        colleague = create_random_colleague("akalanka")

        assert colleague.id == "akalanka"
        assert colleague.name == "akalanka"
        assert 90 <= colleague.base_hp <= 110
        assert 18 <= colleague.base_attack <= 25
        assert 5 <= colleague.base_defense <= 15
        assert colleague.current_stamina == 50
        assert colleague.state == AIColleagueState.NORMAL

    def test_invalid_colleague_name(self):
        """Test creating colleague with invalid name."""
        with pytest.raises(ValueError, match="Invalid colleague name"):
            create_random_colleague("invalid_name")

    def test_all_colleague_names_valid(self):
        """Test that all predefined names can create colleagues."""
        for name in COLLEAGUE_NAMES:
            colleague = create_random_colleague(name)
            assert colleague.name == name
            assert colleague.id == name
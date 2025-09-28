"""Contract tests for battle detail API endpoint."""
import pytest
from httpx import AsyncClient


class TestBattleDetailAPI:
    """Test contract for GET /battles/{battle_id}."""

    @pytest.mark.asyncio
    async def test_battle_detail_response_structure(self):
        """Test that battle detail returns correct structure."""
        # This test will fail until implementation exists
        # First get a battle ID from tournament overview
        async with AsyncClient(base_url="http://localhost:8000") as client:
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()

            # Get first quarterfinal battle ID
            battles = tournament_data["tournament"]["battles"]["quarterfinals"]
            battle_id = battles[0]["id"]

            # Test battle detail endpoint
            response = await client.get(f"/battles/{battle_id}")

            # Test HTTP status
            assert response.status_code == 200

            # Test response structure
            data = response.json()
            assert "battle" in data
            assert "_links" in data

            # Test battle structure
            battle = data["battle"]
            assert "id" in battle
            assert "round" in battle
            assert "position" in battle
            assert "colleague_1" in battle
            assert "colleague_2" in battle
            assert "status" in battle
            assert "winner" in battle
            assert "battle_log" in battle
            assert "created_at" in battle

            # Test battle constraints
            assert battle["status"] in ["pending", "in_progress", "completed"]
            assert battle["round"] in ["quarterfinals", "semifinals", "finals"]
            assert isinstance(battle["position"], int)
            assert battle["position"] >= 0

            # Test colleagues are different
            assert battle["colleague_1"]["id"] != battle["colleague_2"]["id"]

    @pytest.mark.asyncio
    async def test_battle_detail_colleague_structure(self):
        """Test that battle colleagues have correct structure."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Get battle ID
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Test battle detail
            response = await client.get(f"/battles/{battle_id}")
            data = response.json()
            battle = data["battle"]

            # Test both colleagues
            for colleague_key in ["colleague_1", "colleague_2"]:
                colleague = battle[colleague_key]
                assert "id" in colleague
                assert "name" in colleague
                assert "base_hp" in colleague
                assert "base_attack" in colleague
                assert "base_defense" in colleague
                assert "current_hp" in colleague
                assert "current_stamina" in colleague
                assert "state" in colleague

                # Test value constraints
                assert colleague["base_hp"] > 0
                assert colleague["base_attack"] >= 0
                assert colleague["base_defense"] >= 0
                assert colleague["current_hp"] >= 0
                assert colleague["current_stamina"] >= 0
                assert colleague["state"] in ["normal", "victorious", "defeated"]

    @pytest.mark.asyncio
    async def test_battle_detail_hateoas_links(self):
        """Test that battle detail includes correct HATEOAS links."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Get battle ID
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Test battle detail
            response = await client.get(f"/battles/{battle_id}")
            data = response.json()

            # Test HATEOAS links
            links = data["_links"]
            assert "self" in links
            assert "tournament" in links
            assert "status" in links

            # Test link structure
            assert links["self"]["href"] == f"/battles/{battle_id}"
            assert links["tournament"]["href"] == "/"
            assert links["status"]["href"] == f"/battles/{battle_id}/status"

            # Test conditional start link
            battle = data["battle"]
            if battle["status"] == "pending":
                assert "start" in links
                assert links["start"]["href"] == f"/battles/{battle_id}/start"
                assert links["start"]["method"] == "POST"
            else:
                # If battle is not pending, start link should not be present
                assert "start" not in links

    @pytest.mark.asyncio
    async def test_battle_detail_battle_log_structure(self):
        """Test that battle log has correct structure."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Get battle ID
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Test battle detail
            response = await client.get(f"/battles/{battle_id}")
            data = response.json()
            battle = data["battle"]

            # Test battle log structure
            battle_log = battle["battle_log"]
            assert isinstance(battle_log, list)

            # If battle has events, test structure
            for event in battle_log:
                assert "id" in event
                assert "battle_id" in event
                assert "sequence" in event
                assert "actor" in event
                assert "action_type" in event
                assert "value" in event
                assert "result_hp" in event
                assert "result_stamina" in event
                assert "timestamp" in event

                # Test constraints
                assert event["battle_id"] == battle_id
                assert event["sequence"] >= 0
                assert event["value"] >= 0
                assert event["result_hp"] >= 0
                assert event["result_stamina"] >= 0
                assert event["action_type"] in ["attack", "defend", "take_damage", "stamina_change"]

    @pytest.mark.asyncio
    async def test_battle_not_found(self):
        """Test that non-existent battle returns 404."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            response = await client.get("/battles/nonexistent_battle")
            assert response.status_code == 404
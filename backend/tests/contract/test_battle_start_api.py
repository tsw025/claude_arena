"""Contract tests for battle start API endpoint."""
import pytest
from httpx import AsyncClient


class TestBattleStartAPI:
    """Test contract for POST /battles/{battle_id}/start."""

    @pytest.mark.asyncio
    async def test_battle_start_success(self):
        """Test that battle start returns correct response structure."""
        # This test will fail until implementation exists
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Get a pending battle ID
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battles = tournament_data["tournament"]["battles"]["quarterfinals"]

            # Find a pending battle
            pending_battle = None
            for battle in battles:
                if battle["status"] == "pending":
                    pending_battle = battle
                    break

            assert pending_battle is not None, "No pending battle found for testing"
            battle_id = pending_battle["id"]

            # Start the battle
            response = await client.post(f"/battles/{battle_id}/start")

            # Test HTTP status
            assert response.status_code == 200

            # Test response structure
            data = response.json()
            assert "battle" in data
            assert "_links" in data

            # Test battle structure after start
            battle = data["battle"]
            assert battle["id"] == battle_id
            assert battle["status"] in ["in_progress", "completed"]  # May complete immediately

            # Test that colleagues have valid stats
            colleague1 = battle["colleague_1"]
            colleague2 = battle["colleague_2"]

            for colleague in [colleague1, colleague2]:
                assert colleague["current_hp"] >= 0
                assert colleague["current_stamina"] >= 0
                # At least one should have current_hp set to base_hp initially
                assert colleague["current_hp"] <= colleague["base_hp"]

            # Test battle log started
            assert isinstance(battle["battle_log"], list)
            if battle["status"] == "completed":
                assert len(battle["battle_log"]) > 0
                # Test winner is set
                assert battle["winner"] is not None
                assert battle["winner"]["id"] in [colleague1["id"], colleague2["id"]]

    @pytest.mark.asyncio
    async def test_battle_start_hateoas_links(self):
        """Test that battle start response has correct HATEOAS links."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament to ensure pending battles
            await client.post("/tournament/reset")

            # Get a pending battle
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Start the battle
            response = await client.post(f"/battles/{battle_id}/start")
            data = response.json()

            # Test HATEOAS links
            links = data["_links"]
            assert "self" in links
            assert "tournament" in links
            assert "status" in links

            # Start link should not be present after starting
            assert "start" not in links

            # Test link hrefs
            assert links["self"]["href"] == f"/battles/{battle_id}"
            assert links["tournament"]["href"] == "/"
            assert links["status"]["href"] == f"/battles/{battle_id}/status"

    @pytest.mark.asyncio
    async def test_battle_start_already_started(self):
        """Test that starting already started battle returns 400."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            await client.post("/tournament/reset")

            # Get and start a battle
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Start battle first time
            first_response = await client.post(f"/battles/{battle_id}/start")
            assert first_response.status_code == 200

            # Try to start same battle again
            second_response = await client.post(f"/battles/{battle_id}/start")
            assert second_response.status_code == 400

            # Test error structure
            error_data = second_response.json()
            assert "detail" in error_data or "message" in error_data

    @pytest.mark.asyncio
    async def test_battle_start_not_found(self):
        """Test that starting non-existent battle returns 404."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            response = await client.post("/battles/nonexistent_battle/start")
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_battle_progression_after_start(self):
        """Test that battle progresses correctly after start."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            await client.post("/tournament/reset")

            # Get a pending battle
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Start the battle
            response = await client.post(f"/battles/{battle_id}/start")
            data = response.json()
            battle = data["battle"]

            if battle["status"] == "completed":
                # Battle completed immediately - test winner determination
                assert battle["winner"] is not None
                winner_id = battle["winner"]["id"]
                loser_id = (
                    battle["colleague_2"]["id"]
                    if winner_id == battle["colleague_1"]["id"]
                    else battle["colleague_1"]["id"]
                )

                # Test state changes
                for colleague in [battle["colleague_1"], battle["colleague_2"]]:
                    if colleague["id"] == winner_id:
                        assert colleague["state"] == "victorious"
                        assert colleague["current_hp"] > 0
                    else:
                        assert colleague["state"] == "defeated"
                        assert colleague["current_hp"] == 0

                # Test battle completion timestamp
                assert battle["completed_at"] is not None

            else:
                # Battle still in progress
                assert battle["status"] == "in_progress"
                assert battle["winner"] is None
                assert battle["completed_at"] is None

                # Both colleagues should still have HP > 0
                assert battle["colleague_1"]["current_hp"] > 0
                assert battle["colleague_2"]["current_hp"] > 0
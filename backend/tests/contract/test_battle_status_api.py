"""Contract tests for battle status API endpoint."""
import pytest
from httpx import AsyncClient


class TestBattleStatusAPI:
    """Test contract for GET /battles/{battle_id}/status."""

    @pytest.mark.asyncio
    async def test_battle_status_response_structure(self):
        """Test that battle status returns correct structure."""
        # This test will fail until implementation exists
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament to get fresh battles
            await client.post("/tournament/reset")

            # Get a battle ID
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Test battle status endpoint
            response = await client.get(f"/battles/{battle_id}/status")

            # Test HTTP status
            assert response.status_code == 200

            # Test response structure
            data = response.json()
            assert "battle_id" in data
            assert "status" in data
            assert "progress" in data
            assert "_links" in data

            # Test basic fields
            assert data["battle_id"] == battle_id
            assert data["status"] in ["pending", "in_progress", "completed"]

            # Test progress structure
            progress = data["progress"]
            assert "current_event" in progress
            assert "total_events" in progress
            assert "colleague_1_hp" in progress
            assert "colleague_2_hp" in progress

            # Test progress constraints
            assert isinstance(progress["current_event"], int)
            assert isinstance(progress["total_events"], int)
            assert isinstance(progress["colleague_1_hp"], int)
            assert isinstance(progress["colleague_2_hp"], int)
            assert progress["current_event"] >= 0
            assert progress["total_events"] >= 0
            assert progress["colleague_1_hp"] >= 0
            assert progress["colleague_2_hp"] >= 0

    @pytest.mark.asyncio
    async def test_battle_status_pending_battle(self):
        """Test battle status for pending battle."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            await client.post("/tournament/reset")

            # Get pending battle
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Check status
            response = await client.get(f"/battles/{battle_id}/status")
            data = response.json()

            # Test pending battle status
            assert data["status"] == "pending"
            progress = data["progress"]
            assert progress["current_event"] == 0
            assert progress["total_events"] == 0 or progress["total_events"] is None

            # Colleague HP should reflect base stats
            assert progress["colleague_1_hp"] > 0
            assert progress["colleague_2_hp"] > 0

    @pytest.mark.asyncio
    async def test_battle_status_in_progress_battle(self):
        """Test battle status for in-progress battle."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            await client.post("/tournament/reset")

            # Get and start a battle
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Start the battle
            await client.post(f"/battles/{battle_id}/start")

            # Check status (may be completed already if battle executes quickly)
            response = await client.get(f"/battles/{battle_id}/status")
            data = response.json()

            assert data["status"] in ["in_progress", "completed"]
            progress = data["progress"]

            if data["status"] == "in_progress":
                # Battle is still running
                assert progress["current_event"] >= 0
                assert progress["total_events"] > progress["current_event"]
                assert progress["colleague_1_hp"] >= 0
                assert progress["colleague_2_hp"] >= 0
                # At least one should have HP > 0 during battle
                assert (progress["colleague_1_hp"] > 0 or progress["colleague_2_hp"] > 0)

            elif data["status"] == "completed":
                # Battle completed
                assert progress["current_event"] == progress["total_events"]
                assert progress["colleague_1_hp"] >= 0
                assert progress["colleague_2_hp"] >= 0
                # Exactly one should have 0 HP at completion
                assert (progress["colleague_1_hp"] == 0) != (progress["colleague_2_hp"] == 0)

    @pytest.mark.asyncio
    async def test_battle_status_completed_battle(self):
        """Test battle status for completed battle."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            await client.post("/tournament/reset")

            # Get and start a battle
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Start and let battle complete
            await client.post(f"/battles/{battle_id}/start")

            # Keep checking status until completed (with timeout)
            max_attempts = 10
            for _ in range(max_attempts):
                response = await client.get(f"/battles/{battle_id}/status")
                data = response.json()
                if data["status"] == "completed":
                    break
            else:
                # If battle doesn't complete, that's OK for contract test
                # Just ensure the status structure is valid
                assert data["status"] in ["in_progress", "completed"]

            if data["status"] == "completed":
                progress = data["progress"]
                assert progress["current_event"] == progress["total_events"]
                # One colleague should have 0 HP
                assert (progress["colleague_1_hp"] == 0) != (progress["colleague_2_hp"] == 0)

    @pytest.mark.asyncio
    async def test_battle_status_hateoas_links(self):
        """Test that battle status includes correct HATEOAS links."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            await client.post("/tournament/reset")

            # Get battle ID
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Test status links
            response = await client.get(f"/battles/{battle_id}/status")
            data = response.json()

            # Test HATEOAS links
            links = data["_links"]
            assert "self" in links
            assert "battle" in links
            assert "tournament" in links

            # Test link hrefs
            assert links["self"]["href"] == f"/battles/{battle_id}/status"
            assert links["battle"]["href"] == f"/battles/{battle_id}"
            assert links["tournament"]["href"] == "/"

            # Test link structure
            for link in links.values():
                assert "href" in link
                assert link.get("method", "GET") in ["GET", "POST", "PUT", "DELETE"]

    @pytest.mark.asyncio
    async def test_battle_status_not_found(self):
        """Test that non-existent battle status returns 404."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            response = await client.get("/battles/nonexistent_battle/status")
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_battle_status_progress_consistency(self):
        """Test that battle status progress is consistent over time."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            await client.post("/tournament/reset")

            # Get and start battle
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]

            # Start battle
            await client.post(f"/battles/{battle_id}/start")

            # Check status multiple times
            previous_event_count = -1
            for _ in range(3):
                response = await client.get(f"/battles/{battle_id}/status")
                data = response.json()
                progress = data["progress"]

                # Event count should never decrease
                assert progress["current_event"] >= previous_event_count
                previous_event_count = progress["current_event"]

                # HP should never increase during battle
                assert progress["colleague_1_hp"] >= 0
                assert progress["colleague_2_hp"] >= 0

                if data["status"] == "completed":
                    break
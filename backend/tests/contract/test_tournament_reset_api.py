"""Contract tests for tournament reset API endpoint."""
import pytest
from httpx import AsyncClient


class TestTournamentResetAPI:
    """Test contract for POST /tournament/reset."""

    @pytest.mark.asyncio
    async def test_tournament_reset_response_structure(self):
        """Test that tournament reset returns correct structure."""
        # This test will fail until implementation exists
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            response = await client.post("/tournament/reset")

            # Test HTTP status
            assert response.status_code == 200

            # Test response structure (same as tournament overview)
            data = response.json()
            assert "tournament" in data
            assert "_links" in data

            # Test tournament structure
            tournament = data["tournament"]
            assert "id" in tournament
            assert "name" in tournament
            assert "status" in tournament
            assert "current_round" in tournament
            assert "colleagues" in tournament
            assert "battles" in tournament
            assert "winner" in tournament
            assert "created_at" in tournament

            # Test reset state
            assert tournament["status"] in ["setup", "in_progress"]
            assert tournament["current_round"] == "quarterfinals"
            assert tournament["winner"] is None
            assert len(tournament["colleagues"]) == 8

    @pytest.mark.asyncio
    async def test_tournament_reset_fresh_colleagues(self):
        """Test that reset creates fresh colleague selection."""
        valid_names = [
            "akalanka", "deleema", "deshan", "dulaj", "gayan", "hasindu",
            "heshan", "ishan", "krishan", "moiz", "ravindu", "shashika"
        ]

        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Get initial tournament state
            initial_response = await client.get("/")
            initial_data = initial_response.json()
            initial_colleagues = {c["name"] for c in initial_data["tournament"]["colleagues"]}

            # Reset tournament
            reset_response = await client.post("/tournament/reset")
            reset_data = reset_response.json()
            reset_colleagues = reset_data["tournament"]["colleagues"]

            # Test colleague count and validity
            assert len(reset_colleagues) == 8
            reset_names = {c["name"] for c in reset_colleagues}
            assert reset_names.issubset(set(valid_names))

            # All colleagues should be in normal state after reset
            for colleague in reset_colleagues:
                assert colleague["state"] == "normal"
                assert colleague["current_hp"] == colleague["base_hp"]
                assert colleague["current_stamina"] == 50  # Default stamina
                assert colleague["id"] == colleague["name"]

                # Stats should be within expected ranges
                assert 90 <= colleague["base_hp"] <= 110
                assert 15 <= colleague["base_attack"] <= 25
                assert 5 <= colleague["base_defense"] <= 15

    @pytest.mark.asyncio
    async def test_tournament_reset_fresh_battles(self):
        """Test that reset creates fresh battle bracket."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            response = await client.post("/tournament/reset")
            data = response.json()

            battles = data["tournament"]["battles"]

            # Test quarterfinals (4 battles)
            quarterfinals = battles["quarterfinals"]
            assert len(quarterfinals) == 4

            for i, battle in enumerate(quarterfinals):
                assert battle["round"] == "quarterfinals"
                assert battle["position"] == i
                assert battle["status"] == "pending"
                assert battle["winner"] is None
                assert battle["completed_at"] is None
                assert len(battle["battle_log"]) == 0

                # Test colleague assignment
                assert battle["colleague_1"]["id"] != battle["colleague_2"]["id"]
                assert battle["colleague_1"]["state"] == "normal"
                assert battle["colleague_2"]["state"] == "normal"

            # Test semifinals (2 battles with placeholder colleagues)
            semifinals = battles["semifinals"]
            assert len(semifinals) == 2

            for i, battle in enumerate(semifinals):
                assert battle["round"] == "semifinals"
                assert battle["position"] == i
                assert battle["status"] == "pending"

            # Test finals (1 battle with placeholder colleagues)
            finals = battles["finals"]
            assert len(finals) == 1
            assert finals[0]["round"] == "finals"
            assert finals[0]["position"] == 0
            assert finals[0]["status"] == "pending"

    @pytest.mark.asyncio
    async def test_tournament_reset_hateoas_links(self):
        """Test that reset response includes correct HATEOAS links."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset tournament
            response = await client.post("/tournament/reset")
            data = response.json()

            # Test HATEOAS links
            links = data["_links"]
            assert "self" in links
            assert "battles" in links
            assert "available_battles" in links
            assert "reset" in links

            # Test available battles (should have 4 quarterfinals)
            available_battles = links["available_battles"]
            assert len(available_battles) == 4

            for battle_link in available_battles:
                assert "href" in battle_link
                assert battle_link["href"].startswith("/battles/")
                # Each available battle should implicitly support start action

            # Test reset link
            reset_link = links["reset"]
            assert reset_link["href"] == "/tournament/reset"
            assert reset_link["method"] == "POST"

    @pytest.mark.asyncio
    async def test_tournament_reset_clears_progress(self):
        """Test that reset clears any existing tournament progress."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Reset to ensure fresh state
            await client.post("/tournament/reset")

            # Get a battle and start it
            tournament_response = await client.get("/")
            tournament_data = tournament_response.json()
            battle_id = tournament_data["tournament"]["battles"]["quarterfinals"][0]["id"]
            await client.post(f"/battles/{battle_id}/start")

            # Verify battle is started
            battle_response = await client.get(f"/battles/{battle_id}")
            battle_data = battle_response.json()
            assert battle_data["battle"]["status"] in ["in_progress", "completed"]

            # Reset tournament again
            reset_response = await client.post("/tournament/reset")
            reset_data = reset_response.json()

            # Verify all battles are pending again
            new_battles = reset_data["tournament"]["battles"]
            for battle in new_battles["quarterfinals"]:
                assert battle["status"] == "pending"
                assert battle["winner"] is None
                assert len(battle["battle_log"]) == 0

            # Verify tournament is in initial state
            tournament = reset_data["tournament"]
            assert tournament["current_round"] == "quarterfinals"
            assert tournament["winner"] is None

    @pytest.mark.asyncio
    async def test_tournament_reset_new_id(self):
        """Test that reset creates tournament with new ID."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            # Get initial tournament ID
            initial_response = await client.get("/")
            initial_data = initial_response.json()
            initial_id = initial_data["tournament"]["id"]

            # Reset tournament
            reset_response = await client.post("/tournament/reset")
            reset_data = reset_response.json()
            reset_id = reset_data["tournament"]["id"]

            # Tournament should have a new ID after reset
            assert reset_id != initial_id

    @pytest.mark.asyncio
    async def test_tournament_reset_multiple_times(self):
        """Test that multiple resets work correctly."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            tournament_ids = []

            # Reset multiple times
            for _ in range(3):
                response = await client.post("/tournament/reset")
                data = response.json()
                tournament = data["tournament"]

                # Each reset should create valid tournament
                assert tournament["status"] in ["setup", "in_progress"]
                assert tournament["current_round"] == "quarterfinals"
                assert len(tournament["colleagues"]) == 8
                assert len(tournament["battles"]["quarterfinals"]) == 4

                tournament_ids.append(tournament["id"])

            # All tournament IDs should be unique
            assert len(set(tournament_ids)) == len(tournament_ids)
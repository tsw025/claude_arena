"""Contract tests for tournament overview API endpoint."""
import pytest
from httpx import AsyncClient


class TestTournamentOverviewAPI:
    """Test contract for GET / (tournament overview)."""

    @pytest.mark.asyncio
    async def test_tournament_overview_response_structure(self):
        """Test that tournament overview returns correct structure."""
        # This test will fail until implementation exists
        async with AsyncClient(base_url="http://localhost:8000") as client:
            response = await client.get("/")

            # Test HTTP status
            assert response.status_code == 200

            # Test response structure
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

            # Test tournament constraints
            assert len(tournament["colleagues"]) == 8
            assert tournament["status"] in ["setup", "in_progress", "completed"]
            assert tournament["current_round"] in ["quarterfinals", "semifinals", "finals"]

            # Test battles structure
            battles = tournament["battles"]
            assert "quarterfinals" in battles
            assert "semifinals" in battles
            assert "finals" in battles

            # Test HATEOAS links
            links = data["_links"]
            assert "self" in links
            assert "battles" in links
            assert "available_battles" in links
            assert "reset" in links

            # Test link structure
            for link_name, link in links.items():
                if isinstance(link, dict):
                    assert "href" in link
                elif isinstance(link, list):
                    for item in link:
                        assert "href" in item

    @pytest.mark.asyncio
    async def test_tournament_colleague_names_validation(self):
        """Test that tournament uses valid colleague names."""
        valid_names = [
            "akalanka", "deleema", "deshan", "dulaj", "gayan", "hasindu",
            "heshan", "ishan", "krishan", "moiz", "ravindu", "shashika"
        ]

        async with AsyncClient(base_url="http://localhost:8000") as client:
            response = await client.get("/")
            data = response.json()

            colleagues = data["tournament"]["colleagues"]
            for colleague in colleagues:
                assert colleague["name"] in valid_names
                assert colleague["id"] == colleague["name"]
                assert colleague["state"] in ["normal", "victorious", "defeated"]
                assert colleague["base_hp"] > 0
                assert colleague["base_attack"] >= 0
                assert colleague["base_defense"] >= 0

    @pytest.mark.asyncio
    async def test_tournament_battle_structure(self):
        """Test that battles have correct structure and count."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            response = await client.get("/")
            data = response.json()

            battles = data["tournament"]["battles"]

            # Test quarterfinals (4 battles)
            assert len(battles["quarterfinals"]) == 4
            for i, battle in enumerate(battles["quarterfinals"]):
                assert battle["round"] == "quarterfinals"
                assert battle["position"] == i
                assert battle["status"] in ["pending", "in_progress", "completed"]
                assert "colleague_1" in battle
                assert "colleague_2" in battle

            # Test semifinals (2 battles)
            assert len(battles["semifinals"]) == 2
            for i, battle in enumerate(battles["semifinals"]):
                assert battle["round"] == "semifinals"
                assert battle["position"] == i

            # Test finals (1 battle)
            assert len(battles["finals"]) == 1
            assert battles["finals"][0]["round"] == "finals"
            assert battles["finals"][0]["position"] == 0

    @pytest.mark.asyncio
    async def test_tournament_hateoas_available_actions(self):
        """Test that HATEOAS links reflect tournament state correctly."""
        async with AsyncClient(base_url="http://localhost:8000") as client:
            response = await client.get("/")
            data = response.json()

            tournament = data["tournament"]
            links = data["_links"]

            # If tournament is in progress, should have available battles
            if tournament["status"] == "in_progress":
                assert "available_battles" in links
                available_battles = links["available_battles"]

                # Each available battle should have start action
                for battle_link in available_battles:
                    assert "href" in battle_link
                    assert "method" in battle_link or battle_link.get("method", "GET") == "GET"

            # Reset action should always be available
            reset_link = links["reset"]
            assert reset_link["href"] == "/tournament/reset"
            assert reset_link.get("method", "GET") == "POST"
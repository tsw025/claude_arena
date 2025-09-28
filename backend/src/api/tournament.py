"""Tournament API endpoints for bracket overview and reset."""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any

from ..services.state_manager import tournament_service
from .hateoas import HATEOASBuilder, build_error_response

router = APIRouter()


@router.get("/", response_model=None)
async def get_tournament_overview() -> Dict[str, Any]:
    """
    Get tournament bracket overview with current state.

    Returns the complete tournament state including:
    - 8 participating colleagues
    - Battle bracket (quarterfinals, semifinals, finals)
    - Current round and available actions
    - HATEOAS links for discoverable actions
    """
    try:
        tournament = tournament_service.get_current_tournament()

        # Build HATEOAS links
        links = HATEOASBuilder.build_tournament_links(tournament)

        response = {
            "tournament": tournament.dict(),
            "_links": links
        }

        return response

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=build_error_response(f"Failed to get tournament: {str(e)}", 500)
        )


@router.post("/tournament/reset", response_model=None)
async def reset_tournament() -> Dict[str, Any]:
    """
    Reset tournament with new random 8-player bracket.

    Creates a fresh tournament with:
    - 8 randomly selected colleagues from the pool of 12
    - New quarterfinal matchups
    - Reset battle states and participant stats
    - Fresh tournament ID

    Returns the same structure as tournament overview.
    """
    try:
        tournament = tournament_service.reset_tournament()

        # Build HATEOAS links
        links = HATEOASBuilder.build_tournament_links(tournament)

        response = {
            "tournament": tournament.dict(),
            "_links": links
        }

        return response

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=build_error_response(f"Failed to reset tournament: {str(e)}", 500)
        )
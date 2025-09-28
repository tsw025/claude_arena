"""Battle API endpoints for individual battle management."""
import asyncio
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any

from ..services.state_manager import tournament_service
from ..services.battle_engine import battle_engine
from .hateoas import HATEOASBuilder, build_error_response

router = APIRouter()


@router.get("/battles/{battle_id}", response_model=None)
async def get_battle_details(battle_id: str) -> Dict[str, Any]:
    """
    Get detailed information about a specific battle.

    Returns:
    - Complete battle state (participants, status, events)
    - Battle log with all events for replay
    - HATEOAS links for available actions (start, status, etc.)
    """
    try:
        tournament = tournament_service.get_current_tournament()
        battle = tournament.find_battle(battle_id)

        if not battle:
            raise HTTPException(
                status_code=404,
                detail=build_error_response(f"Battle {battle_id} not found", 404)
            )

        # Build HATEOAS links
        links = HATEOASBuilder.build_battle_links(battle)

        response = {
            "battle": battle.dict(),
            "_links": links
        }

        return response

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=build_error_response(f"Failed to get battle details: {str(e)}", 500)
        )


@router.post("/battles/{battle_id}/start", response_model=None)
async def start_battle(battle_id: str, background_tasks: BackgroundTasks) -> Dict[str, Any]:
    """
    Start an automated battle between two AI colleagues.

    Initiates the battle execution in the background and returns
    the updated battle state. The battle will progress automatically
    until completion.

    Returns the battle state after initiation (may complete immediately
    or show in_progress status).
    """
    try:
        tournament = tournament_service.get_current_tournament()
        battle = tournament.find_battle(battle_id)

        if not battle:
            raise HTTPException(
                status_code=404,
                detail=build_error_response(f"Battle {battle_id} not found", 404)
            )

        if not battle.can_start():
            raise HTTPException(
                status_code=400,
                detail=build_error_response(
                    f"Battle {battle_id} cannot be started (status: {battle.status.value})",
                    400
                )
            )

        # Start battle execution in background
        background_tasks.add_task(execute_battle_async, battle_id)

        # Return immediately with battle starting
        battle.start_battle()
        tournament_service.state_manager.update_tournament(tournament)

        # Build HATEOAS links
        links = HATEOASBuilder.build_battle_links(battle)

        response = {
            "battle": battle.dict(),
            "_links": links
        }

        return response

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=build_error_response(f"Failed to start battle: {str(e)}", 500)
        )


@router.get("/battles/{battle_id}/status", response_model=None)
async def get_battle_status(battle_id: str) -> Dict[str, Any]:
    """
    Get real-time battle status for progress updates.

    Returns:
    - Current battle status (pending/in_progress/completed)
    - Progress information (current event, HP levels)
    - HATEOAS links for related actions

    This endpoint is designed for polling to get live battle updates.
    """
    try:
        tournament = tournament_service.get_current_tournament()
        battle = tournament.find_battle(battle_id)

        if not battle:
            raise HTTPException(
                status_code=404,
                detail=build_error_response(f"Battle {battle_id} not found", 404)
            )

        # Get battle progress
        progress = battle.get_progress()

        # Build HATEOAS links
        links = HATEOASBuilder.build_battle_status_links(battle_id)

        response = {
            "battle_id": battle_id,
            "status": battle.status.value,
            "progress": progress,
            "_links": links
        }

        return response

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=build_error_response(f"Failed to get battle status: {str(e)}", 500)
        )


async def execute_battle_async(battle_id: str) -> None:
    """
    Background task to execute battle asynchronously.

    This function runs the complete battle simulation and updates
    the tournament state when finished.
    """
    try:
        tournament = tournament_service.get_current_tournament()
        battle = tournament.find_battle(battle_id)

        if not battle:
            return

        # Execute the battle (this will complete the battle internally)
        winner = await battle_engine.execute_battle(battle)

        # Check if round should advance after battle completion
        current_round_key = tournament.current_round.value if hasattr(tournament.current_round, 'value') else tournament.current_round
        current_battles = tournament.battles[current_round_key]
        all_complete = all(
            (b.status.value if hasattr(b.status, 'value') else b.status) == "completed"
            for b in current_battles
        )

        if all_complete:
            tournament._advance_to_next_round()

        # Update tournament state manager with the completed battle
        tournament_service.state_manager.update_tournament(tournament)

        print(f"✅ Battle {battle_id} completed! Winner: {winner.name}")
        print(f"Tournament round: {tournament.current_round.value}, Status: {tournament.status.value}")

    except Exception as e:
        # Log error but don't crash the background task
        print(f"❌ Error executing battle {battle_id}: {e}")

        # Try to reset battle to pending state on error
        try:
            tournament = tournament_service.get_current_tournament()
            battle = tournament.find_battle(battle_id)
            if battle:
                battle.status = battle.status.PENDING
                tournament_service.state_manager.update_tournament(tournament)
        except:
            pass  # If we can't reset, that's OK
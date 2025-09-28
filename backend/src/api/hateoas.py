"""HATEOAS links builder for discoverable API actions."""
from typing import Dict, List, Any, Optional

from ..models.tournament import Tournament, TournamentStatus
from ..models.battle import Battle, BattleStatus


class Link:
    """Represents a hypermedia link."""

    def __init__(self, href: str, method: str = "GET", title: Optional[str] = None):
        self.href = href
        self.method = method
        self.title = title

    def to_dict(self) -> Dict[str, str]:
        """Convert link to dictionary format."""
        result = {"href": self.href}
        if self.method != "GET":
            result["method"] = self.method
        if self.title:
            result["title"] = self.title
        return result


class HATEOASBuilder:
    """Builder for HATEOAS links based on application state."""

    @staticmethod
    def build_tournament_links(tournament: Tournament) -> Dict[str, Any]:
        """Build HATEOAS links for tournament response."""
        links = {
            "self": Link("/").to_dict(),
            "reset": Link("/tournament/reset", "POST", "Reset Tournament").to_dict()
        }

        # Battle links - all battles in current round
        current_battles = tournament.battles.get(tournament.current_round.value, [])
        battle_links = []
        available_battle_links = []

        for battle in current_battles:
            battle_link = Link(f"/battles/{battle.id}", "GET", f"View {battle.id}").to_dict()
            battle_links.append(battle_link)

            # Available battles (can be started)
            if battle.status == BattleStatus.PENDING:
                start_link = Link(f"/battles/{battle.id}/start", "POST", f"Start {battle.id}").to_dict()
                available_battle_links.append(start_link)

        links["battles"] = battle_links
        links["available_battles"] = available_battle_links

        return links

    @staticmethod
    def build_battle_links(battle: Battle) -> Dict[str, Any]:
        """Build HATEOAS links for battle response."""
        links = {
            "self": Link(f"/battles/{battle.id}").to_dict(),
            "tournament": Link("/", "GET", "Tournament Overview").to_dict(),
            "status": Link(f"/battles/{battle.id}/status", "GET", "Battle Status").to_dict()
        }

        # Conditional start link
        if battle.status == BattleStatus.PENDING:
            links["start"] = Link(
                f"/battles/{battle.id}/start",
                "POST",
                "Start Battle"
            ).to_dict()

        return links

    @staticmethod
    def build_battle_status_links(battle_id: str) -> Dict[str, Any]:
        """Build HATEOAS links for battle status response."""
        return {
            "self": Link(f"/battles/{battle_id}/status").to_dict(),
            "battle": Link(f"/battles/{battle_id}", "GET", "Battle Details").to_dict(),
            "tournament": Link("/", "GET", "Tournament Overview").to_dict()
        }

    @staticmethod
    def get_available_actions(tournament: Tournament) -> List[str]:
        """Get list of available action names for current tournament state."""
        actions = ["reset"]

        if tournament.status == TournamentStatus.IN_PROGRESS:
            available_battles = tournament.get_available_battles()
            for battle in available_battles:
                actions.append(f"start_battle_{battle.id}")

        return actions

    @staticmethod
    def get_next_actions(tournament: Tournament) -> List[Dict[str, str]]:
        """Get suggested next actions with descriptions."""
        actions = []

        if tournament.status == TournamentStatus.IN_PROGRESS:
            available_battles = tournament.get_available_battles()
            if available_battles:
                for battle in available_battles:
                    actions.append({
                        "action": f"start_battle_{battle.id}",
                        "description": f"Start {battle.round.value} battle: {battle.colleague_1.name} vs {battle.colleague_2.name}",
                        "href": f"/battles/{battle.id}/start",
                        "method": "POST"
                    })
            else:
                # No available battles - check if waiting for current battles to complete
                current_battles = tournament.battles.get(tournament.current_round.value, [])
                in_progress = [b for b in current_battles if b.status == BattleStatus.IN_PROGRESS]
                if in_progress:
                    actions.append({
                        "action": "wait_for_battles",
                        "description": f"Waiting for {len(in_progress)} battle(s) to complete",
                        "href": "/",
                        "method": "GET"
                    })

        elif tournament.status == TournamentStatus.COMPLETED:
            actions.append({
                "action": "view_champion",
                "description": f"Tournament Champion: {tournament.winner.name if tournament.winner else 'Unknown'}",
                "href": "/",
                "method": "GET"
            })

        # Reset is always available
        actions.append({
            "action": "reset_tournament",
            "description": "Start new tournament with different participants",
            "href": "/tournament/reset",
            "method": "POST"
        })

        return actions


def build_error_response(message: str, status_code: int = 400) -> Dict[str, Any]:
    """Build standard error response with HATEOAS links."""
    return {
        "error": {
            "message": message,
            "status_code": status_code
        },
        "_links": {
            "tournament": Link("/", "GET", "Tournament Overview").to_dict(),
            "help": Link("/docs", "GET", "API Documentation").to_dict()
        }
    }
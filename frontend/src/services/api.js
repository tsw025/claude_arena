/**
 * API client for Tournament Bracket Viewer backend
 */

const API_BASE = 'http://localhost:8000';

export class ApiClient {
  async getTournament() {
    const response = await fetch(`${API_BASE}/`);
    if (!response.ok) throw new Error('Failed to fetch tournament');
    return response.json();
  }

  async resetTournament() {
    const response = await fetch(`${API_BASE}/tournament/reset`, {
      method: 'POST',
    });
    if (!response.ok) throw new Error('Failed to reset tournament');
    return response.json();
  }

  async getBattle(battleId) {
    const response = await fetch(`${API_BASE}/battles/${battleId}`);
    if (!response.ok) throw new Error('Failed to fetch battle');
    return response.json();
  }

  async startBattle(battleId) {
    const response = await fetch(`${API_BASE}/battles/${battleId}/start`, {
      method: 'POST',
    });
    if (!response.ok) throw new Error('Failed to start battle');
    return response.json();
  }

  async getBattleStatus(battleId) {
    const response = await fetch(`${API_BASE}/battles/${battleId}/status`);
    if (!response.ok) throw new Error('Failed to fetch battle status');
    return response.json();
  }
}

export const apiClient = new ApiClient();
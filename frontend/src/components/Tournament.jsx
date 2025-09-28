/**
 * Tournament Bracket Component
 * Displays the 8-player elimination bracket
 */

import { useState } from 'react';
import AIColleague from './AIColleague';
import { apiClient } from '../services/api';

export default function Tournament({ tournament, onTournamentUpdate, autoRefresh, onToggleAutoRefresh }) {
  const [loading, setLoading] = useState(false);

  const handleStartBattle = async (battleId) => {
    setLoading(true);
    try {
      await apiClient.startBattle(battleId);
      // Refresh tournament data
      const updated = await apiClient.getTournament();
      onTournamentUpdate(updated);
    } catch (error) {
      console.error('Failed to start battle:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async () => {
    setLoading(true);
    try {
      const updated = await apiClient.resetTournament();
      onTournamentUpdate(updated);
    } catch (error) {
      console.error('Failed to reset tournament:', error);
    } finally {
      setLoading(false);
    }
  };

  const Battle = ({ battle, onStart }) => (
    <div className="border rounded-lg p-4 bg-white shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-4">
          <AIColleague colleague={battle.colleague_1} size="sm" />
          <span className="font-bold text-lg">VS</span>
          <AIColleague colleague={battle.colleague_2} size="sm" />
        </div>
        <div className="text-sm text-gray-500">
          {battle.round} #{battle.position + 1}
        </div>
      </div>

      <div className="flex items-center justify-between">
        <div className="text-sm">
          <div className="font-medium">
            {battle.colleague_1.name} vs {battle.colleague_2.name}
          </div>
          <div className="text-gray-500">Status: {battle.status}</div>
          {battle.winner && (
            <div className="text-green-600 font-medium">
              Winner: {battle.winner.name}
            </div>
          )}
        </div>

        {battle.status === 'pending' && (
          <button
            onClick={() => onStart(battle.id)}
            disabled={loading}
            className="bg-blue-500 text-white px-4 py-2 rounded hover:bg-blue-600 disabled:opacity-50"
          >
            Start Battle
          </button>
        )}
        {battle.status === 'in_progress' && (
          <div className="text-orange-500 animate-pulse">Fighting...</div>
        )}
        {battle.status === 'completed' && (
          <div className="text-green-500">✓ Complete</div>
        )}
      </div>
    </div>
  );

  const Round = ({ title, battles, showEmpty = false }) => (
    <div className="mb-8">
      <h3 className="text-xl font-bold mb-4 text-center">{title}</h3>
      <div className="space-y-4">
        {battles.length > 0 ? (
          battles.map((battle) => (
            <Battle
              key={battle.id}
              battle={battle}
              onStart={handleStartBattle}
            />
          ))
        ) : showEmpty ? (
          <div className="text-gray-400 text-center py-8">
            Waiting for previous round to complete...
          </div>
        ) : null}
      </div>
    </div>
  );

  return (
    <div className="max-w-6xl mx-auto p-6">
      {/* Tournament Header */}
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold mb-2">{tournament.tournament.name}</h1>
        <div className="text-lg text-gray-600">
          Status: {tournament.tournament.status} | Round: {tournament.tournament.current_round}
        </div>
        {tournament.tournament.winner && (
          <div className="text-2xl font-bold text-green-600 mt-2">
            🏆 Champion: {tournament.tournament.winner.name}
          </div>
        )}

        {/* Auto-refresh indicator */}
        <div className="mt-4 flex items-center justify-center gap-4">
          <div className="flex items-center gap-2">
            <span className={`w-2 h-2 rounded-full ${autoRefresh ? 'bg-green-500 animate-pulse' : 'bg-gray-400'}`}></span>
            <span className="text-sm text-gray-600">
              Auto-refresh {autoRefresh ? 'ON' : 'OFF'}
            </span>
          </div>
          <button
            onClick={onToggleAutoRefresh}
            className={`text-xs px-3 py-1 rounded ${
              autoRefresh
                ? 'bg-orange-500 text-white hover:bg-orange-600'
                : 'bg-green-500 text-white hover:bg-green-600'
            }`}
          >
            {autoRefresh ? 'Pause Updates' : 'Resume Updates'}
          </button>
        </div>
      </div>

      {/* Reset Button */}
      <div className="text-center mb-8">
        <button
          onClick={handleReset}
          disabled={loading}
          className="bg-gray-500 text-white px-6 py-2 rounded hover:bg-gray-600 disabled:opacity-50"
        >
          {loading ? 'Loading...' : 'Reset Tournament'}
        </button>
      </div>

      {/* Tournament Bracket */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Quarterfinals */}
        <div>
          <Round
            title="Quarterfinals"
            battles={tournament.tournament.battles.quarterfinals}
          />
        </div>

        {/* Semifinals */}
        <div>
          <Round
            title="Semifinals"
            battles={tournament.tournament.battles.semifinals}
            showEmpty={tournament.tournament.battles.semifinals.length === 0}
          />
        </div>

        {/* Finals */}
        <div>
          <Round
            title="Finals"
            battles={tournament.tournament.battles.finals}
            showEmpty={tournament.tournament.battles.finals.length === 0}
          />
        </div>
      </div>

      {/* Participants List */}
      <div className="mt-12">
        <h3 className="text-xl font-bold mb-4">Participants</h3>
        <div className="grid grid-cols-4 md:grid-cols-8 gap-4">
          {tournament.tournament.colleagues.map((colleague) => (
            <div key={colleague.id} className="text-center">
              <AIColleague colleague={colleague} size="md" />
              <div className="mt-2 text-sm font-medium">{colleague.name}</div>
              <div className="text-xs text-gray-500">
                {colleague.state}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
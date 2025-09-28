/**
 * Battle Viewer Component
 * Shows detailed battle progress and events
 */

import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import AIColleague from './AIColleague';
import { apiClient } from '../services/api';

export default function Battle({ battleId, initialBattle }) {
  const [battle, setBattle] = useState(initialBattle);
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  // Poll for battle updates
  useEffect(() => {
    if (!battleId) return;

    const pollInterval = setInterval(async () => {
      try {
        const statusData = await apiClient.getBattleStatus(battleId);
        setStatus(statusData);

        // If battle completed, fetch final battle data
        if (statusData.status === 'completed' && battle?.status !== 'completed') {
          const battleData = await apiClient.getBattle(battleId);
          setBattle(battleData.battle);
        }
      } catch (error) {
        console.error('Failed to poll battle status:', error);
      }
    }, 1000);

    return () => clearInterval(pollInterval);
  }, [battleId, battle?.status]);

  const handleStartBattle = async () => {
    setLoading(true);
    try {
      const result = await apiClient.startBattle(battleId);
      setBattle(result.battle);
    } catch (error) {
      console.error('Failed to start battle:', error);
    } finally {
      setLoading(false);
    }
  };

  if (!battle) {
    return <div className="text-center p-8">Loading battle...</div>;
  }

  return (
    <div className="max-w-4xl mx-auto p-6">
      {/* Navigation */}
      <div className="mb-6">
        <button
          onClick={() => router.push('/')}
          className="text-blue-500 hover:underline"
        >
          ← Back to Tournament
        </button>
      </div>

      {/* Battle Header */}
      <div className="text-center mb-8">
        <h1 className="text-2xl font-bold mb-2">
          {battle.round.charAt(0).toUpperCase() + battle.round.slice(1)} Battle #{battle.position + 1}
        </h1>
        <div className="text-lg text-gray-600">Status: {battle.status}</div>
        {battle.winner && (
          <div className="text-xl font-bold text-green-600 mt-2">
            Winner: {battle.winner.name} 🏆
          </div>
        )}
      </div>

      {/* Combatants */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-8">
        {/* Colleague 1 */}
        <div className="text-center">
          <AIColleague colleague={battle.colleague_1} size="lg" />
          <div className="mt-4">
            <h3 className="text-xl font-bold">{battle.colleague_1.name}</h3>
            <div className="text-sm text-gray-600">
              HP: {battle.colleague_1.current_hp}/{battle.colleague_1.base_hp}
            </div>
            <div className="text-sm text-gray-600">
              Stamina: {battle.colleague_1.current_stamina}/50
            </div>
            <div className="text-sm text-gray-600">
              Attack: {battle.colleague_1.base_attack} | Defense: {battle.colleague_1.base_defense}
            </div>
          </div>
        </div>

        {/* VS / Battle Controls */}
        <div className="flex flex-col items-center justify-center">
          <div className="text-4xl font-bold text-gray-400 mb-4">VS</div>

          {battle.status === 'pending' && (
            <button
              onClick={handleStartBattle}
              disabled={loading}
              className="bg-red-500 text-white px-6 py-3 rounded-lg font-bold hover:bg-red-600 disabled:opacity-50"
            >
              {loading ? 'Starting...' : 'START BATTLE!'}
            </button>
          )}

          {battle.status === 'in_progress' && (
            <div className="text-center">
              <div className="text-orange-500 font-bold animate-pulse mb-2">
                FIGHTING...
              </div>
              {status && (
                <div className="text-sm text-gray-600">
                  Event {status.progress.current_event} / {status.progress.total_events || '?'}
                </div>
              )}
            </div>
          )}

          {battle.status === 'completed' && (
            <div className="text-green-500 font-bold text-xl">
              BATTLE COMPLETE!
            </div>
          )}
        </div>

        {/* Colleague 2 */}
        <div className="text-center">
          <AIColleague colleague={battle.colleague_2} size="lg" />
          <div className="mt-4">
            <h3 className="text-xl font-bold">{battle.colleague_2.name}</h3>
            <div className="text-sm text-gray-600">
              HP: {battle.colleague_2.current_hp}/{battle.colleague_2.base_hp}
            </div>
            <div className="text-sm text-gray-600">
              Stamina: {battle.colleague_2.current_stamina}/50
            </div>
            <div className="text-sm text-gray-600">
              Attack: {battle.colleague_2.base_attack} | Defense: {battle.colleague_2.base_defense}
            </div>
          </div>
        </div>
      </div>

      {/* Battle Log */}
      {battle.battle_log && battle.battle_log.length > 0 && (
        <div className="mt-12">
          <h3 className="text-xl font-bold mb-4">Battle Log</h3>
          <div className="bg-gray-100 rounded-lg p-4 max-h-64 overflow-y-auto">
            {battle.battle_log.map((event, index) => (
              <div key={event.id} className="text-sm mb-2 p-2 bg-white rounded">
                <span className="font-mono text-gray-500">
                  #{event.sequence.toString().padStart(2, '0')}
                </span>
                {' '}
                <span className="font-medium">{event.actor}</span>
                {' '}
                <span className={`
                  ${event.action_type === 'attack' ? 'text-red-600' :
                    event.action_type === 'take_damage' ? 'text-red-500' :
                    event.action_type === 'defend' ? 'text-blue-600' : 'text-gray-600'}
                `}>
                  {event.action_type}
                </span>
                {event.target !== event.actor && (
                  <>
                    {' → '}
                    <span className="font-medium">{event.target}</span>
                  </>
                )}
                {event.value > 0 && (
                  <span className="text-gray-600"> ({event.value})</span>
                )}
                <span className="text-xs text-gray-400 ml-2">
                  HP: {event.result_hp} | Stamina: {event.result_stamina}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Real-time Status */}
      {status && battle.status === 'in_progress' && (
        <div className="mt-8 bg-blue-50 rounded-lg p-4">
          <h4 className="font-bold mb-2">Live Status</h4>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <strong>{battle.colleague_1.name}:</strong> {status.progress.colleague_1_hp} HP
            </div>
            <div>
              <strong>{battle.colleague_2.name}:</strong> {status.progress.colleague_2_hp} HP
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
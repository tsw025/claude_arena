/**
 * Battle Detail Page
 * Shows individual battle with real-time updates
 */

import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Head from 'next/head';
import Battle from '../../components/Battle';
import { apiClient } from '../../services/api';

export default function BattlePage() {
  const router = useRouter();
  const { battleId } = router.query;
  const [battle, setBattle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!battleId) return;

    const loadBattle = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await apiClient.getBattle(battleId);
        setBattle(data.battle);
      } catch (err) {
        setError('Failed to load battle');
        console.error('Failed to load battle:', err);
      } finally {
        setLoading(false);
      }
    };

    loadBattle();
  }, [battleId]);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="text-2xl font-bold text-gray-600 mb-4">
            Loading Battle...
          </div>
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
        </div>
      </div>
    );
  }

  if (error || !battle) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center p-8">
          <div className="text-2xl font-bold text-red-600 mb-4">Error</div>
          <div className="text-gray-600 mb-6">
            {error || 'Battle not found'}
          </div>
          <button
            onClick={() => router.push('/')}
            className="bg-blue-500 text-white px-6 py-2 rounded hover:bg-blue-600"
          >
            Back to Tournament
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Head>
        <title>Battle: {battle.colleague_1.name} vs {battle.colleague_2.name}</title>
        <meta name="description" content={`Battle between ${battle.colleague_1.name} and ${battle.colleague_2.name}`} />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>

      <main>
        <Battle battleId={battleId} initialBattle={battle} />
      </main>
    </div>
  );
}
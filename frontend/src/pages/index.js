/**
 * Tournament Overview Page
 * Main page showing the tournament bracket
 */

import { useState, useEffect, useCallback, useRef } from 'react';
import Head from 'next/head';
import Tournament from '../components/Tournament';
import { apiClient } from '../services/api';

export default function Home() {
  const [tournament, setTournament] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const intervalRef = useRef(null);

  const loadTournament = useCallback(async (showLoading = true) => {
    try {
      if (showLoading) {
        setLoading(true);
        setError(null);
      }
      const data = await apiClient.getTournament();
      setTournament(data);
      setError(null);
    } catch (err) {
      if (showLoading) {
        setError('Failed to load tournament. Make sure the backend server is running.');
      }
      console.error('Failed to load tournament:', err);
    } finally {
      if (showLoading) {
        setLoading(false);
      }
    }
  }, []);

  // Auto-refresh logic
  useEffect(() => {
    if (autoRefresh && tournament) {
      // Check if tournament has any battles in progress
      const hasInProgressBattles = tournament.tournament.battles.quarterfinals.some(b => b.status === 'in_progress') ||
                                   tournament.tournament.battles.semifinals.some(b => b.status === 'in_progress') ||
                                   tournament.tournament.battles.finals.some(b => b.status === 'in_progress');

      if (hasInProgressBattles) {
        // Poll every 2 seconds when battles are active
        intervalRef.current = setInterval(() => {
          loadTournament(false);
        }, 2000);
      } else {
        // Poll every 5 seconds when no battles are active (but tournament is ongoing)
        intervalRef.current = setInterval(() => {
          loadTournament(false);
        }, 5000);
      }
    }

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
    };
  }, [autoRefresh, tournament, loadTournament]);

  // Initial load
  useEffect(() => {
    loadTournament();
  }, [loadTournament]);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="text-2xl font-bold text-gray-600 mb-4">
            Loading Tournament...
          </div>
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center p-8">
          <div className="text-2xl font-bold text-red-600 mb-4">Error</div>
          <div className="text-gray-600 mb-6">{error}</div>
          <button
            onClick={loadTournament}
            className="bg-blue-500 text-white px-6 py-2 rounded hover:bg-blue-600"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Head>
        <title>Tournament Bracket Viewer</title>
        <meta name="description" content="AI Colleague Tournament Bracket Viewer" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <main>
        <Tournament
          tournament={tournament}
          onTournamentUpdate={setTournament}
          autoRefresh={autoRefresh}
          onToggleAutoRefresh={() => setAutoRefresh(!autoRefresh)}
        />
      </main>

      <footer className="text-center py-8 text-gray-500">
        <p>Tournament Bracket Viewer - Built with Next.js & FastAPI</p>
      </footer>
    </div>
  );
}
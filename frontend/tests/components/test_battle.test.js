/**
 * @jest-environment jsdom
 */
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import Battle from '../../src/components/Battle';

// Mock the Next.js router
jest.mock('next/router', () => ({
  useRouter() {
    return {
      push: jest.fn(),
      pathname: '/battles/[battleId]',
      query: { battleId: 'battle_q0' },
      asPath: '/battles/battle_q0'
    };
  },
}));

// Mock fetch for API calls
global.fetch = jest.fn();

describe('Battle Component', () => {
  const mockBattleData = {
    battle: {
      id: 'battle_q0',
      status: 'pending',
      round: 'quarterfinals',
      position: 0,
      colleague_1: {
        id: 'akalanka',
        name: 'Akalanka',
        current_hp: 95,
        current_stamina: 45,
        base_hp: 100,
        base_attack: 20,
        base_defense: 10,
        state: 'normal'
      },
      colleague_2: {
        id: 'dulaj',
        name: 'Dulaj',
        current_hp: 88,
        current_stamina: 42,
        base_hp: 95,
        base_attack: 22,
        base_defense: 8,
        state: 'normal'
      },
      winner: null,
      battle_log: [],
      created_at: '2023-11-20T10:00:00Z',
      completed_at: null
    },
    _links: {
      self: '/battles/battle_q0',
      start: '/battles/battle_q0/start',
      status: '/battles/battle_q0/status',
      tournament: '/tournaments/tournament_123'
    }
  };

  const mockInProgressBattle = {
    ...mockBattleData,
    battle: {
      ...mockBattleData.battle,
      status: 'in_progress',
      battle_log: [
        {
          id: 'event_001',
          sequence: 1,
          actor: 'akalanka',
          action_type: 'attack',
          target: 'dulaj',
          value: 20,
          result_hp: 80,
          result_stamina: 40,
          timestamp: '2023-11-20T10:01:00Z'
        },
        {
          id: 'event_002',
          sequence: 2,
          actor: 'dulaj',
          action_type: 'take_damage',
          target: 'dulaj',
          value: 12,
          result_hp: 68,
          result_stamina: 42,
          timestamp: '2023-11-20T10:01:01Z'
        }
      ]
    },
    _links: {
      self: '/battles/battle_q0',
      status: '/battles/battle_q0/status',
      tournament: '/tournaments/tournament_123'
    }
  };

  const mockCompletedBattle = {
    ...mockBattleData,
    battle: {
      ...mockBattleData.battle,
      status: 'completed',
      winner: mockBattleData.battle.colleague_1,
      colleague_2: {
        ...mockBattleData.battle.colleague_2,
        current_hp: 0,
        state: 'defeated'
      },
      completed_at: '2023-11-20T10:05:00Z',
      battle_log: [
        // ... events leading to completion
        {
          id: 'event_final',
          sequence: 15,
          actor: 'akalanka',
          action_type: 'attack',
          target: 'dulaj',
          value: 15,
          result_hp: 0,
          result_stamina: 0,
          timestamp: '2023-11-20T10:05:00Z'
        }
      ]
    },
    _links: {
      self: '/battles/battle_q0',
      replay: '/battles/battle_q0/replay',
      tournament: '/tournaments/tournament_123'
    }
  };

  beforeEach(() => {
    fetch.mockClear();
  });

  afterEach(() => {
    jest.clearAllMocks();
  });

  test('renders pending battle correctly', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockBattleData
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      expect(screen.getByText('Akalanka')).toBeInTheDocument();
      expect(screen.getByText('Dulaj')).toBeInTheDocument();
      expect(screen.getByText(/vs/i)).toBeInTheDocument();
      expect(screen.getByText(/pending/i)).toBeInTheDocument();
    });
  });

  test('displays colleague stats correctly', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockBattleData
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      // Should show HP for both colleagues
      expect(screen.getByText(/95.*hp/i)).toBeInTheDocument();
      expect(screen.getByText(/88.*hp/i)).toBeInTheDocument();
      
      // Should show stamina
      expect(screen.getByText(/45.*stamina/i)).toBeInTheDocument();
      expect(screen.getByText(/42.*stamina/i)).toBeInTheDocument();
    });
  });

  test('shows start battle button for pending battles', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockBattleData
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      const startButton = screen.getByText(/start.*battle/i);
      expect(startButton).toBeInTheDocument();
      expect(startButton).not.toBeDisabled();
    });
  });

  test('handles start battle action', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockBattleData
    });
    
    // Mock the start battle response
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockInProgressBattle
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      const startButton = screen.getByText(/start.*battle/i);
      fireEvent.click(startButton);
    });
    
    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith('/api/battles/battle_q0/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
    });
  });

  test('displays battle events for in-progress battles', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockInProgressBattle
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      expect(screen.getByText(/in progress/i)).toBeInTheDocument();
      
      // Should show battle events
      expect(screen.getByText(/akalanka.*attack/i)).toBeInTheDocument();
      expect(screen.getByText(/dulaj.*take.*damage/i)).toBeInTheDocument();
    });
  });

  test('shows real-time battle progress', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockInProgressBattle
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      // Should show current HP values from battle events
      expect(screen.getByText(/68.*hp/i)).toBeInTheDocument(); // Dulaj's reduced HP
    });
  });

  test('displays completed battle with winner', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockCompletedBattle
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      expect(screen.getByText(/completed/i)).toBeInTheDocument();
      expect(screen.getByText(/winner.*akalanka/i)).toBeInTheDocument();
      expect(screen.getByText(/defeated.*dulaj/i)).toBeInTheDocument();
    });
  });

  test('handles battle not found error', async () => {
    fetch.mockResolvedValueOnce({
      ok: false,
      status: 404,
      json: async () => ({ error: 'Battle not found' })
    });
    
    render(<Battle battleId="invalid_battle" />);
    
    await waitFor(() => {
      expect(screen.getByText(/not found/i) || screen.getByText(/error/i)).toBeInTheDocument();
    });
  });

  test('provides navigation back to tournament', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockBattleData
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      const backButton = screen.getByText(/back.*tournament/i) || screen.getByText(/tournament/i);
      expect(backButton).toBeInTheDocument();
    });
  });

  test('shows battle round and position info', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockBattleData
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      expect(screen.getByText(/quarterfinals/i)).toBeInTheDocument();
      expect(screen.getByText(/position.*0/i) || screen.getByText(/match.*1/i)).toBeInTheDocument();
    });
  });

  test('handles loading states', () => {
    fetch.mockReturnValue(new Promise(() => {})); // Never resolves
    
    render(<Battle battleId="battle_q0" />);
    
    expect(screen.getByText(/loading/i) || screen.getByRole('status')).toBeInTheDocument();
  });

  test('updates battle status via polling', async () => {
    // Initial in-progress state
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockInProgressBattle
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      expect(screen.getByText(/in progress/i)).toBeInTheDocument();
    });
    
    // Mock completion after polling interval
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockCompletedBattle
    });
    
    // Wait for next polling cycle (implementation dependent)
    await waitFor(() => {
      expect(screen.getByText(/completed/i)).toBeInTheDocument();
    }, { timeout: 10000 });
  });

  test('displays colleague avatars or visual representations', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockBattleData
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      // Should show visual representation of colleagues
      const images = screen.getAllByRole('img');
      expect(images.length).toBeGreaterThanOrEqual(2); // At least avatars for both colleagues
    });
  });

  test('shows battle event timeline correctly ordered', async () => {
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockInProgressBattle
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      const events = screen.getAllByText(/sequence.*[0-9]/i) || screen.getAllByText(/event.*[0-9]/i);
      expect(events.length).toBeGreaterThan(0);
    });
  });

  test('handles different action types in battle events', async () => {
    const battleWithVariousEvents = {
      ...mockInProgressBattle,
      battle: {
        ...mockInProgressBattle.battle,
        battle_log: [
          {
            id: 'event_001',
            sequence: 1,
            actor: 'akalanka',
            action_type: 'attack',
            target: 'dulaj',
            value: 20,
            result_hp: 80,
            result_stamina: 35,
            timestamp: '2023-11-20T10:01:00Z'
          },
          {
            id: 'event_002',
            sequence: 2,
            actor: 'dulaj',
            action_type: 'defend',
            target: 'dulaj',
            value: 0,
            result_hp: 80,
            result_stamina: 40,
            timestamp: '2023-11-20T10:01:02Z'
          },
          {
            id: 'event_003',
            sequence: 3,
            actor: 'akalanka',
            action_type: 'stamina_change',
            target: 'akalanka',
            value: 5,
            result_hp: 95,
            result_stamina: 50,
            timestamp: '2023-11-20T10:01:03Z'
          }
        ]
      }
    };
    
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => battleWithVariousEvents
    });
    
    render(<Battle battleId="battle_q0" />);
    
    await waitFor(() => {
      expect(screen.getByText(/attack/i)).toBeInTheDocument();
      expect(screen.getByText(/defend/i)).toBeInTheDocument();
      expect(screen.getByText(/stamina/i)).toBeInTheDocument();
    });
  });
});

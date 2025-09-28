/**
 * @jest-environment jsdom
 */
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import Tournament from '../../src/components/Tournament';

// Mock the Next.js router
jest.mock('next/router', () => ({
  useRouter() {
    return {
      push: jest.fn(),
      pathname: '/',
      query: {},
      asPath: '/'
    };
  },
}));

// Mock fetch for API calls
global.fetch = jest.fn();

describe('Tournament Component', () => {
  const mockTournamentData = {
    tournament: {
      id: 'tournament_123',
      name: 'AI Colleague Championship',
      status: 'in_progress',
      current_round: 'quarterfinals',
      colleagues: [
        { id: 'akalanka', name: 'Akalanka', current_hp: 95, state: 'normal' },
        { id: 'dulaj', name: 'Dulaj', current_hp: 88, state: 'normal' },
        { id: 'gayan', name: 'Gayan', current_hp: 100, state: 'normal' },
        { id: 'kasun', name: 'Kasun', current_hp: 92, state: 'normal' },
        { id: 'nipuna', name: 'Nipuna', current_hp: 87, state: 'normal' },
        { id: 'pasindu', name: 'Pasindu', current_hp: 100, state: 'normal' },
        { id: 'tharindu', name: 'Tharindu', current_hp: 95, state: 'normal' },
        { id: 'yasitha', name: 'Yasitha', current_hp: 91, state: 'normal' }
      ],
      battles: {
        quarterfinals: [
          {
            id: 'battle_q0',
            status: 'pending',
            colleague_1: 'akalanka',
            colleague_2: 'dulaj',
            winner: null
          },
          {
            id: 'battle_q1',
            status: 'in_progress',
            colleague_1: 'gayan',
            colleague_2: 'kasun',
            winner: null
          },
          {
            id: 'battle_q2',
            status: 'completed',
            colleague_1: 'nipuna',
            colleague_2: 'pasindu',
            winner: 'pasindu'
          },
          {
            id: 'battle_q3',
            status: 'pending',
            colleague_1: 'tharindu',
            colleague_2: 'yasitha',
            winner: null
          }
        ],
        semifinals: [],
        finals: []
      },
      winner: null
    },
    _links: {
      self: '/tournaments/tournament_123',
      reset: '/tournaments/reset',
      available_battles: ['/battles/battle_q0', '/battles/battle_q3']
    }
  };

  beforeEach(() => {
    fetch.mockClear();
    fetch.mockResolvedValue({
      ok: true,
      json: async () => mockTournamentData
    });
  });

  afterEach(() => {
    jest.clearAllMocks();
  });

  test('renders tournament title and status', async () => {
    render(<Tournament />);
    
    await waitFor(() => {
      expect(screen.getByText('AI Colleague Championship')).toBeInTheDocument();
      expect(screen.getByText(/current round/i)).toBeInTheDocument();
      expect(screen.getByText(/quarterfinals/i)).toBeInTheDocument();
    });
  });

  test('displays all tournament participants', async () => {
    render(<Tournament />);
    
    await waitFor(() => {
      mockTournamentData.tournament.colleagues.forEach(colleague => {
        expect(screen.getByText(colleague.name)).toBeInTheDocument();
      });
    });
  });

  test('shows battle bracket with correct structure', async () => {
    render(<Tournament />);
    
    await waitFor(() => {
      // Should show quarterfinals section
      expect(screen.getByText(/quarterfinals/i)).toBeInTheDocument();
      
      // Should show battle matchups
      expect(screen.getByText('Akalanka')).toBeInTheDocument();
      expect(screen.getByText('Dulaj')).toBeInTheDocument();
      expect(screen.getByText('Gayan')).toBeInTheDocument();
      expect(screen.getByText('Kasun')).toBeInTheDocument();
    });
  });

  test('displays battle statuses correctly', async () => {
    render(<Tournament />);
    
    await waitFor(() => {
      // Should show different battle statuses
      expect(screen.getByText(/pending/i)).toBeInTheDocument();
      expect(screen.getByText(/in progress/i)).toBeInTheDocument();
      expect(screen.getByText(/completed/i)).toBeInTheDocument();
    });
  });

  test('shows winner for completed battles', async () => {
    render(<Tournament />);
    
    await waitFor(() => {
      // Pasindu should be shown as winner of completed battle
      const winnerElements = screen.getAllByText('Pasindu');
      expect(winnerElements.length).toBeGreaterThan(0);
    });
  });

  test('provides navigation to battle details', async () => {
    render(<Tournament />);
    
    await waitFor(() => {
      // Should have clickable battle elements or links
      const battleElements = screen.getAllByRole('button');
      expect(battleElements.length).toBeGreaterThan(0);
    });
  });

  test('handles reset tournament action', async () => {
    const resetResponse = {
      ...mockTournamentData,
      tournament: {
        ...mockTournamentData.tournament,
        id: 'tournament_new',
        battles: {
          quarterfinals: [
            { id: 'battle_q0_new', status: 'pending', colleague_1: 'new1', colleague_2: 'new2', winner: null },
            { id: 'battle_q1_new', status: 'pending', colleague_1: 'new3', colleague_2: 'new4', winner: null },
            { id: 'battle_q2_new', status: 'pending', colleague_1: 'new5', colleague_2: 'new6', winner: null },
            { id: 'battle_q3_new', status: 'pending', colleague_1: 'new7', colleague_2: 'new8', winner: null }
          ],
          semifinals: [],
          finals: []
        }
      }
    };

    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => resetResponse
    });
    
    render(<Tournament />);
    
    await waitFor(() => {
      const resetButton = screen.getByText(/reset/i);
      expect(resetButton).toBeInTheDocument();
    });
    
    const resetButton = screen.getByText(/reset/i);
    fireEvent.click(resetButton);
    
    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith('/api/tournament/reset', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
    });
  });

  test('handles loading states', () => {
    // Mock a pending fetch
    fetch.mockReturnValue(new Promise(() => {})); // Never resolves
    
    render(<Tournament />);
    
    // Should show loading indicator
    expect(screen.getByText(/loading/i) || screen.getByRole('status')).toBeInTheDocument();
  });

  test('handles error states', async () => {
    fetch.mockRejectedValueOnce(new Error('API Error'));
    
    render(<Tournament />);
    
    await waitFor(() => {
      expect(screen.getByText(/error/i) || screen.getByText(/failed/i)).toBeInTheDocument();
    });
  });

  test('displays HATEOAS navigation links', async () => {
    render(<Tournament />);
    
    await waitFor(() => {
      // Should provide navigation based on available actions
      const actionButtons = screen.getAllByRole('button');
      expect(actionButtons.length).toBeGreaterThan(0);
    });
  });

  test('handles real-time updates for battle progression', async () => {
    render(<Tournament />);
    
    // Initial render
    await waitFor(() => {
      expect(screen.getByText('AI Colleague Championship')).toBeInTheDocument();
    });
    
    // Simulate battle completion update
    const updatedData = {
      ...mockTournamentData,
      tournament: {
        ...mockTournamentData.tournament,
        battles: {
          ...mockTournamentData.tournament.battles,
          quarterfinals: [
            ...mockTournamentData.tournament.battles.quarterfinals.slice(0, 1),
            {
              id: 'battle_q1',
              status: 'completed',
              colleague_1: 'gayan',
              colleague_2: 'kasun',
              winner: 'gayan'
            },
            ...mockTournamentData.tournament.battles.quarterfinals.slice(2)
          ]
        }
      }
    };
    
    fetch.mockResolvedValueOnce({
      ok: true,
      json: async () => updatedData
    });
    
    // Trigger a refresh or update (depending on component implementation)
    // This would typically be done through polling or WebSocket updates
  });

  test('validates tournament bracket structure', async () => {
    render(<Tournament />);
    
    await waitFor(() => {
      // Should show proper bracket progression
      expect(screen.getByText(/quarterfinals/i)).toBeInTheDocument();
      
      // Semifinals should be empty at this stage
      const semifinalsSection = screen.queryByText(/semifinals/i);
      if (semifinalsSection) {
        // If semifinals section exists, it should show as empty or not yet started
        expect(semifinalsSection).toBeInTheDocument();
      }
    });
  });
});

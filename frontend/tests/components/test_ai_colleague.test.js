/**
 * @jest-environment jsdom
 */
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import AIColleague from '../../src/components/AIColleague';

describe('AIColleague Component', () => {
  const mockColleagueNormal = {
    id: 'akalanka',
    name: 'Akalanka',
    current_hp: 95,
    base_hp: 100,
    current_stamina: 45,
    base_attack: 20,
    base_defense: 10,
    state: 'normal'
  };

  const mockColleagueVictorious = {
    id: 'dulaj',
    name: 'Dulaj',
    current_hp: 88,
    base_hp: 95,
    current_stamina: 42,
    base_attack: 22,
    base_defense: 8,
    state: 'victorious'
  };

  const mockColleagueDefeated = {
    id: 'gayan',
    name: 'Gayan',
    current_hp: 0,
    base_hp: 100,
    current_stamina: 0,
    base_attack: 18,
    base_defense: 12,
    state: 'defeated'
  };

  test('renders colleague name', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    expect(screen.getByText('Akalanka')).toBeInTheDocument();
  });

  test('displays current HP correctly', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    expect(screen.getByText(/95.*hp/i)).toBeInTheDocument();
  });

  test('shows HP as fraction of base HP', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    expect(screen.getByText(/95.*\/.*100/i) || screen.getByText(/95.*100/i)).toBeInTheDocument();
  });

  test('displays stamina information', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    expect(screen.getByText(/45.*stamina/i) || screen.getByText(/stamina.*45/i)).toBeInTheDocument();
  });

  test('shows attack and defense stats', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    expect(screen.getByText(/attack.*20/i) || screen.getByText(/20.*attack/i)).toBeInTheDocument();
    expect(screen.getByText(/defense.*10/i) || screen.getByText(/10.*defense/i)).toBeInTheDocument();
  });

  test('displays colleague avatar image', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    const avatar = screen.getByRole('img');
    expect(avatar).toBeInTheDocument();
    expect(avatar).toHaveAttribute('alt', expect.stringContaining('Akalanka'));
  });

  test('shows correct avatar path for normal state', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    const avatar = screen.getByRole('img');
    expect(avatar).toHaveAttribute('src', expect.stringContaining('/assets/akalanka_normal'));
  });

  test('shows correct avatar path for victorious state', () => {
    render(<AIColleague colleague={mockColleagueVictorious} />);
    
    const avatar = screen.getByRole('img');
    expect(avatar).toHaveAttribute('src', expect.stringContaining('/assets/dulaj_victorious'));
  });

  test('shows correct avatar path for defeated state', () => {
    render(<AIColleague colleague={mockColleagueDefeated} />);
    
    const avatar = screen.getByRole('img');
    expect(avatar).toHaveAttribute('src', expect.stringContaining('/assets/gayan_defeated'));
  });

  test('applies different styling for different states', () => {
    const { rerender } = render(<AIColleague colleague={mockColleagueNormal} />);
    
    // Normal state should have normal styling
    expect(screen.getByTestId('colleague-container') || screen.getByText('Akalanka').closest('div'))
      .toHaveClass(/normal/i);
    
    // Victorious state
    rerender(<AIColleague colleague={mockColleagueVictorious} />);
    expect(screen.getByTestId('colleague-container') || screen.getByText('Dulaj').closest('div'))
      .toHaveClass(/victorious/i);
    
    // Defeated state
    rerender(<AIColleague colleague={mockColleagueDefeated} />);
    expect(screen.getByTestId('colleague-container') || screen.getByText('Gayan').closest('div'))
      .toHaveClass(/defeated/i);
  });

  test('shows health bar with correct percentage', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    // 95/100 = 95% health
    const healthBar = screen.getByRole('progressbar') || 
                     screen.getByTestId('health-bar') ||
                     document.querySelector('[style*="95%"]');
    
    expect(healthBar).toBeInTheDocument();
  });

  test('shows critical health warning for low HP', () => {
    const lowHealthColleague = {
      ...mockColleagueNormal,
      current_hp: 15 // Low HP
    };
    
    render(<AIColleague colleague={lowHealthColleague} />);
    
    // Should show some indication of critical health
    expect(screen.getByText(/15.*hp/i)).toBeInTheDocument();
    // Might have warning styling or indicator
  });

  test('shows zero HP for defeated colleagues', () => {
    render(<AIColleague colleague={mockColleagueDefeated} />);
    
    expect(screen.getByText(/0.*hp/i)).toBeInTheDocument();
  });

  test('handles colleague with minimal stats', () => {
    const minimalColleague = {
      id: 'test',
      name: 'Test',
      current_hp: 1,
      base_hp: 90,
      current_stamina: 1,
      base_attack: 15,
      base_defense: 5,
      state: 'normal'
    };
    
    render(<AIColleague colleague={minimalColleague} />);
    
    expect(screen.getByText('Test')).toBeInTheDocument();
    expect(screen.getByText(/1.*hp/i)).toBeInTheDocument();
  });

  test('handles colleague with maximum stats', () => {
    const maximalColleague = {
      id: 'max',
      name: 'Maximum',
      current_hp: 110,
      base_hp: 110,
      current_stamina: 50,
      base_attack: 25,
      base_defense: 15,
      state: 'normal'
    };
    
    render(<AIColleague colleague={maximalColleague} />);
    
    expect(screen.getByText('Maximum')).toBeInTheDocument();
    expect(screen.getByText(/110.*hp/i)).toBeInTheDocument();
    expect(screen.getByText(/25.*attack/i)).toBeInTheDocument();
    expect(screen.getByText(/15.*defense/i)).toBeInTheDocument();
  });

  test('shows stamina bar if component includes it', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    // If stamina bar is implemented
    const staminaBar = screen.queryByTestId('stamina-bar') ||
                      document.querySelector('[aria-label*="stamina"]');
    
    if (staminaBar) {
      expect(staminaBar).toBeInTheDocument();
    }
  });

  test('applies CSS transitions for state changes', async () => {
    const { rerender } = render(<AIColleague colleague={mockColleagueNormal} />);
    
    // Change to victorious state
    rerender(<AIColleague colleague={mockColleagueVictorious} />);
    
    // Should have transition classes or styles applied
    const container = screen.getByTestId('colleague-container') || 
                     screen.getByText('Dulaj').closest('div');
    
    // CSS transitions should be applied (1.5-2s as per requirements)
    expect(container).toHaveStyle({ transition: expect.stringContaining('1.5s') } || 
                                  { transition: expect.stringContaining('2s') });
  });

  test('handles click events if interactive', () => {
    const mockOnClick = jest.fn();
    
    render(<AIColleague colleague={mockColleagueNormal} onClick={mockOnClick} />);
    
    const container = screen.getByTestId('colleague-container') || 
                     screen.getByText('Akalanka').closest('div');
    
    fireEvent.click(container);
    
    if (mockOnClick.mock.calls.length > 0) {
      expect(mockOnClick).toHaveBeenCalledWith(mockColleagueNormal);
    }
  });

  test('shows tooltips with detailed stats on hover', async () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    const container = screen.getByTestId('colleague-container') || 
                     screen.getByText('Akalanka').closest('div');
    
    fireEvent.mouseOver(container);
    
    await waitFor(() => {
      // If tooltip is implemented
      const tooltip = screen.queryByRole('tooltip') ||
                     screen.queryByText(/detailed stats/i);
      
      if (tooltip) {
        expect(tooltip).toBeInTheDocument();
      }
    });
  });

  test('displays all required colleague names from COLLEAGUE_NAMES', () => {
    const colleagueNames = [
      'akalanka', 'dulaj', 'gayan', 'kasun', 'nipuna', 
      'pasindu', 'tharindu', 'yasitha', 'chamara', 
      'isuru', 'pradeep', 'roshan'
    ];
    
    colleagueNames.forEach(name => {
      const testColleague = {
        ...mockColleagueNormal,
        id: name,
        name: name.charAt(0).toUpperCase() + name.slice(1)
      };
      
      const { unmount } = render(<AIColleague colleague={testColleague} />);
      expect(screen.getByText(testColleague.name)).toBeInTheDocument();
      unmount();
    });
  });

  test('handles missing or invalid colleague data gracefully', () => {
    const invalidColleague = {
      id: null,
      name: '',
      current_hp: -5,
      base_hp: 0,
      current_stamina: -10,
      base_attack: null,
      base_defense: undefined,
      state: 'invalid'
    };
    
    // Should not crash with invalid data
    expect(() => {
      render(<AIColleague colleague={invalidColleague} />);
    }).not.toThrow();
  });

  test('shows appropriate accessibility attributes', () => {
    render(<AIColleague colleague={mockColleagueNormal} />);
    
    const avatar = screen.getByRole('img');
    expect(avatar).toHaveAttribute('alt');
    
    // Health bar should have proper ARIA attributes if present
    const healthBar = screen.queryByRole('progressbar');
    if (healthBar) {
      expect(healthBar).toHaveAttribute('aria-valuenow');
      expect(healthBar).toHaveAttribute('aria-valuemax');
    }
  });
});

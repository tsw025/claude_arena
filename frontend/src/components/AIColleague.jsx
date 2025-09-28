/**
 * AI Colleague Avatar Component
 * Displays colleague image with state transitions
 */

export default function AIColleague({ colleague, size = 'md' }) {
  if (!colleague) return null;

  const sizeClasses = {
    sm: 'w-16 h-16',
    md: 'w-24 h-24',
    lg: 'w-32 h-32'
  };

  const stateColors = {
    normal: 'border-blue-300',
    victorious: 'border-green-500 bg-green-50',
    defeated: 'border-red-500 bg-red-50'
  };

  return (
    <div className={`relative ${sizeClasses[size]}`}>
      {/* Avatar image */}
      <div
        className={`
          ${sizeClasses[size]}
          ${stateColors[colleague.state]}
          border-4 rounded-lg overflow-hidden
          transition-all duration-1000 ease-in-out
          flex items-center justify-center
        `}
      >
        <img
          src={`/assets/${colleague.name}_${colleague.state}.svg`}
          alt={`${colleague.name} (${colleague.state})`}
          className="w-full h-full object-cover"
          onError={(e) => {
            // Fallback to a simple text display if image fails
            e.target.style.display = 'none';
            e.target.nextSibling.style.display = 'block';
          }}
        />
        <div className="hidden text-xs text-center p-2">
          <div className="font-bold">{colleague.name}</div>
          <div className="text-xs opacity-75">{colleague.state}</div>
        </div>
      </div>

      {/* Health bar for battles */}
      {colleague.current_hp !== undefined && (
        <div className="absolute -bottom-2 left-0 right-0">
          <div className="bg-gray-200 rounded-full h-2">
            <div
              className={`
                h-2 rounded-full transition-all duration-500
                ${colleague.current_hp > colleague.base_hp * 0.6 ? 'bg-green-500' :
                  colleague.current_hp > colleague.base_hp * 0.3 ? 'bg-yellow-500' : 'bg-red-500'}
              `}
              style={{ width: `${(colleague.current_hp / colleague.base_hp) * 100}%` }}
            />
          </div>
        </div>
      )}

      {/* State indicator */}
      <div className="absolute -top-1 -right-1">
        {colleague.state === 'victorious' && (
          <span className="text-xl animate-bounce">🏆</span>
        )}
        {colleague.state === 'defeated' && (
          <span className="text-xl opacity-75">💀</span>
        )}
      </div>
    </div>
  );
}
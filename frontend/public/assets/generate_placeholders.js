// Simple script to generate SVG placeholder images for AI colleagues
const fs = require('fs');
const path = require('path');

const colleagues = [
  'akalanka', 'deleema', 'deshan', 'dulaj', 'gayan', 'hasindu',
  'heshan', 'ishan', 'krishan', 'moiz', 'ravindu', 'shashika'
];

const states = {
  normal: { color: '#4a90e2', emoji: '🤖', bg: '#f0f8ff' },
  win: { color: '#5cb85c', emoji: '🏆', bg: '#f0fff0' },
  loss: { color: '#d9534f', emoji: '😔', bg: '#fff0f0' }
};

function generateSVG(name, state, config) {
  return `<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">
  <rect width="100" height="100" fill="${config.bg}" stroke="${config.color}" stroke-width="2"/>
  <text x="50" y="30" text-anchor="middle" font-family="Arial, sans-serif" font-size="24">${config.emoji}</text>
  <text x="50" y="55" text-anchor="middle" font-family="Arial, sans-serif" font-size="8" fill="${config.color}">${name}</text>
  <text x="50" y="80" text-anchor="middle" font-family="Arial, sans-serif" font-size="6" fill="${config.color}">${state}</text>
</svg>`;
}

// Generate placeholder images
colleagues.forEach(colleague => {
  Object.entries(states).forEach(([state, config]) => {
    const svg = generateSVG(colleague, state, config);
    const filename = `${colleague}_${state}.svg`;
    fs.writeFileSync(path.join(__dirname, filename), svg);
    console.log(`Generated ${filename}`);
  });
});

console.log(`Generated ${colleagues.length * 3} placeholder images`);

// Also create a simple HTML preview
const html = `<!DOCTYPE html>
<html>
<head>
  <title>AI Colleague Placeholders</title>
  <style>
    body { font-family: Arial, sans-serif; padding: 20px; }
    .colleague { display: inline-block; margin: 10px; text-align: center; }
    .states { display: flex; gap: 5px; }
    img { border: 1px solid #ccc; }
  </style>
</head>
<body>
  <h1>AI Colleague Placeholder Images</h1>
  ${colleagues.map(colleague => `
    <div class="colleague">
      <h3>${colleague}</h3>
      <div class="states">
        ${Object.keys(states).map(state => `
          <div>
            <img src="${colleague}_${state}.svg" alt="${colleague} ${state}" />
            <div>${state}</div>
          </div>
        `).join('')}
      </div>
    </div>
  `).join('')}
</body>
</html>`;

fs.writeFileSync(path.join(__dirname, 'preview.html'), html);
console.log('Generated preview.html');
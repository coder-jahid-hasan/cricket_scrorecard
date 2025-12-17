// js/player_card.js (moved to js/)
const IMG_BASE = './img/';

// Assuming your player_card.html has elements with these IDs
const container = document.getElementById('player-card-container');
const playerNameEl = document.getElementById('player-name');
const teamNameEl = document.getElementById('team-name');
const playerImageEl = document.getElementById('player-image');
const playerRoleEl = document.getElementById('player-role');
const statsListEl = document.getElementById('stats-list');

function connect() {
    const ws = new WebSocket('ws://localhost:8766');

    ws.onopen = () => {
        console.log('Player Card overlay connected to WebSocket.');
    };

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);

        // Listen for the unified state update
        if (data.type === 'state_update') {
            const state = data.payload;
            const isVisible = state.player_card_visible;
            const playerName = state.player_card_player_name;

            if (isVisible && playerName) {
                // Find the player's team and data
                let playerData = null;
                let teamName = '';
                for (const teamKey of ['teamA', 'teamB']) {
                    const foundPlayer = state.teams[teamKey].players.find(p => p.name === playerName);
                    if (foundPlayer) {
                        playerData = foundPlayer;
                        teamName = state.teams[teamKey].name;
                        break;
                    }
                }

                if (!playerData) return;

                playerNameEl.textContent = playerData.name;
                teamNameEl.textContent = teamName;
                playerRoleEl.textContent = "Player"; // You can enhance this later
                playerImageEl.src = playerData.image ? `${IMG_BASE}${playerData.image}` : '';

                // Clear previous stats and build new list
                statsListEl.innerHTML = '';
                // Batting stats
                let runs = 0;
                let balls = 0;
                if (state.striker.name === playerName) {
                    runs = state.striker.runs;
                    balls = state.striker.balls;
                } else if (state.nonStriker.name === playerName) {
                    runs = state.nonStriker.runs;
                    balls = state.nonStriker.balls;
                }
                statsListEl.innerHTML += `<li><span class="stat-label">Runs</span><span class="stat-value">${runs}</span></li>`;
                statsListEl.innerHTML += `<li><span class="stat-label">Balls</span><span class="stat-value">${balls}</span></li>`;
                // Bowling stats (if any)
                if (state.bowling_card[playerName]) {
                    statsListEl.innerHTML += `<li><span class="stat-label">Wickets</span><span class="stat-value">${state.bowling_card[playerName].wickets}</span></li>`;
                }
            }
            if (container) container.style.opacity = isVisible ? '1' : '0';
            if (isVisible) container.classList.add('visible'); else container.classList.remove('visible');
        }
    };

    ws.onclose = () => {
        console.log('Disconnected. Reconnecting player card overlay...');
        setTimeout(connect, 2000);
    };
}

connect();

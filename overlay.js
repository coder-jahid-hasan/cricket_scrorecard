document.addEventListener('DOMContentLoaded', () => {
    const teamLogo = document.getElementById('team-logo');
    const teamName = document.getElementById('team-name');
    const score = document.getElementById('score');
    const overs = document.getElementById('overs');
    const strikerName = document.querySelector('#striker .player-name');
    const strikerScore = document.querySelector('#striker .player-score');
    const nonStrikerName = document.querySelector('#non-striker .player-name');
    const nonStrikerScore = document.querySelector('#non-striker .player-score');
    const bowlerName = document.getElementById('bowler-name');
    const bowlerFigures = document.getElementById('bowler-figures');
    const thisOver = document.getElementById('this-over');

    // Partnership Elements
    const partnershipDisplay = document.getElementById('partnership-display');
    const partnershipRuns = document.getElementById('partnership-runs-mini');
    const partnershipBalls = document.getElementById('partnership-balls-mini');

    // Run Comparison Elements
    const comparisonDisplay = document.getElementById('runs-comparison-display');
    const comparisonTarget = document.getElementById('comparison-target-mini');
    const comparisonNeeded = document.getElementById('comparison-needed-mini');

    const WEBSOCKET_URI = "ws://localhost:8765";

    function connectWebSocket() {
        const ws = new WebSocket(WEBSOCKET_URI);

        ws.onopen = () => {
            console.log("Connected to overlay controller.");
        };

        ws.onmessage = (event) => {
            try {
                const data = JSON.parse(event.data);
                console.log("Received data:", data);

                // Check for specific commands first
                if (data.command) {
                    handleCommand(data);
                } else if (data.type === 'score_update') {
                    // Handle full score updates
                    updateScoreboard(data.payload);
                }
            } catch (error) {
                console.error("Failed to parse message or update UI:", error);
            }
        };

        ws.onclose = () => {
            console.log("Disconnected. Attempting to reconnect in 3 seconds...");
            setTimeout(connectWebSocket, 3000);
        };

        ws.onerror = (error) => {
            console.error("WebSocket Error:", error);
            ws.close();
        };
    }

    function handleCommand(data) {
        switch (data.command) {
            case 'show_partnership':
                partnershipDisplay.classList.remove('hidden');
                comparisonDisplay.classList.add('hidden'); // Hide other panel
                if (data.payload) {
                    updatePartnership(data.payload);
                }
                break;
            case 'hide_partnership':
                partnershipDisplay.classList.add('hidden');
                break;
            case 'update_partnership':
                 if (data.payload) {
                    updatePartnership(data.payload);
                }
                break;
            case 'show_comparison':
                comparisonDisplay.classList.remove('hidden');
                partnershipDisplay.classList.add('hidden'); // Hide other panel
                if (data.payload) {
                    updateComparison(data.payload);
                }
                break;
            case 'hide_comparison':
                comparisonDisplay.classList.add('hidden');
                break;
            case 'update_comparison':
                if (data.payload) {
                    updateComparison(data.payload);
                }
                break;
        }
    }

    function updateScoreboard(data) {
        // Team and Score
        teamName.textContent = data.team_name || 'TEAM';
        teamLogo.src = data.team_logo || '';
        score.textContent = `${data.score || 0}/${data.wickets || 0}`;
        overs.textContent = `(${data.overs || '0.0'})`;

        // Batsmen
        if (data.batsmen) {
            const striker = data.batsmen.find(b => b.is_striker);
            const nonStriker = data.batsmen.find(b => !b.is_striker);

            if (striker) {
                strikerName.textContent = striker.name;
                strikerScore.textContent = `${striker.runs} (${striker.balls})`;
            } else {
                strikerName.textContent = 'Striker';
                strikerScore.textContent = '0 (0)';
            }

            if (nonStriker) {
                nonStrikerName.textContent = nonStriker.name;
                nonStrikerScore.textContent = `${nonStriker.runs} (${nonStriker.balls})`;
            } else {
                nonStrikerName.textContent = 'Non-Striker';
                nonStrikerScore.textContent = '0 (0)';
            }
        }

        // Bowler
        if (data.bowler) {
            bowlerName.textContent = data.bowler.name;
            bowlerFigures.textContent = `${data.bowler.wickets}/${data.bowler.runs}`;
        } else {
            bowlerName.textContent = '-';
            bowlerFigures.textContent = '0/0';
        }

        // This Over
        updateThisOver(data.this_over);
    }

    function updatePartnership(data) {
        partnershipRuns.textContent = data.runs || 0;
        partnershipBalls.textContent = data.balls || 0;
    }

    function updateComparison(data) {
        comparisonTarget.textContent = data.target || 0;
        comparisonNeeded.textContent = `${data.runs_needed} runs from ${data.balls_remaining} balls`;
    }

    function updateThisOver(balls) {
        thisOver.innerHTML = ''; // Clear previous balls
        if (!balls || !Array.isArray(balls)) return;

        balls.forEach(ball => {
            const ballDiv = document.createElement('div');
            ballDiv.classList.add('ball-event');
            let content = ball;

            if (String(ball).toUpperCase() === 'W') {
                ballDiv.classList.add('wicket');
                content = 'W';
            } else if (ball === 4) {
                ballDiv.classList.add('four');
                content = '4';
            } else if (ball === 6) {
                ballDiv.classList.add('six');
                content = '6';
            }
            ballDiv.textContent = content;
            thisOver.appendChild(ballDiv);
        });
    }

    // Initial connection
    connectWebSocket();
});
document.addEventListener('DOMContentLoaded', () => {
    const IMG_BASE = './img/';
    const teamNameEl = document.getElementById('team-name');
    const teamLogoEl = document.getElementById('team-logo');
    const scoreEl = document.getElementById('score');
    const oversEl = document.getElementById('overs');

    const strikerNameEl = document.querySelector('#striker .player-name');
    const strikerScoreEl = document.querySelector('#striker .player-score');
    const nonStrikerNameEl = document.querySelector('#non-striker .player-name');
    const nonStrikerScoreEl = document.querySelector('#non-striker .player-score');

    const bowlerNameEl = document.getElementById('bowler-name');
    const bowlerFiguresEl = document.getElementById('bowler-figures');
    const thisOverEl = document.getElementById('this-over');
    const targetMiniEl = document.getElementById('target-mini-display');

    // Partnership display elements (if present in HTML)
    const partnershipDisplay = document.getElementById('partnership-display');
    const partnershipRunsMiniEl = document.getElementById('partnership-runs-mini');
    const partnershipBallsMiniEl = document.getElementById('partnership-balls-mini');

    // Runs comparison display elements
    const runComparisonDisplay = document.getElementById('runs-comparison-display');
    const comparisonTargetMiniEl = document.getElementById('comparison-target-mini');
    const comparisonNeededMiniEl = document.getElementById('comparison-needed-mini');

    // Helper to update an element's text and add a fade-in animation
    function updateElement(element, newText) {
        if (!element) return;
        if (element.innerText !== newText) { element.innerText = newText; }
    }

    function normalizeSrc(newSrc) {
        if (!newSrc) return '';
        // if absolute URL or root-relative, leave as-is
        if (/^(https?:)?\/\//.test(newSrc) || newSrc.startsWith('/')) return newSrc;
        // otherwise, prefix with IMG_BASE
        return `${IMG_BASE}${newSrc}`;
    }

    function updateImage(element, newSrc) {
        if (!element) return;
        if (newSrc) {
            const src = normalizeSrc(newSrc);
            if (element.getAttribute('src') !== src) {
                element.src = src;
                element.style.display = 'block';
                element.classList.remove('fade-in');
                void element.offsetWidth; // Trigger reflow
                element.classList.add('fade-in');
            }
        } else {
            element.style.display = 'none';
            element.removeAttribute('src');
        }
    }

    async function fetchData() {
        try {
            const response = await fetch('/match_data.json?t=' + new Date().getTime());
            if (!response.ok) {
                console.error('Failed to fetch match data. Status:', response.status);
                return;
            }
            const data = await response.json();

            // --- Update Score Bar ---
            const battingTeamKey = data.battingTeam;
            const battingTeam = data.teams[battingTeamKey];
            updateElement(teamNameEl, battingTeam.name);
            updateImage(teamLogoEl, battingTeam.logo);

            updateElement(scoreEl, `${data.totalRuns}/${data.wickets}`);
            updateElement(oversEl, `(${data.overs})`);

            // --- Update Players Bar ---
            // Striker
            const striker = data.striker;
            updateElement(strikerNameEl, striker.name);
            updateElement(strikerScoreEl, `${striker.runs} (${striker.balls})`);

            // Non-Striker
            const nonStriker = data.nonStriker;
            updateElement(nonStrikerNameEl, nonStriker.name);
            updateElement(nonStrikerScoreEl, `${nonStriker.runs} (${nonStriker.balls})`);

            // Bowler
            const bowlerName = data.bowler;
            updateElement(bowlerNameEl, bowlerName);

            if (bowlerName !== '-' && data.bowling_card && data.bowling_card[bowlerName]) {
                const bowlerStats = data.bowling_card[bowlerName];
                const overs = Math.floor(bowlerStats.balls / 6);
                const balls = bowlerStats.balls % 6;
                const figures = `${bowlerStats.wickets}/${bowlerStats.runs} (${overs}.${balls})`;
                updateElement(bowlerFiguresEl, figures);
            } else {
                updateElement(bowlerFiguresEl, '');
            }

            // --- Update "This Over" ---
            const overEvents = data.this_over_events || [];
            const currentOverHtml = overEvents.map(event => {
                let eventClass = 'ball-event';
                if (event.includes('W')) eventClass += ' wicket';
                if (event === '4') eventClass += ' four';
                if (event === '6') eventClass += ' six';
                return `<div class="${eventClass}">${event}</div>`;
            }).join('');

            // Only update the DOM if the content has actually changed
            if (thisOverEl && thisOverEl.innerHTML !== currentOverHtml) {
                thisOverEl.innerHTML = currentOverHtml;
            }

            // --- Target mini-stat display for 2nd innings ---
            const inningsNum = data.innings_number || 1;
            const targetVal = data.target || 0;
            if (targetMiniEl) {
                if (inningsNum === 2 && data.target_visible) {
                    targetMiniEl.classList.remove('hidden');
                    if (comparisonTargetMiniEl) comparisonTargetMiniEl.innerText = targetVal;
                } else {
                    targetMiniEl.classList.add('hidden');
                }
            }

            // --- Partnership mini-panel ---
            if (partnershipDisplay) {
                if (data.partnership_visible) {
                    partnershipDisplay.classList.remove('hidden');
                    if (partnershipRunsMiniEl) partnershipRunsMiniEl.innerText = (data.partnership || {}).runs || 0;
                    if (partnershipBallsMiniEl) partnershipBallsMiniEl.innerText = (data.partnership || {}).balls || 0;
                } else {
                    partnershipDisplay.classList.add('hidden');
                }
            }

            // --- Runs comparison improved for 2nd innings ---
            if (runComparisonDisplay) {
                if (data.runs_comparison_visible && inningsNum === 2) {
                    runComparisonDisplay.classList.remove('hidden');
                    const target = data.target || 0;
                    const currentRuns = data.totalRuns || 0;
                    const runsNeeded = Math.max(0, target - currentRuns);

                    // compute balls completed from overs string (e.g., "3.2" means 3 overs and 2 balls => 20 balls completed)
                    let ballsCompleted = 0;
                    try {
                        const o = String(data.overs || '0.0').split('.');
                        const fullOvers = parseInt(o[0]) || 0;
                        const ballsInOver = parseInt(o[1]) || 0;
                        ballsCompleted = fullOvers * 6 + ballsInOver;
                    } catch (e) {
                        ballsCompleted = 0;
                    }
                    const maxOvers = data.max_overs || 0;
                    const totalBalls = (maxOvers || 0) * 6;
                    const ballsRemaining = Math.max(0, totalBalls - ballsCompleted);

                    if (comparisonTargetMiniEl) comparisonTargetMiniEl.innerText = target;
                    if (comparisonNeededMiniEl) comparisonNeededMiniEl.innerText = `${runsNeeded} runs needed in ${ballsRemaining} balls`;
                } else {
                    runComparisonDisplay.classList.add('hidden');
                }
            }

        } catch (error) {
            console.error('Error fetching or parsing match data:', error);
        }
    }

    // Fetch data every second
    setInterval(fetchData, 1000);

    // Initial fetch
    fetchData();
});

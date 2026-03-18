// static/js/leaderboard.js
document.addEventListener('DOMContentLoaded', function() {
    const container = document.getElementById('leaderboard-container');
    const refreshTimer = document.getElementById('refresh-timer');
    if (!container || !refreshTimer) return;

    const isActive = container.getAttribute('data-active') === 'true';
    if (!isActive) return;

    let countdown = 30;

    function updateRefreshText() {
        refreshTimer.innerText = `Refreshing in ${countdown}s`;
    }

    function fetchLeaderboard() {
        const xhr = new XMLHttpRequest();
        const url = window.location.href;
        
        xhr.open('GET', url, true);
        xhr.setRequestHeader('X-Requested-With', 'XMLHttpRequest');
        
        xhr.onload = function() {
            if (xhr.status >= 200 && xhr.status < 400) {
                const parser = new DOMParser();
                const doc = parser.parseFromString(xhr.responseText, 'text/html');
                const newTbody = doc.querySelector('#leaderboard-table tbody');
                const oldTbody = document.querySelector('#leaderboard-table tbody');
                
                if (newTbody && oldTbody) {
                    oldTbody.innerHTML = newTbody.innerHTML;
                    
                    // Re-highlight the "YOU" row if present
                    const myUserId = container.getAttribute('data-my-user-id');
                    if (myUserId) {
                        const myRow = document.getElementById(`user-row-${myUserId}`);
                        if (myRow) myRow.classList.add('table-primary');
                    }
                }
                
                countdown = 30;
                updateRefreshText();
            } else {
                location.reload();
            }
        };
        
        xhr.onerror = function() {
            location.reload();
        };
        
        xhr.send();
    }

    const intervalId = setInterval(() => {
        countdown--;
        updateRefreshText();
        
        if (countdown <= 0) {
            refreshTimer.innerText = 'Refreshing...';
            fetchLeaderboard();
        }
    }, 1000);
});

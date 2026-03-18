// static/js/countdown.js
document.addEventListener('DOMContentLoaded', function() {
    const timerElement = document.getElementById('contest-timer');
    if (!timerElement) return;

    let seconds = parseInt(timerElement.getAttribute('data-seconds'), 10);
    const status = timerElement.getAttribute('data-status');

    if (isNaN(seconds) || seconds <= 0 || status === 'ended') {
        if (status !== 'ended') {
            timerElement.textContent = "00:00:00";
            location.reload();
        }
        return;
    }

    function formatTime(sec) {
        let h = Math.floor(sec / 3600);
        let m = Math.floor((sec % 3600) / 60);
        let s = sec % 60;
        return String(h).padStart(2, '0') + ':' + 
               String(m).padStart(2, '0') + ':' + 
               String(s).padStart(2, '0');
    }

    timerElement.textContent = formatTime(seconds);

    const intervalId = setInterval(() => {
        seconds--;
        
        if (seconds <= 0) {
            clearInterval(intervalId);
            timerElement.textContent = "Reloading...";
            timerElement.classList.remove('urgent');
            setTimeout(() => {
                location.reload();
            }, 1000);
            return;
        }

        timerElement.textContent = formatTime(seconds);

        if (status === 'active' && seconds < 600) {
            if (!timerElement.classList.contains('urgent')) {
                timerElement.classList.add('urgent');
            }
        } else {
            timerElement.classList.remove('urgent');
        }
    }, 1000);
});

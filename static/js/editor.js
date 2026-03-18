// static/js/editor.js
document.addEventListener('DOMContentLoaded', function() {
    const editor = document.getElementById('code-editor');
    const clearBtn = document.getElementById('clear-btn');
    const langSelect = document.getElementById('id_language');
    const draftNotice = document.getElementById('draft-notice');
    
    if (!editor) return;

    const storageKey = `draft_${window.PROBLEM_SLUG || 'default'}`;

    // Load saved draft
    const savedDraft = localStorage.getItem(storageKey);
    if (savedDraft && editor.value.trim() === '') {
        editor.value = savedDraft;
        draftNotice.style.display = 'inline-block';
        setTimeout(() => draftNotice.style.display = 'none', 3000);
    }

    // Auto-save logic and stats
    function updateStats() {
        const text = editor.value;
        localStorage.setItem(storageKey, text);
        
        document.getElementById('char-count').innerText = text.length + " Chars";
        const lines = text ? text.split('\n').length : 0;
        document.getElementById('line-count').innerText = lines + " Lines";
    }

    editor.addEventListener('input', updateStats);
    updateStats(); // Initial call

    // Clear Button
    if (clearBtn) {
        clearBtn.addEventListener('click', function() {
            if (confirm("Are you sure you want to clear your code?")) {
                editor.value = '';
                updateStats();
                editor.focus();
            }
        });
    }

    // Advanced Keyboard Controls
    editor.addEventListener('keydown', function(e) {
        // Tab key spacing
        if (e.key === 'Tab') {
            e.preventDefault();
            let start = this.selectionStart;
            let end = this.selectionEnd;
            this.value = this.value.substring(0, start) + "    " + this.value.substring(end);
            this.selectionStart = this.selectionEnd = start + 4;
            updateStats();
        }

        // Ctrl+/ or Cmd+/ Toggle Line Comments
        if ((e.ctrlKey || e.metaKey) && e.key === '/') {
            e.preventDefault();
            let start = this.selectionStart;
            let end = this.selectionEnd;
            let text = this.value;

            // Find line boundaries
            let lineStart = text.lastIndexOf('\n', start - 1) + 1;
            let lineEnd = text.indexOf('\n', end);
            if (lineEnd === -1) lineEnd = text.length;

            let lines = text.substring(lineStart, lineEnd).split('\n');
            let lang = langSelect ? langSelect.value : 'python3';
            let commentChar = lang === 'python3' ? '# ' : '// ';

            // Determine if we are commenting or uncommenting based on the first line
            let isUncommenting = lines[0].trim().startsWith(commentChar.trim());

            let newLines = lines.map(line => {
                if (isUncommenting) {
                    let idx = line.indexOf(commentChar.trim());
                    if (idx !== -1) {
                        return line.slice(0, idx) + line.slice(idx + commentChar.length);
                    }
                    return line;
                } else {
                    return commentChar + line;
                }
            });

            let replacement = newLines.join('\n');
            this.value = text.substring(0, lineStart) + replacement + text.substring(lineEnd);
            
            // Adjust selection roughly
            this.selectionStart = lineStart;
            this.selectionEnd = lineStart + replacement.length;
            updateStats();
        }
    });

    // Submitting form should clear draft
    const form = document.querySelector('form#sub-form');
    if (form) {
        form.addEventListener('submit', function() {
            localStorage.removeItem(storageKey);
        });
    }
});

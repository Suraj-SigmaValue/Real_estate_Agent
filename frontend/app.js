// Expose to global for inline onclick handlers
window.setInput = function(text) {
    document.getElementById('queryInput').value = text;
    document.getElementById('queryInput').focus();
};

document.addEventListener('DOMContentLoaded', () => {
    const queryForm = document.getElementById('queryForm');
    const queryInput = document.getElementById('queryInput');
    const submitBtn = document.getElementById('submitBtn');

    // Left panel elements
    const tracePanel = document.getElementById('tracePanel');
    const traceEmpty = document.getElementById('traceEmpty');
    const traceStatus = document.getElementById('traceStatus');

    // Right panel elements
    const reportPanel = document.getElementById('reportPanel');
    const reportEmpty = document.getElementById('reportEmpty');
    const reportContent = document.getElementById('reportContent');
    const reportStatus = document.getElementById('reportStatus');

    let sse = null;
    let markdown = "";

    function setStatus(el, text, cls) {
        el.textContent = text;
        el.className = `panel-status ${cls}`;
    }

    function resetUI() {
        // Clear trace panel
        tracePanel.innerHTML = '';
        traceEmpty.remove?.(); // remove if exists already
        setStatus(traceStatus, 'running', 'running');

        // Clear report panel
        reportEmpty.classList.add('hidden');
        reportContent.classList.remove('hidden');
        reportContent.innerHTML = '';
        markdown = "";
        setStatus(reportStatus, 'waiting', 'idle');
    }

    function addTraceStep(html, iconClass) {
        const step = document.createElement('div');
        step.className = 'trace-step';
        step.innerHTML = `
            <div class="step-icon ${iconClass}">
                ${iconClass === 'running' ? '⏳' : iconClass === 'success' ? '✓' : iconClass === 'error' ? '✗' : '💡'}
            </div>
            <div class="step-body">${html}</div>
        `;
        tracePanel.appendChild(step);
        tracePanel.scrollTop = tracePanel.scrollHeight;
        return step;
    }

    queryForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const q = queryInput.value.trim();
        if (!q) return;

        resetUI();
        queryInput.value = '';
        queryInput.disabled = true;
        submitBtn.disabled = true;

        if (sse) sse.close();

        const url = `http://127.0.0.1:8000/ask_stream?question=${encodeURIComponent(q)}`;
        sse = new EventSource(url);

        // Track last trace step for appending results
        let lastTraceStep = null;

        sse.onmessage = (event) => {
            const data = JSON.parse(event.data);

            switch (data.type) {
                case 'start':
                    addTraceStep(`<span style="color:var(--text-2)">Initializing ReAct loop...</span>`, 'running');
                    break;

                case 'trace': {
                    // Parse the trace string: ▶ [1] fn_name({args})
                    const raw = data.content;
                    // Extract function name and args for pretty rendering
                    const match = raw.match(/▶ \[(\d+)\] (\w+)\((.+)\)/);
                    if (match) {
                        const [, step, fnName, args] = match;
                        lastTraceStep = addTraceStep(
                            `<span class="fn-name">${fnName}</span><span class="fn-args">(${escapeHtml(args)})</span>`,
                            'running'
                        );
                    } else {
                        lastTraceStep = addTraceStep(`<span>${escapeHtml(raw)}</span>`, 'running');
                    }
                    break;
                }

                case 'trace_update': {
                    // Append result to last trace step
                    if (lastTraceStep) {
                        const body = lastTraceStep.querySelector('.step-body');
                        const icon = lastTraceStep.querySelector('.step-icon');
                        if (data.content.includes('✅')) {
                            body.innerHTML += `<br><span class="step-result">${escapeHtml(data.content)}</span>`;
                            icon.className = 'step-icon success';
                            icon.textContent = '✓';
                        } else if (data.content.includes('❌')) {
                            body.innerHTML += `<br><span class="step-error">${escapeHtml(data.content)}</span>`;
                            icon.className = 'step-icon error';
                            icon.textContent = '✗';
                        }
                    }
                    break;
                }

                case 'trace_finish':
                    addTraceStep(`<span class="step-result">${escapeHtml(data.content)}</span>`, 'success');
                    setStatus(traceStatus, 'complete', 'complete');
                    setStatus(reportStatus, 'streaming', 'running');
                    break;

                case 'report_chunk':
                    markdown += data.content;
                    reportContent.innerHTML = marked.parse(markdown) + '<span class="cursor-blink"></span>';
                    reportPanel.scrollTop = reportPanel.scrollHeight;
                    break;

                case 'done': {
                    // Remove blinker
                    const cursor = reportContent.querySelector('.cursor-blink');
                    if (cursor) cursor.remove();

                    // Show metrics in trace
                    const m = data.metrics;
                    addTraceStep(
                        `<span class="step-time">Completed in ${m.duration_seconds}s · ${m.total_tokens} tokens · $${m.cost_usd}</span>`,
                        'success'
                    );

                    setStatus(reportStatus, 'complete', 'complete');
                    finish();
                    break;
                }
            }
        };

        sse.onerror = () => {
            addTraceStep('<span class="step-error">Connection lost. Check if the server is running.</span>', 'error');
            setStatus(traceStatus, 'error', 'error');
            setStatus(reportStatus, 'error', 'error');
            finish();
        };
    });

    function finish() {
        if (sse) sse.close();
        queryInput.disabled = false;
        submitBtn.disabled = false;
        queryInput.focus();
        const cursor = reportContent.querySelector('.cursor-blink');
        if (cursor) cursor.remove();
    }

    function escapeHtml(str) {
        return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
                  .replace(/"/g, '&quot;').replace(/'/g, '&#039;');
    }
});

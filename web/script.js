/* ═══════════════════════════════════════════════════════
   CK-RECON — CyberKallan Reconnaissance Dashboard
   Main Application Logic
   ═══════════════════════════════════════════════════════ */

// ────────────────────────────────────────────
//  MATRIX RAIN BACKGROUND
// ────────────────────────────────────────────
class MatrixRain {
    constructor(canvas) {
        this.canvas = canvas;
        this.ctx = canvas.getContext('2d');
        this.chars = 'アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン0123456789ABCDEF@#$%&';
        this.fontSize = 14;
        this.columns = 0;
        this.drops = [];
        this.resize();
        window.addEventListener('resize', () => this.resize());
    }

    resize() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
        this.columns = Math.floor(this.canvas.width / this.fontSize);
        this.drops = Array(this.columns).fill(1).map(() => Math.random() * -100);
    }

    draw() {
        this.ctx.fillStyle = 'rgba(4, 8, 16, 0.06)';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);
        this.ctx.fillStyle = '#00f0ff';
        this.ctx.font = `${this.fontSize}px monospace`;

        for (let i = 0; i < this.drops.length; i++) {
            const char = this.chars[Math.floor(Math.random() * this.chars.length)];
            const x = i * this.fontSize;
            const y = this.drops[i] * this.fontSize;

            this.ctx.globalAlpha = Math.random() * 0.3 + 0.1;
            this.ctx.fillText(char, x, y);

            if (y > this.canvas.height && Math.random() > 0.975) {
                this.drops[i] = 0;
            }
            this.drops[i]++;
        }
        this.ctx.globalAlpha = 1;
        requestAnimationFrame(() => this.draw());
    }

    start() {
        this.draw();
    }
}

// ────────────────────────────────────────────
//  TOAST NOTIFICATION SYSTEM
// ────────────────────────────────────────────
class ToastManager {
    constructor() {
        this.container = document.createElement('div');
        this.container.className = 'toast-container';
        document.body.appendChild(this.container);
    }

    show(message, type = 'info', duration = 3000) {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        this.container.appendChild(toast);

        setTimeout(() => {
            toast.classList.add('fade-out');
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }
}

// ────────────────────────────────────────────
//  TERMINAL
// ────────────────────────────────────────────
class Terminal {
    constructor(elementId) {
        this.el = document.getElementById(elementId);
        this.lines = [];
    }

    log(text, type = '') {
        const line = document.createElement('div');
        line.className = 'terminal-line';
        const prompt = document.createElement('span');
        prompt.className = 't-prompt';
        prompt.textContent = 'ck-recon@cyberkallan:~$';
        const content = document.createElement('span');
        content.className = `t-text ${type ? 't-' + type : ''}`;
        content.textContent = ` ${text}`;
        line.appendChild(prompt);
        line.appendChild(content);
        this.el.appendChild(line);
        this.el.scrollTop = this.el.scrollHeight;
        this.lines.push(text);
    }

    info(text) { this.log(text, 'cyan'); }
    success(text) { this.log(text, 'green'); }
    error(text) { this.log(text, 'red'); }
    warn(text) { this.log(text, 'yellow'); }
    muted(text) { this.log(text, 'muted'); }

    separator() {
        const line = document.createElement('div');
        line.className = 'terminal-line';
        line.innerHTML = `<span class="t-text t-muted">${'─'.repeat(60)}</span>`;
        this.el.appendChild(line);
        this.el.scrollTop = this.el.scrollHeight;
    }

    clear() {
        this.el.innerHTML = '';
        this.lines = [];
    }

    getAllText() {
        return this.lines.join('\n');
    }
}

// ────────────────────────────────────────────
//  CK-RECON MAIN APPLICATION
// ────────────────────────────────────────────
class CKRecon {
    constructor() {
        this.target = '';
        this.results = {};
        this.isScanning = false;
        this.scanStartTime = 0;
        this.scanTimer = null;

        // Initialize components
        this.terminal = new Terminal('terminal');
        this.toast = new ToastManager();
        this.matrix = new MatrixRain(document.getElementById('matrix-bg'));
        this.matrix.start();

        // Load scan count
        this.scanCount = parseInt(localStorage.getItem('ck-recon-scan-count') || '0');
        document.getElementById('total-scans').textContent = this.scanCount;

        // Bind events
        this.bindEvents();

        // Console easter egg
        console.log(`
  ╔══════════════════════════════════════════╗
  ║   ██████╗██╗  ██╗    ██████╗ ███████╗   ║
  ║  ██╔════╝██║ ██╔╝    ██╔══██╗██╔════╝   ║
  ║  ██║     █████╔╝     ██████╔╝█████╗     ║
  ║  ██║     ██╔═██╗     ██╔══██╗██╔══╝     ║
  ║  ╚██████╗██║  ██╗    ██║  ██║███████╗   ║
  ║   ╚═════╝╚═╝  ╚═╝    ╚═╝  ╚═╝╚══════╝  ║
  ║                                          ║
  ║  CK-RECON v2.0 by @cyberkallan          ║
  ║  github.com/cyberkallan                  ║
  ╚══════════════════════════════════════════╝
        `);
    }

    bindEvents() {
        // Scan button
        document.getElementById('scan-btn').addEventListener('click', () => this.initScan());

        // Enter key
        document.getElementById('target-input').addEventListener('keydown', (e) => {
            if (e.key === 'Enter') this.initScan();
        });

        // Quick targets
        document.querySelectorAll('.quick-btn[data-target]').forEach(btn => {
            btn.addEventListener('click', () => {
                document.getElementById('target-input').value = btn.dataset.target;
                this.initScan();
            });
        });

        // Demo mode
        document.getElementById('demo-btn').addEventListener('click', () => this.runDemo());

        // Terminal actions
        document.getElementById('clear-terminal').addEventListener('click', () => {
            this.terminal.clear();
            this.toast.show('Terminal cleared', 'success');
        });
        document.getElementById('copy-terminal').addEventListener('click', () => {
            navigator.clipboard.writeText(this.terminal.getAllText()).then(() => {
                this.toast.show('Terminal output copied!', 'success');
            });
        });

        // Export
        document.getElementById('export-btn').addEventListener('click', () => this.exportResults());

        // History
        document.getElementById('history-btn').addEventListener('click', () => this.showHistory());
        document.getElementById('close-history').addEventListener('click', () => this.hideHistory());
        document.getElementById('clear-history').addEventListener('click', () => this.clearHistory());
        document.getElementById('history-modal').addEventListener('click', (e) => {
            if (e.target === e.currentTarget) this.hideHistory();
        });
    }

    // ──── SCAN ORCHESTRATION ────
    async initScan() {
        const input = document.getElementById('target-input').value.trim();
        if (!input) {
            this.toast.show('Please enter a target domain or IP', 'error');
            return;
        }
        if (this.isScanning) {
            this.toast.show('Scan already in progress...', 'error');
            return;
        }

        // Clean target (remove protocol, paths etc.)
        this.target = input.replace(/^https?:\/\//, '').replace(/\/.*$/, '').replace(/:\d+$/, '');
        this.results = {};
        this.isScanning = true;

        // Update UI
        const scanBtn = document.getElementById('scan-btn');
        scanBtn.classList.add('scanning');
        document.getElementById('scan-line').classList.add('active');
        document.getElementById('status-dot').className = 'status-dot scanning';
        document.getElementById('scan-status').textContent = 'SCANNING';
        document.getElementById('current-target').textContent = this.target;
        document.getElementById('progress-container').classList.add('active');
        document.title = `⏳ Scanning ${this.target} | CK-RECON`;

        // Start timer
        this.scanStartTime = performance.now();
        this.scanTimer = setInterval(() => {
            const elapsed = ((performance.now() - this.scanStartTime) / 1000).toFixed(1);
            document.getElementById('scan-time').textContent = `${elapsed}s`;
        }, 100);

        // Reset modules
        this.resetModules();

        // Terminal output
        this.terminal.separator();
        this.terminal.info(`[SCAN] Initiating reconnaissance on: ${this.target}`);
        this.terminal.muted(`[${new Date().toLocaleTimeString()}] Scan started...`);

        // Run modules sequentially
        try {
            await this.runModule('IP Intelligence', 'ip', () => this.scanIP(), 18);
            await this.runModule('DNS Records', 'dns', () => this.scanDNS(), 38);
            await this.runModule('Subdomains', 'subdomain', () => this.scanSubdomains(), 58);
            await this.runModule('SSL/TLS', 'ssl', () => this.scanSSL(), 78);
            await this.runModule('Security Headers', 'headers', () => this.scanHeaders(), 92);
            this.calculateRisk();
            this.updateProgress(100, 'Scan Complete');
        } catch (err) {
            this.terminal.error(`[ERROR] Scan failed: ${err.message}`);
        }

        // Finalize
        clearInterval(this.scanTimer);
        const totalTime = ((performance.now() - this.scanStartTime) / 1000).toFixed(1);
        document.getElementById('scan-time').textContent = `${totalTime}s`;

        this.isScanning = false;
        scanBtn.classList.remove('scanning');
        document.getElementById('scan-line').classList.remove('active');
        document.getElementById('status-dot').className = 'status-dot complete';
        document.getElementById('scan-status').textContent = 'COMPLETE';
        document.getElementById('export-btn').disabled = false;
        document.title = `✅ ${this.target} | CK-RECON`;

        this.terminal.separator();
        this.terminal.success(`[DONE] Reconnaissance complete in ${totalTime}s`);
        this.terminal.info(`[INFO] ${Object.keys(this.results).length} modules returned data`);

        // Save to history
        this.scanCount++;
        localStorage.setItem('ck-recon-scan-count', this.scanCount);
        document.getElementById('total-scans').textContent = this.scanCount;
        this.saveToHistory(this.target, totalTime);

        this.toast.show(`Scan complete in ${totalTime}s`, 'success');
    }

    async runModule(name, moduleId, scanFn, progressTarget) {
        const statusEl = document.getElementById(`${moduleId}-status`);
        const cardEl = document.getElementById(`${moduleId}-module`);
        const bodyEl = document.getElementById(`${moduleId}-body`);

        // Set scanning state
        statusEl.innerHTML = '<span class="status-badge scanning">SCANNING</span>';
        cardEl.classList.add('scanning');
        this.updateProgress(progressTarget - 10, `Scanning: ${name}`);
        this.terminal.log(`[MODULE] ${name}...`);

        // Show skeleton
        bodyEl.innerHTML = `
            <div class="skeleton skeleton-line"></div>
            <div class="skeleton skeleton-line"></div>
            <div class="skeleton skeleton-line"></div>
            <div class="skeleton skeleton-line"></div>
            <div class="skeleton skeleton-line"></div>
        `;

        try {
            const result = await scanFn();
            this.results[moduleId] = result;
            statusEl.innerHTML = '<span class="status-badge done">DONE</span>';
            cardEl.classList.remove('scanning');
            this.updateProgress(progressTarget, `${name} ✓`);
            this.terminal.success(`  ✓ ${name} complete`);
            return result;
        } catch (err) {
            statusEl.innerHTML = '<span class="status-badge error">ERROR</span>';
            cardEl.classList.remove('scanning');
            bodyEl.innerHTML = `<div class="module-placeholder"><div class="placeholder-icon" style="color:var(--accent-red);">⚠</div><p style="color:var(--accent-red);">${err.message || 'Module failed'}</p></div>`;
            this.terminal.error(`  ✗ ${name} failed: ${err.message}`);
            this.updateProgress(progressTarget, `${name} ✗`);
            return null;
        }
    }

    resetModules() {
        ['ip', 'dns', 'subdomain', 'ssl', 'headers', 'score'].forEach(id => {
            document.getElementById(`${id}-status`).innerHTML = '<span class="status-badge idle">IDLE</span>';
            document.getElementById(`${id}-body`).innerHTML = `
                <div class="module-placeholder">
                    <div class="placeholder-icon">◎</div>
                    <p>Awaiting scan target...</p>
                </div>
            `;
            document.getElementById(`${id}-module`).classList.remove('scanning');
        });
        document.getElementById('threat-count').textContent = '0';
        document.getElementById('threat-count').className = 'status-threats';
    }

    updateProgress(percent, label) {
        document.getElementById('progress-fill').style.width = `${percent}%`;
        document.getElementById('progress-percent').textContent = `${Math.round(percent)}%`;
        if (label) document.getElementById('progress-module').textContent = label;
    }

    // ──── MODULE: IP INTELLIGENCE ────
    async scanIP() {
        // Try ip-api.com (HTTP, free with CORS)
        const res = await fetch(`http://ip-api.com/json/${this.target}?fields=status,message,query,country,countryCode,region,regionName,city,zip,lat,lon,timezone,isp,org,as,asname,mobile,proxy,hosting`);
        const data = await res.json();

        if (data.status === 'fail') {
            throw new Error(data.message || 'IP lookup failed');
        }

        const bodyEl = document.getElementById('ip-body');
        bodyEl.innerHTML = `
            <div class="info-grid">
                <div class="info-row">
                    <span class="info-label">IP Address</span>
                    <span class="info-value highlight">${data.query || 'N/A'}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">ISP</span>
                    <span class="info-value">${data.isp || 'N/A'}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Organization</span>
                    <span class="info-value">${data.org || 'N/A'}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">ASN</span>
                    <span class="info-value">${data.as || 'N/A'}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Location</span>
                    <span class="info-value">${data.city || '?'}, ${data.regionName || '?'}, ${data.country || '?'}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Coordinates</span>
                    <span class="info-value">${data.lat || '?'}, ${data.lon || '?'}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Timezone</span>
                    <span class="info-value">${data.timezone || 'N/A'}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Proxy/VPN</span>
                    <span class="info-value ${data.proxy ? 'warning' : 'success'}">${data.proxy ? '⚠ Detected' : '✓ None'}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Hosting</span>
                    <span class="info-value">${data.hosting ? 'Yes (Datacenter)' : 'No (Residential)'}</span>
                </div>
            </div>
        `;

        return data;
    }

    // ──── MODULE: DNS RECORDS ────
    async scanDNS() {
        const types = ['A', 'AAAA', 'MX', 'NS', 'TXT', 'CNAME', 'SOA'];
        const results = {};
        let totalRecords = 0;

        for (const type of types) {
            try {
                const res = await fetch(`https://dns.google/resolve?name=${this.target}&type=${type}`);
                const data = await res.json();
                if (data.Answer && data.Answer.length > 0) {
                    results[type] = data.Answer.map(a => a.data);
                    totalRecords += data.Answer.length;
                    this.terminal.muted(`  → DNS ${type}: ${data.Answer.length} record(s)`);
                }
            } catch (e) {
                // Skip failed type
            }
        }

        const bodyEl = document.getElementById('dns-body');

        if (totalRecords === 0) {
            bodyEl.innerHTML = `<div class="module-placeholder"><div class="placeholder-icon">📡</div><p>No DNS records found</p></div>`;
            return results;
        }

        let html = `
            <div class="dns-table">
                <div class="dns-table-header">
                    <span>TYPE</span>
                    <span>RECORD</span>
                </div>
        `;

        for (const [type, records] of Object.entries(results)) {
            records.forEach(record => {
                html += `
                    <div class="dns-row">
                        <span class="dns-type">${type}</span>
                        <span class="dns-value">${this.escapeHtml(record)}</span>
                    </div>
                `;
            });
        }

        html += '</div>';
        bodyEl.innerHTML = html;

        return results;
    }

    // ──── MODULE: SUBDOMAIN DISCOVERY ────
    async scanSubdomains() {
        let subdomains = [];

        // Try crt.sh directly first
        try {
            const res = await fetch(`https://crt.sh/?q=%25.${this.target}&output=json`, {
                signal: AbortSignal.timeout(15000)
            });
            if (res.ok) {
                const data = await res.json();
                subdomains = [...new Set(
                    data.map(d => d.name_value)
                        .join('\n')
                        .split('\n')
                        .map(s => s.trim().toLowerCase())
                        .filter(s => s && s.includes(this.target) && !s.startsWith('*'))
                )].sort();
            }
        } catch (e) {
            // Try CORS proxy fallback
            try {
                this.terminal.warn('  ⚡ crt.sh direct blocked, trying proxy...');
                const proxyUrl = `https://api.allorigins.win/raw?url=${encodeURIComponent(`https://crt.sh/?q=%25.${this.target}&output=json`)}`;
                const res = await fetch(proxyUrl, {
                    signal: AbortSignal.timeout(20000)
                });
                if (res.ok) {
                    const data = await res.json();
                    subdomains = [...new Set(
                        data.map(d => d.name_value)
                            .join('\n')
                            .split('\n')
                            .map(s => s.trim().toLowerCase())
                            .filter(s => s && s.includes(this.target) && !s.startsWith('*'))
                    )].sort();
                }
            } catch (e2) {
                this.terminal.warn('  ⚡ Subdomain discovery limited (CORS). Run locally for full results.');
            }
        }

        const bodyEl = document.getElementById('subdomain-body');

        if (subdomains.length === 0) {
            bodyEl.innerHTML = `
                <div class="module-placeholder">
                    <div class="placeholder-icon">🔍</div>
                    <p>No subdomains discovered via CT logs.<br>Try running locally for better results.</p>
                </div>
            `;
            return subdomains;
        }

        // Limit display to 100 for performance
        const displaySubs = subdomains.slice(0, 100);
        let html = `
            <div class="subdomain-header">
                <div>
                    <span class="subdomain-count">${subdomains.length}</span>
                    <span class="subdomain-label"> FOUND</span>
                </div>
            </div>
            <div class="subdomain-list">
        `;
        displaySubs.forEach(sub => {
            html += `<div class="subdomain-item">${this.escapeHtml(sub)}</div>`;
        });
        if (subdomains.length > 100) {
            html += `<div class="subdomain-item" style="color:var(--text-muted);">... and ${subdomains.length - 100} more</div>`;
        }
        html += '</div>';
        bodyEl.innerHTML = html;

        this.terminal.info(`  → Found ${subdomains.length} unique subdomains`);
        return subdomains;
    }

    // ──── MODULE: SSL/TLS ────
    async scanSSL() {
        let sslData = null;

        try {
            const res = await fetch(`https://crt.sh/?q=${this.target}&output=json&exclude=expired`, {
                signal: AbortSignal.timeout(12000)
            });
            if (res.ok) {
                const data = await res.json();
                if (data.length > 0) {
                    // Get the most recent certificate
                    sslData = data.sort((a, b) => new Date(b.not_before) - new Date(a.not_before))[0];
                }
            }
        } catch (e) {
            try {
                const proxyUrl = `https://api.allorigins.win/raw?url=${encodeURIComponent(`https://crt.sh/?q=${this.target}&output=json&exclude=expired`)}`;
                const res = await fetch(proxyUrl, { signal: AbortSignal.timeout(15000) });
                if (res.ok) {
                    const data = await res.json();
                    if (data.length > 0) {
                        sslData = data.sort((a, b) => new Date(b.not_before) - new Date(a.not_before))[0];
                    }
                }
            } catch (e2) {
                // fallback
            }
        }

        const bodyEl = document.getElementById('ssl-body');

        if (!sslData) {
            bodyEl.innerHTML = `
                <div class="module-placeholder">
                    <div class="placeholder-icon">🔒</div>
                    <p>SSL data unavailable. Run locally for full analysis.</p>
                </div>
            `;
            return null;
        }

        const notBefore = new Date(sslData.not_before);
        const notAfter = new Date(sslData.not_after);
        const now = new Date();
        const totalDays = (notAfter - notBefore) / (1000 * 60 * 60 * 24);
        const daysLeft = Math.max(0, Math.floor((notAfter - now) / (1000 * 60 * 60 * 24)));
        const daysUsed = totalDays - daysLeft;
        const percentUsed = Math.min(100, Math.max(0, (daysUsed / totalDays) * 100));
        const isValid = now >= notBefore && now <= notAfter;

        let barColor;
        if (daysLeft > 60) barColor = 'var(--accent-green)';
        else if (daysLeft > 30) barColor = 'var(--accent-orange)';
        else barColor = 'var(--accent-red)';

        bodyEl.innerHTML = `
            <div class="ssl-status-badge ${isValid ? 'valid' : 'invalid'}">
                ${isValid ? '✓ VALID' : '✗ EXPIRED'}
            </div>
            <div class="info-grid">
                <div class="info-row">
                    <span class="info-label">Issuer</span>
                    <span class="info-value">${this.escapeHtml(sslData.issuer_name || 'N/A')}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Subject</span>
                    <span class="info-value">${this.escapeHtml(sslData.common_name || sslData.name_value || 'N/A')}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Valid From</span>
                    <span class="info-value">${notBefore.toLocaleDateString()}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Expires</span>
                    <span class="info-value ${daysLeft < 30 ? 'danger' : ''}">${notAfter.toLocaleDateString()}</span>
                </div>
                <div class="info-row">
                    <span class="info-label">Serial #</span>
                    <span class="info-value">${(sslData.serial_number || 'N/A').substring(0, 20)}...</span>
                </div>
            </div>
            <div class="ssl-expiry-section">
                <div class="info-row">
                    <span class="info-label">Days Remaining</span>
                    <span class="info-value ${daysLeft < 30 ? 'danger' : daysLeft < 60 ? 'warning' : 'success'}">${daysLeft} days</span>
                </div>
                <div class="ssl-expiry-bar">
                    <div class="ssl-expiry-fill" style="width: ${100 - percentUsed}%; background: ${barColor};"></div>
                </div>
            </div>
        `;

        return { ...sslData, daysLeft, isValid };
    }

    // ──── MODULE: SECURITY HEADERS ────
    async scanHeaders() {
        const bodyEl = document.getElementById('headers-body');

        // We check common security headers by attempting to fetch the target
        // Due to CORS, we may not be able to read all headers, but we try
        const requiredHeaders = [
            { name: 'Strict-Transport-Security', key: 'strict-transport-security', desc: 'HSTS' },
            { name: 'Content-Security-Policy', key: 'content-security-policy', desc: 'CSP' },
            { name: 'X-Content-Type-Options', key: 'x-content-type-options', desc: 'XCTO' },
            { name: 'X-Frame-Options', key: 'x-frame-options', desc: 'XFO' },
            { name: 'Referrer-Policy', key: 'referrer-policy', desc: 'RP' },
            { name: 'Permissions-Policy', key: 'permissions-policy', desc: 'PP' },
            { name: 'X-XSS-Protection', key: 'x-xss-protection', desc: 'XXSS' },
        ];

        let headerResults = {};
        let fetchSuccess = false;

        try {
            const res = await fetch(`https://${this.target}`, {
                method: 'HEAD',
                mode: 'cors',
                signal: AbortSignal.timeout(8000)
            });
            fetchSuccess = true;
            requiredHeaders.forEach(h => {
                headerResults[h.name] = res.headers.has(h.key);
            });
        } catch (e) {
            // CORS will block most cross-origin HEAD requests
            // Simulate analysis based on common defaults
            this.terminal.warn('  ⚡ Headers check limited (CORS). Showing analysis guidance.');
            requiredHeaders.forEach(h => {
                headerResults[h.name] = null; // unknown
            });
        }

        const present = Object.values(headerResults).filter(v => v === true).length;
        const total = requiredHeaders.length;
        const unknown = Object.values(headerResults).filter(v => v === null).length;
        const score = unknown === total ? null : Math.round((present / total) * 100);

        let html = '';
        requiredHeaders.forEach(h => {
            const val = headerResults[h.name];
            let statusHtml;
            if (val === true) {
                statusHtml = '<span class="header-result present">✓ SET</span>';
            } else if (val === false) {
                statusHtml = '<span class="header-result missing">✗ MISSING</span>';
            } else {
                statusHtml = '<span class="header-result" style="color:var(--text-muted);">? UNKNOWN</span>';
            }
            html += `
                <div class="header-check">
                    <span class="header-name">${h.name}</span>
                    ${statusHtml}
                </div>
            `;
        });

        if (score !== null) {
            let scoreColor;
            if (score >= 70) scoreColor = 'var(--accent-green)';
            else if (score >= 40) scoreColor = 'var(--accent-orange)';
            else scoreColor = 'var(--accent-red)';

            html += `
                <div class="headers-score">
                    <div class="headers-score-label">
                        <span style="color:var(--text-secondary)">Header Score</span>
                        <span style="color:${scoreColor};font-weight:600">${score}%</span>
                    </div>
                    <div class="headers-score-bar">
                        <div class="headers-score-fill" style="width:${score}%;background:${scoreColor}"></div>
                    </div>
                </div>
            `;
        } else {
            html += `
                <div class="headers-score">
                    <p style="color:var(--text-muted);font-family:var(--font-mono);font-size:11px;margin-top:8px;">
                        ⚡ CORS restrictions prevent direct header checks from browser. Deploy locally or use a backend proxy for full analysis.
                    </p>
                </div>
            `;
        }

        bodyEl.innerHTML = html;
        return { headerResults, score, fetchSuccess };
    }

    // ──── MODULE: RISK ASSESSMENT ────
    calculateRisk() {
        const statusEl = document.getElementById('score-status');
        const bodyEl = document.getElementById('score-body');
        statusEl.innerHTML = '<span class="status-badge scanning">CALCULATING</span>';

        let score = 100; // Start at 100 (best), subtract for issues
        let issues = [];
        let positives = [];

        // Check IP data
        const ipData = this.results.ip;
        if (ipData) {
            if (ipData.proxy) { score -= 10; issues.push('Proxy/VPN detected'); }
            if (ipData.hosting) { positives.push('Datacenter hosted'); }
            else { positives.push('Residential IP'); }
        } else {
            score -= 5;
            issues.push('IP data unavailable');
        }

        // Check DNS
        const dnsData = this.results.dns;
        if (dnsData) {
            if (!dnsData.MX || dnsData.MX.length === 0) { score -= 5; issues.push('No MX records'); }
            if (dnsData.TXT && dnsData.TXT.some(t => t.includes('v=spf1'))) {
                positives.push('SPF record present');
            } else {
                score -= 10;
                issues.push('No SPF record found');
            }
            if (dnsData.TXT && dnsData.TXT.some(t => t.includes('v=DMARC1'))) {
                positives.push('DMARC record present');
            } else {
                score -= 5;
                issues.push('No DMARC record');
            }
            if (dnsData.A) positives.push(`${dnsData.A.length} A record(s)`);
            if (dnsData.AAAA) positives.push('IPv6 support (AAAA)');
        } else {
            score -= 15;
            issues.push('DNS lookup failed');
        }

        // Check SSL
        const sslData = this.results.ssl;
        if (sslData) {
            if (sslData.isValid) {
                positives.push('Valid SSL certificate');
                if (sslData.daysLeft < 30) { score -= 15; issues.push(`SSL expires in ${sslData.daysLeft} days`); }
                else if (sslData.daysLeft < 60) { score -= 5; issues.push(`SSL expires in ${sslData.daysLeft} days`); }
            } else {
                score -= 25;
                issues.push('SSL certificate expired/invalid');
            }
        }

        // Check Security Headers
        const headerData = this.results.headers;
        if (headerData && headerData.score !== null) {
            if (headerData.score < 40) { score -= 15; issues.push('Poor security headers'); }
            else if (headerData.score < 70) { score -= 8; issues.push('Moderate security headers'); }
            else { positives.push('Good security headers'); }
        }

        // Clamp score
        score = Math.max(0, Math.min(100, score));

        // Determine risk level
        let riskLevel, riskColor;
        if (score >= 80) { riskLevel = 'LOW RISK'; riskColor = 'var(--accent-green)'; }
        else if (score >= 60) { riskLevel = 'MODERATE'; riskColor = 'var(--accent-yellow)'; }
        else if (score >= 40) { riskLevel = 'ELEVATED'; riskColor = 'var(--accent-orange)'; }
        else { riskLevel = 'HIGH RISK'; riskColor = 'var(--accent-red)'; }

        // SVG circular gauge
        const radius = 58;
        const circumference = 2 * Math.PI * radius;
        const dashOffset = circumference - (score / 100) * circumference;

        let breakdownHtml = '';
        issues.forEach(i => {
            breakdownHtml += `<div class="score-item"><span class="score-item-label">⚠ ${i}</span><span style="color:var(--accent-red)">−</span></div>`;
        });
        positives.forEach(p => {
            breakdownHtml += `<div class="score-item"><span class="score-item-label">✓ ${p}</span><span style="color:var(--accent-green)">+</span></div>`;
        });

        bodyEl.innerHTML = `
            <div class="score-display">
                <div class="score-circle-wrapper">
                    <svg width="140" height="140" viewBox="0 0 140 140">
                        <circle class="score-circle-bg" cx="70" cy="70" r="${radius}"/>
                        <circle class="score-circle-fill" cx="70" cy="70" r="${radius}"
                            stroke="${riskColor}"
                            stroke-dasharray="${circumference}"
                            stroke-dashoffset="${dashOffset}"
                        />
                    </svg>
                    <div class="score-value">
                        <span class="score-number" style="color:${riskColor}">${score}</span>
                        <span class="score-label" style="color:${riskColor}">${riskLevel}</span>
                    </div>
                </div>
                <div class="score-breakdown">
                    ${breakdownHtml}
                </div>
            </div>
        `;

        // Update threat count
        const threatEl = document.getElementById('threat-count');
        threatEl.textContent = issues.length;
        if (issues.length > 3) { threatEl.className = 'status-threats danger'; }
        else if (issues.length > 0) { threatEl.className = 'status-threats warning'; }

        statusEl.innerHTML = '<span class="status-badge done">DONE</span>';
        this.terminal.info(`  → Risk Score: ${score}/100 (${riskLevel})`);
        this.terminal.info(`  → ${issues.length} issue(s), ${positives.length} positive(s)`);

        this.results.score = { score, riskLevel, issues, positives };
    }

    // ──── DEMO MODE ────
    async runDemo() {
        if (this.isScanning) {
            this.toast.show('Scan in progress...', 'error');
            return;
        }

        document.getElementById('target-input').value = 'example.com';
        this.target = 'example.com';
        this.results = {};
        this.isScanning = true;

        const scanBtn = document.getElementById('scan-btn');
        scanBtn.classList.add('scanning');
        document.getElementById('scan-line').classList.add('active');
        document.getElementById('status-dot').className = 'status-dot scanning';
        document.getElementById('scan-status').textContent = 'DEMO MODE';
        document.getElementById('current-target').textContent = 'example.com';
        document.getElementById('progress-container').classList.add('active');

        this.terminal.separator();
        this.terminal.info('[DEMO] Running demonstration with example.com...');
        this.terminal.warn('[DEMO] Using simulated data for showcase');

        this.resetModules();

        // Simulate IP Module
        this.updateProgress(15, 'IP Intelligence');
        await this.sleep(600);
        document.getElementById('ip-status').innerHTML = '<span class="status-badge done">DONE</span>';
        document.getElementById('ip-body').innerHTML = `
            <div class="info-grid">
                <div class="info-row"><span class="info-label">IP Address</span><span class="info-value highlight">93.184.216.34</span></div>
                <div class="info-row"><span class="info-label">ISP</span><span class="info-value">Edgecast Inc.</span></div>
                <div class="info-row"><span class="info-label">Organization</span><span class="info-value">Verizon Digital Media</span></div>
                <div class="info-row"><span class="info-label">ASN</span><span class="info-value">AS15133 Edgecast Inc.</span></div>
                <div class="info-row"><span class="info-label">Location</span><span class="info-value">Los Angeles, California, US</span></div>
                <div class="info-row"><span class="info-label">Coordinates</span><span class="info-value">34.0544, -118.2441</span></div>
                <div class="info-row"><span class="info-label">Timezone</span><span class="info-value">America/Los_Angeles</span></div>
                <div class="info-row"><span class="info-label">Proxy/VPN</span><span class="info-value success">✓ None</span></div>
                <div class="info-row"><span class="info-label">Hosting</span><span class="info-value">Yes (Datacenter)</span></div>
            </div>
        `;
        this.terminal.success('  ✓ IP Intelligence complete');

        // Simulate DNS Module
        this.updateProgress(35, 'DNS Records');
        await this.sleep(500);
        document.getElementById('dns-status').innerHTML = '<span class="status-badge done">DONE</span>';
        document.getElementById('dns-body').innerHTML = `
            <div class="dns-table">
                <div class="dns-table-header"><span>TYPE</span><span>RECORD</span></div>
                <div class="dns-row"><span class="dns-type">A</span><span class="dns-value">93.184.216.34</span></div>
                <div class="dns-row"><span class="dns-type">AAAA</span><span class="dns-value">2606:2800:220:1:248:1893:25c8:1946</span></div>
                <div class="dns-row"><span class="dns-type">NS</span><span class="dns-value">a.iana-servers.net</span></div>
                <div class="dns-row"><span class="dns-type">NS</span><span class="dns-value">b.iana-servers.net</span></div>
                <div class="dns-row"><span class="dns-type">MX</span><span class="dns-value">0 .</span></div>
                <div class="dns-row"><span class="dns-type">TXT</span><span class="dns-value">v=spf1 -all</span></div>
                <div class="dns-row"><span class="dns-type">SOA</span><span class="dns-value">ns.icann.org hostmaster.icann.org</span></div>
            </div>
        `;
        this.terminal.success('  ✓ DNS Records complete (7 records)');

        // Simulate Subdomain Module
        this.updateProgress(55, 'Subdomains');
        await this.sleep(700);
        document.getElementById('subdomain-status').innerHTML = '<span class="status-badge done">DONE</span>';
        const demoSubs = ['www.example.com', 'mail.example.com', 'dev.example.com', 'api.example.com', 'staging.example.com', 'cdn.example.com', 'admin.example.com', 'test.example.com'];
        let subHtml = `<div class="subdomain-header"><div><span class="subdomain-count">${demoSubs.length}</span><span class="subdomain-label"> FOUND</span></div></div><div class="subdomain-list">`;
        demoSubs.forEach(s => subHtml += `<div class="subdomain-item">${s}</div>`);
        subHtml += '</div>';
        document.getElementById('subdomain-body').innerHTML = subHtml;
        this.terminal.success('  ✓ Subdomains complete (8 found)');

        // Simulate SSL Module
        this.updateProgress(75, 'SSL/TLS');
        await this.sleep(400);
        document.getElementById('ssl-status').innerHTML = '<span class="status-badge done">DONE</span>';
        document.getElementById('ssl-body').innerHTML = `
            <div class="ssl-status-badge valid">✓ VALID</div>
            <div class="info-grid">
                <div class="info-row"><span class="info-label">Issuer</span><span class="info-value">DigiCert Global G2</span></div>
                <div class="info-row"><span class="info-label">Subject</span><span class="info-value">www.example.org</span></div>
                <div class="info-row"><span class="info-label">Valid From</span><span class="info-value">1/30/2025</span></div>
                <div class="info-row"><span class="info-label">Expires</span><span class="info-value">3/1/2026</span></div>
                <div class="info-row"><span class="info-label">Serial #</span><span class="info-value">0F:AA:12:D5:C3:E5...</span></div>
            </div>
            <div class="ssl-expiry-section">
                <div class="info-row"><span class="info-label">Days Remaining</span><span class="info-value success">258 days</span></div>
                <div class="ssl-expiry-bar"><div class="ssl-expiry-fill" style="width:65%;background:var(--accent-green)"></div></div>
            </div>
        `;
        this.terminal.success('  ✓ SSL/TLS complete');

        // Simulate Security Headers
        this.updateProgress(90, 'Security Headers');
        await this.sleep(400);
        document.getElementById('headers-status').innerHTML = '<span class="status-badge done">DONE</span>';
        document.getElementById('headers-body').innerHTML = `
            <div class="header-check"><span class="header-name">Strict-Transport-Security</span><span class="header-result present">✓ SET</span></div>
            <div class="header-check"><span class="header-name">Content-Security-Policy</span><span class="header-result missing">✗ MISSING</span></div>
            <div class="header-check"><span class="header-name">X-Content-Type-Options</span><span class="header-result present">✓ SET</span></div>
            <div class="header-check"><span class="header-name">X-Frame-Options</span><span class="header-result present">✓ SET</span></div>
            <div class="header-check"><span class="header-name">Referrer-Policy</span><span class="header-result missing">✗ MISSING</span></div>
            <div class="header-check"><span class="header-name">Permissions-Policy</span><span class="header-result missing">✗ MISSING</span></div>
            <div class="header-check"><span class="header-name">X-XSS-Protection</span><span class="header-result present">✓ SET</span></div>
            <div class="headers-score">
                <div class="headers-score-label"><span style="color:var(--text-secondary)">Header Score</span><span style="color:var(--accent-orange);font-weight:600">57%</span></div>
                <div class="headers-score-bar"><div class="headers-score-fill" style="width:57%;background:var(--accent-orange)"></div></div>
            </div>
        `;
        this.terminal.success('  ✓ Security Headers complete (57%)');

        // Risk Score
        this.updateProgress(98, 'Risk Assessment');
        await this.sleep(400);
        const radius = 58;
        const circumference = 2 * Math.PI * radius;
        const score = 72;
        const dashOffset = circumference - (score / 100) * circumference;

        document.getElementById('score-status').innerHTML = '<span class="status-badge done">DONE</span>';
        document.getElementById('score-body').innerHTML = `
            <div class="score-display">
                <div class="score-circle-wrapper">
                    <svg width="140" height="140" viewBox="0 0 140 140">
                        <circle class="score-circle-bg" cx="70" cy="70" r="${radius}"/>
                        <circle class="score-circle-fill" cx="70" cy="70" r="${radius}"
                            stroke="var(--accent-yellow)"
                            stroke-dasharray="${circumference}"
                            stroke-dashoffset="${dashOffset}"
                        />
                    </svg>
                    <div class="score-value">
                        <span class="score-number" style="color:var(--accent-yellow)">72</span>
                        <span class="score-label" style="color:var(--accent-yellow)">MODERATE</span>
                    </div>
                </div>
                <div class="score-breakdown">
                    <div class="score-item"><span class="score-item-label">⚠ No DMARC record</span><span style="color:var(--accent-red)">−</span></div>
                    <div class="score-item"><span class="score-item-label">⚠ Missing CSP header</span><span style="color:var(--accent-red)">−</span></div>
                    <div class="score-item"><span class="score-item-label">⚠ Moderate security headers</span><span style="color:var(--accent-red)">−</span></div>
                    <div class="score-item"><span class="score-item-label">✓ Valid SSL certificate</span><span style="color:var(--accent-green)">+</span></div>
                    <div class="score-item"><span class="score-item-label">✓ SPF record present</span><span style="color:var(--accent-green)">+</span></div>
                    <div class="score-item"><span class="score-item-label">✓ IPv6 support</span><span style="color:var(--accent-green)">+</span></div>
                </div>
            </div>
        `;

        document.getElementById('threat-count').textContent = '3';
        document.getElementById('threat-count').className = 'status-threats warning';

        this.updateProgress(100, 'Demo Complete');

        // Finalize
        this.isScanning = false;
        scanBtn.classList.remove('scanning');
        document.getElementById('scan-line').classList.remove('active');
        document.getElementById('status-dot').className = 'status-dot complete';
        document.getElementById('scan-status').textContent = 'DEMO DONE';
        document.getElementById('export-btn').disabled = false;
        document.title = '✅ Demo | CK-RECON';

        this.terminal.separator();
        this.terminal.success('[DEMO] Demonstration complete!');
        this.terminal.info('[INFO] Try a real scan with any domain or IP');
        this.toast.show('Demo complete! Try scanning a real target.', 'success');
    }

    // ──── EXPORT ────
    exportResults() {
        if (Object.keys(this.results).length === 0) {
            this.toast.show('No results to export', 'error');
            return;
        }

        const exportData = {
            tool: 'CK-RECON v2.0',
            author: '@cyberkallan',
            target: this.target,
            timestamp: new Date().toISOString(),
            results: this.results,
            terminal: this.terminal.getAllText()
        };

        const blob = new Blob([JSON.stringify(exportData, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `ck-recon_${this.target}_${Date.now()}.json`;
        a.click();
        URL.revokeObjectURL(url);

        this.toast.show('Results exported as JSON!', 'success');
        this.terminal.success('[EXPORT] Results saved to JSON file');
    }

    // ──── HISTORY ────
    showHistory() {
        const modal = document.getElementById('history-modal');
        const listEl = document.getElementById('history-list');
        const history = JSON.parse(localStorage.getItem('ck-recon-history') || '[]');

        if (history.length === 0) {
            listEl.innerHTML = '<p class="history-empty">No scans yet. Start your first recon!</p>';
        } else {
            listEl.innerHTML = history.map(h => `
                <div class="history-item" data-target="${h.target}">
                    <span class="history-target">${h.target}</span>
                    <span class="history-date">${h.date} • ${h.time}s</span>
                </div>
            `).join('');

            // Click to rescan
            listEl.querySelectorAll('.history-item').forEach(item => {
                item.addEventListener('click', () => {
                    document.getElementById('target-input').value = item.dataset.target;
                    this.hideHistory();
                    this.initScan();
                });
            });
        }

        modal.classList.add('active');
    }

    hideHistory() {
        document.getElementById('history-modal').classList.remove('active');
    }

    clearHistory() {
        localStorage.removeItem('ck-recon-history');
        localStorage.setItem('ck-recon-scan-count', '0');
        this.scanCount = 0;
        document.getElementById('total-scans').textContent = '0';
        document.getElementById('history-list').innerHTML = '<p class="history-empty">History cleared!</p>';
        this.toast.show('Scan history cleared', 'success');
    }

    saveToHistory(target, time) {
        const history = JSON.parse(localStorage.getItem('ck-recon-history') || '[]');
        history.unshift({
            target,
            date: new Date().toLocaleDateString(),
            time,
            timestamp: Date.now()
        });
        // Keep last 50 scans
        if (history.length > 50) history.length = 50;
        localStorage.setItem('ck-recon-history', JSON.stringify(history));
    }

    // ──── UTILITIES ────
    escapeHtml(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// ────────────────────────────────────────────
//  INITIALIZE APPLICATION
// ────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    window.ckRecon = new CKRecon();
});

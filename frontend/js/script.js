document.addEventListener('DOMContentLoaded', () => {
    // --- Auth Check ---
    const token = localStorage.getItem('token');
    if (!token && window.location.pathname === '/dashboard') {
        window.location.href = '/login';
        return;
    }

    const userName = localStorage.getItem('user_name') || 'Forge Master';
    document.getElementById('user-display-name').textContent = userName;
    if (document.getElementById('welcome-name')) {
        document.getElementById('welcome-name').textContent = userName;
    }

    // --- State ---
    const state = {
        currentPage: 'home',
        features: [],
        keywords: [],
        history: [],
        generatedContent: null
    };

    // --- DOM Elements ---
    const pages = document.querySelectorAll('.page');
    const navLinks = document.querySelectorAll('.nav-links li[data-page]');
    const productForm = document.getElementById('product-form');
    const featureInput = document.getElementById('feature-input');
    const keywordInput = document.getElementById('keyword-input');
    const featuresContainer = document.getElementById('features-container');
    const keywordsContainer = document.getElementById('keywords-container');
    const outputSection = document.getElementById('output-section');
    const formCard = document.querySelector('.form-card');
    const toast = document.getElementById('toast');

    // --- Navigation ---
    function navigateTo(pageId) {
        state.currentPage = pageId;
        pages.forEach(p => p.classList.remove('active'));
        const targetPage = document.getElementById(`${pageId}-page`);
        if (targetPage) targetPage.classList.add('active');

        navLinks.forEach(link => {
            link.classList.toggle('active', link.dataset.page === pageId);
        });

        document.getElementById('page-title').textContent = 
            pageId.charAt(0).toUpperCase() + pageId.slice(1);

        if (pageId === 'history') loadHistory();
        if (pageId === 'home') updateStats();
    }

    navLinks.forEach(link => {
        link.addEventListener('click', () => navigateTo(link.dataset.page));
    });

    document.querySelectorAll('.start-gen-btn').forEach(btn => {
        btn.addEventListener('click', () => navigateTo('generator'));
    });

    document.getElementById('logout-btn').addEventListener('click', () => {
        localStorage.clear();
        window.location.href = '/';
    });

    // --- Tag Logic ---
    function addTag(type, value) {
        if (!value.trim()) return;
        const list = type === 'feature' ? state.features : state.keywords;
        if (list.includes(value)) return;
        list.push(value);
        renderTags(type);
    }

    function renderTags(type) {
        const container = type === 'feature' ? featuresContainer : keywordsContainer;
        const list = type === 'feature' ? state.features : state.keywords;
        const input = type === 'feature' ? featureInput : keywordInput;

        container.querySelectorAll('.tag').forEach(t => t.remove());
        list.forEach((val, index) => {
            const tag = document.createElement('div');
            tag.className = 'tag';
            tag.innerHTML = `${val} <i class="fas fa-times" onclick="removeTag('${type}', ${index})"></i>`;
            container.insertBefore(tag, input);
        });
        input.focus();
    }

    window.removeTag = (type, index) => {
        const list = type === 'feature' ? state.features : state.keywords;
        list.splice(index, 1);
        renderTags(type);
    };

    featureInput.addEventListener('keydown', e => {
        if (e.key === 'Enter') { e.preventDefault(); addTag('feature', e.target.value); e.target.value = ''; }
    });

    keywordInput.addEventListener('keydown', e => {
        if (e.key === 'Enter') { e.preventDefault(); addTag('keyword', e.target.value); e.target.value = ''; }
    });

    // --- API Calls ---
    async function apiFetch(endpoint, options = {}) {
        const headers = {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
            ...options.headers
        };
        const res = await fetch(endpoint, { ...options, headers });
        if (res.status === 401) {
            localStorage.clear();
            window.location.href = '/login';
            return;
        }
        return res;
    }

    productForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = document.getElementById('generate-btn');
        btn.disabled = true;
        btn.querySelector('.loading-spinner').classList.remove('hidden');
        btn.querySelector('.btn-text').textContent = 'Forging...';

        const payload = {
            name: document.getElementById('p-name').value,
            category: document.getElementById('p-category').value,
            features: state.features,
            specs: {},
            keywords: state.keywords,
            tone: document.getElementById('p-tone').value
        };

        try {
            const res = await apiFetch('/api/generate/full', {
                method: 'POST',
                body: JSON.stringify(payload)
            });
            if (res.ok) {
                const data = await res.json();
                displayResults(data);
                showToast('Content Forged Successfully!');
            } else {
                showToast('Generation failed', 'error');
            }
        } catch (err) {
            showToast('Connection error', 'error');
        } finally {
            btn.disabled = false;
            btn.querySelector('.loading-spinner').classList.add('hidden');
            btn.querySelector('.btn-text').textContent = 'Forge All Content';
        }
    });

    function displayResults(data) {
        state.generatedContent = data;
        formCard.classList.add('hidden');
        
        // Reset animation and show output
        outputSection.classList.remove('fade-in-up');
        void outputSection.offsetWidth; // Trigger reflow
        outputSection.classList.remove('hidden');
        outputSection.classList.add('fade-in-up');

        // Reset tabs to description
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
        document.querySelector('[data-tab="tab-desc"]').classList.add('active');
        document.getElementById('tab-desc').classList.add('active');

        document.getElementById('desc-output').innerHTML = `<p>${data.description.replace(/\n/g, '<br>')}</p>`;
        
        document.getElementById('bullets-output').innerHTML = data.bullets.map(b => `<li>${b}</li>`).join('');
        
        document.getElementById('usage-output').innerHTML = data.usage_suggestions.map(u => `
            <div class="usage-card glass">
                <i class="fas fa-lightbulb"></i>
                <p>${u}</p>
            </div>
        `).join('');

        document.getElementById('variations-output').innerHTML = Object.entries(data.variations).map(([tone, text]) => `
            <div class="variation-item">
                <span class="variation-tag tone-${tone}">${tone.toUpperCase()}</span>
                <p>${text}</p>
            </div>
        `).join('');

        if (data.analysis) {
            document.getElementById('analysis-output').innerHTML = `
                <div class="analysis-card">
                    <h5>Readability</h5>
                    <div class="score-ring">${data.analysis.readability_score || 0}%</div>
                    <p>${data.analysis.readability_feedback || ''}</p>
                </div>
                <div class="analysis-card">
                    <h5>SEO Score</h5>
                    <div class="score-ring">${data.analysis.seo_score || 0}%</div>
                    <p>${data.analysis.seo_feedback || ''}</p>
                </div>
            `;
        }
    }

    async function loadHistory() {
        const res = await apiFetch('/api/history');
        if (!res.ok) return;
        const data = await res.json();
        const list = document.getElementById('history-list');
        list.innerHTML = data.map(item => `
            <tr>
                <td><strong>${item.name}</strong></td>
                <td>${item.category}</td>
                <td>${new Date(item.created_at).toLocaleDateString()}</td>
                <td>
                    <button class="btn-text" onclick="viewHistory('${item.id}')">View</button>
                    <button class="btn-text text-error" onclick="deleteHistory('${item.id}')">Delete</button>
                </td>
            </tr>
        `).join('');
    }

    window.viewHistory = async (id) => {
        const res = await apiFetch(`/api/history/${id}`);
        if (!res.ok) return;
        const data = await res.json();
        
        // Transform history data to display format
        const formatted = {
            description: data.content.find(c => c.type === 'description')?.content || '',
            bullets: JSON.parse(data.content.find(c => c.type === 'bullets')?.content || '[]'),
            usage_suggestions: JSON.parse(data.content.find(c => c.type === 'usage')?.content || '[]'),
            variations: JSON.parse(data.content.find(c => c.type === 'variations')?.content || '{}'),
            analysis: JSON.parse(data.content.find(c => c.type === 'analysis')?.content || '{}')
        };

        navigateTo('generator');
        displayResults(formatted);
    };

    window.deleteHistory = async (id) => {
        if (!confirm('Are you sure?')) return;
        await apiFetch(`/api/history/${id}`, { method: 'DELETE' });
        loadHistory();
        showToast('Deleted');
    };

    async function updateStats() {
        const res = await apiFetch('/api/history');
        if (!res.ok) return;
        const data = await res.json();
        const count = data.length;
        if (document.getElementById('stat-total-gens')) document.getElementById('stat-total-gens').textContent = count;
        if (document.getElementById('dash-total-gens')) document.getElementById('dash-total-gens').textContent = count;
    }

    // --- Utilities ---
    function showToast(msg, type = 'success') {
        toast.textContent = msg;
        toast.className = `toast ${type}`;
        toast.classList.remove('hidden');
        setTimeout(() => toast.classList.add('hidden'), 3000);
    }

    document.querySelectorAll('.copy-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const pane = e.target.closest('.tab-pane');
            const text = pane.querySelector('.content-body, .bullets-list, .usage-grid').innerText;
            navigator.clipboard.writeText(text);
            showToast('Copied to clipboard!');
        });
    });

    document.querySelector('.download-btn')?.addEventListener('click', () => {
        if (!state.generatedContent) return;
        const blob = new Blob([state.generatedContent.description], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `product-description.txt`;
        a.click();
        showToast('Downloaded as .txt');
    });

    document.getElementById('reset-form-btn').addEventListener('click', () => {
        outputSection.classList.add('hidden');
        formCard.classList.remove('hidden');
        productForm.reset();
        state.features = [];
        state.keywords = [];
        renderTags('feature');
        renderTags('keyword');
    });

    // Tab Logic
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById(btn.dataset.tab).classList.add('active');
        });
    });

    updateStats();
});

/**
 * MailAssistant 前端应用
 */

// API基础URL
const API_BASE = '/api';

// 全局状态
const state = {
    currentTab: 'analyze',
    inputMode: 'text',
    selectedFile: null,
    historyPage: 1,
    historyPageSize: 10,
    historyTotal: 0
};

// ========== DOM元素 ==========
const elements = {
    // 标签页
    tabBtns: document.querySelectorAll('.tab-btn'),
    analyzeSection: document.getElementById('analyze-section'),
    historySection: document.getElementById('history-section'),
    
    // 输入模式
    modeBtns: document.querySelectorAll('.mode-btn'),
    textInputMode: document.getElementById('text-input-mode'),
    fileInputMode: document.getElementById('file-input-mode'),
    
    // 输入元素
    mailContent: document.getElementById('mail-content'),
    fileInput: document.getElementById('file-input'),
    dropZone: document.getElementById('drop-zone'),
    fileInfo: document.getElementById('file-info'),
    analyzeBtn: document.getElementById('analyze-btn'),
    
    // 结果元素
    resultArea: document.getElementById('result-area'),
    resultSummary: document.getElementById('result-summary'),
    phishingBar: document.getElementById('phishing-bar'),
    phishingValue: document.getElementById('phishing-value'),
    phishingHint: document.getElementById('phishing-hint'),
    spamBadge: document.getElementById('spam-badge'),
    resultTimestamp: document.getElementById('result-timestamp'),
    
    // 历史记录
    historyList: document.getElementById('history-list'),
    filterSpam: document.getElementById('filter-spam'),
    clearHistoryBtn: document.getElementById('clear-history-btn'),
    pagination: document.getElementById('pagination'),
    prevPageBtn: document.getElementById('prev-page'),
    nextPageBtn: document.getElementById('next-page'),
    pageInfo: document.getElementById('page-info'),
    
    // 全局
    loadingOverlay: document.getElementById('loading-overlay'),
    toast: document.getElementById('toast')
};

// ========== 工具函数 ==========

/**
 * 显示Toast提示
 */
function showToast(message, type = 'info') {
    elements.toast.textContent = message;
    elements.toast.className = `toast ${type}`;
    elements.toast.classList.remove('hidden');
    
    setTimeout(() => {
        elements.toast.classList.add('hidden');
    }, 3000);
}

/**
 * 显示/隐藏加载动画
 */
function setLoading(show) {
    if (show) {
        elements.loadingOverlay.classList.remove('hidden');
    } else {
        elements.loadingOverlay.classList.add('hidden');
    }
}

/**
 * 发送API请求
 */
async function apiRequest(endpoint, options = {}) {
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || '请求失败');
        }
        
        return await response.json();
    } catch (error) {
        console.error('API请求错误:', error);
        throw error;
    }
}

/**
 * 获取风险等级
 */
function getRiskLevel(prob) {
    if (prob < 30) return { text: '安全', class: 'low' };
    if (prob < 70) return { text: '可疑', class: 'medium' };
    return { text: '危险', class: 'high' };
}

// ========== 标签页切换 ==========

function switchTab(tabName) {
    state.currentTab = tabName;
    
    // 更新标签按钮状态
    elements.tabBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    
    // 更新内容区域
    elements.analyzeSection.classList.toggle('active', tabName === 'analyze');
    elements.historySection.classList.toggle('active', tabName === 'history');
    
    // 切换到历史记录时加载数据
    if (tabName === 'history') {
        loadHistory();
    }
}

// ========== 输入模式切换 ==========

function switchInputMode(mode) {
    state.inputMode = mode;
    
    // 更新模式按钮状态
    elements.modeBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.mode === mode);
    });
    
    // 更新输入区域
    elements.textInputMode.classList.toggle('active', mode === 'text');
    elements.fileInputMode.classList.toggle('active', mode === 'file');
}

// ========== 文件上传 ==========

function handleFileSelect(file) {
    if (!file) return;
    
    const ext = '.' + file.name.split('.').pop().toLowerCase();
    if (!['.txt', '.eml'].includes(ext)) {
        showToast('不支持的文件格式，请上传 .txt 或 .eml 文件', 'error');
        return;
    }
    
    state.selectedFile = file;
    elements.fileInfo.classList.remove('hidden');
    elements.fileInfo.querySelector('.file-name').textContent = file.name;
}

function clearFile() {
    state.selectedFile = null;
    elements.fileInput.value = '';
    elements.fileInfo.classList.add('hidden');
}

// ========== 邮件分析 ==========

async function analyzeEmail() {
    try {
        setLoading(true);
        let result;
        
        if (state.inputMode === 'text') {
            const content = elements.mailContent.value.trim();
            if (!content) {
                showToast('请输入邮件内容', 'warning');
                return;
            }
            
            result = await apiRequest('/mail/analyze', {
                method: 'POST',
                body: JSON.stringify({ content })
            });
        } else {
            if (!state.selectedFile) {
                showToast('请选择邮件文件', 'warning');
                return;
            }
            
            const formData = new FormData();
            formData.append('file', state.selectedFile);
            
            const response = await fetch(`${API_BASE}/mail/analyze-file`, {
                method: 'POST',
                body: formData
            });
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || '上传失败');
            }
            
            result = await response.json();
        }
        
        displayResult(result);
        showToast('分析完成', 'success');
        
    } catch (error) {
        showToast(error.message || '分析失败，请重试', 'error');
    } finally {
        setLoading(false);
    }
}

function displayResult(result) {
    // 显示结果区域
    elements.resultArea.classList.remove('hidden');
    
    // 摘要
    elements.resultSummary.textContent = result.summary;
    
    // 钓鱼概率
    const prob = result.phishing_prob;
    elements.phishingBar.style.width = `${prob}%`;
    elements.phishingValue.textContent = `${prob.toFixed(1)}%`;
    
    const risk = getRiskLevel(prob);
    elements.phishingHint.textContent = `风险等级: ${risk.text}`;
    elements.phishingHint.className = `risk-hint ${risk.class}`;
    
    // 垃圾邮件判定
    if (result.is_spam) {
        elements.spamBadge.className = 'spam-badge spam';
        elements.spamBadge.innerHTML = '<span class="badge-icon">⚠</span><span class="badge-text">垃圾邮件</span>';
    } else {
        elements.spamBadge.className = 'spam-badge safe';
        elements.spamBadge.innerHTML = '<span class="badge-icon">✓</span><span class="badge-text">正常邮件</span>';
    }
    
    // 时间戳
    elements.resultTimestamp.textContent = result.timestamp;
    
    // 滚动到结果区域
    elements.resultArea.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ========== 历史记录 ==========

async function loadHistory() {
    try {
        const filterValue = elements.filterSpam.value;
        const params = new URLSearchParams({
            page: state.historyPage,
            page_size: state.historyPageSize
        });
        
        if (filterValue) {
            params.append('is_spam', filterValue);
        }
        
        const result = await apiRequest(`/history/list?${params}`);
        
        state.historyTotal = result.total;
        renderHistoryList(result.records);
        updatePagination();
        
    } catch (error) {
        showToast('加载历史记录失败', 'error');
    }
}

function renderHistoryList(records) {
    if (records.length === 0) {
        elements.historyList.innerHTML = `
            <div class="empty-state">
                <span class="empty-icon">📭</span>
                <p>暂无历史记录</p>
            </div>
        `;
        return;
    }
    
    elements.historyList.innerHTML = records.map(record => {
        const risk = getRiskLevel(record.phishing_prob);
        return `
            <div class="history-item" data-id="${record.id}">
                <div class="history-item-header">
                    <span class="history-item-summary">${escapeHtml(record.summary)}</span>
                    <div class="history-item-tags">
                        ${record.is_spam ? '<span class="tag spam">垃圾邮件</span>' : '<span class="tag safe">正常</span>'}
                        ${record.phishing_prob >= 30 ? `<span class="tag phishing">${record.phishing_prob.toFixed(0)}%风险</span>` : ''}
                    </div>
                </div>
                <div class="history-item-meta">
                    <span>${record.create_time}</span>
                    <button class="history-item-delete" data-id="${record.id}" title="删除">🗑️</button>
                </div>
            </div>
        `;
    }).join('');
    
    // 绑定删除事件
    elements.historyList.querySelectorAll('.history-item-delete').forEach(btn => {
        btn.addEventListener('click', async (e) => {
            e.stopPropagation();
            await deleteHistoryItem(btn.dataset.id);
        });
    });
}

function updatePagination() {
    const totalPages = Math.ceil(state.historyTotal / state.historyPageSize);
    
    if (totalPages <= 1) {
        elements.pagination.classList.add('hidden');
        return;
    }
    
    elements.pagination.classList.remove('hidden');
    elements.pageInfo.textContent = `第 ${state.historyPage} / ${totalPages} 页`;
    elements.prevPageBtn.disabled = state.historyPage <= 1;
    elements.nextPageBtn.disabled = state.historyPage >= totalPages;
}

async function deleteHistoryItem(id) {
    if (!confirm('确定要删除这条记录吗？')) return;
    
    try {
        await apiRequest(`/history/${id}`, { method: 'DELETE' });
        showToast('删除成功', 'success');
        loadHistory();
    } catch (error) {
        showToast('删除失败', 'error');
    }
}

async function clearAllHistory() {
    if (!confirm('确定要清空所有历史记录吗？此操作不可恢复！')) return;
    
    try {
        await apiRequest('/history/', { method: 'DELETE' });
        showToast('已清空所有记录', 'success');
        state.historyPage = 1;
        loadHistory();
    } catch (error) {
        showToast('清空失败', 'error');
    }
}

// ========== 辅助函数 ==========

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ========== 事件绑定 ==========

function initEventListeners() {
    // 标签页切换
    elements.tabBtns.forEach(btn => {
        btn.addEventListener('click', () => switchTab(btn.dataset.tab));
    });
    
    // 输入模式切换
    elements.modeBtns.forEach(btn => {
        btn.addEventListener('click', () => switchInputMode(btn.dataset.mode));
    });
    
    // 文件上传
    elements.fileInput.addEventListener('change', (e) => {
        handleFileSelect(e.target.files[0]);
    });
    
    // 拖拽上传
    elements.dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        elements.dropZone.classList.add('drag-over');
    });
    
    elements.dropZone.addEventListener('dragleave', () => {
        elements.dropZone.classList.remove('drag-over');
    });
    
    elements.dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        elements.dropZone.classList.remove('drag-over');
        handleFileSelect(e.dataTransfer.files[0]);
    });
    
    // 点击上传区域触发文件选择
    elements.dropZone.addEventListener('click', () => {
        elements.fileInput.click();
    });
    
    // 清除文件
    elements.fileInfo.querySelector('.file-remove').addEventListener('click', clearFile);
    
    // 分析按钮
    elements.analyzeBtn.addEventListener('click', analyzeEmail);
    
    // 历史记录筛选
    elements.filterSpam.addEventListener('change', () => {
        state.historyPage = 1;
        loadHistory();
    });
    
    // 清空历史
    elements.clearHistoryBtn.addEventListener('click', clearAllHistory);
    
    // 分页
    elements.prevPageBtn.addEventListener('click', () => {
        if (state.historyPage > 1) {
            state.historyPage--;
            loadHistory();
        }
    });
    
    elements.nextPageBtn.addEventListener('click', () => {
        const totalPages = Math.ceil(state.historyTotal / state.historyPageSize);
        if (state.historyPage < totalPages) {
            state.historyPage++;
            loadHistory();
        }
    });
    
    // 快捷键
    document.addEventListener('keydown', (e) => {
        // Ctrl+Enter 提交分析
        if (e.ctrlKey && e.key === 'Enter' && state.currentTab === 'analyze') {
            analyzeEmail();
        }
    });
}

// ========== 初始化 ==========

document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();
    console.log('MailAssistant 已加载');
});


// 全局变量
let currentUser = null;
let accessToken = null;
let isChatMinimized = false;
let hasNewMessage = false;

// 初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // 检查登录状态
    accessToken = localStorage.getItem('access_token');
    currentUser = localStorage.getItem('username');
    
    if (!accessToken) {
        window.location.href = '/login';
        return;
    }
    
    // 显示用户信息
    document.getElementById('username').textContent = currentUser;
    document.getElementById('currentUser').textContent = currentUser;
    document.getElementById('loginTime').textContent = new Date().toLocaleString();
    
    // 绑定事件
    bindEvents();
    
    // 检查智能体服务状态
    checkAgentHealth();
    
    // 定时检查智能体状态
    setInterval(checkAgentHealth, 30000);
}

function bindEvents() {
    // 退出登录
    document.getElementById('logoutBtn').addEventListener('click', logout);
    
    // 聊天窗口控制
    document.getElementById('minimizeBtn').addEventListener('click', minimizeChat);
    document.getElementById('closeBtn').addEventListener('click', closeChat);
    document.getElementById('restoreBtn').addEventListener('click', restoreChat);
    
    // 聊天功能
    document.getElementById('sendBtn').addEventListener('click', sendMessage);
    document.getElementById('chatInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
    
    // 添加滚动快捷键
    addScrollShortcuts();
}

function logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('username');
    window.location.href = '/login';
}

function minimizeChat() {
    isChatMinimized = true;
    document.getElementById('chatWidget').style.display = 'none';
    document.getElementById('chatMinimized').style.display = 'block';
}

function closeChat() {
    document.getElementById('chatWidget').style.display = 'none';
    document.getElementById('chatMinimized').style.display = 'none';
}

function restoreChat() {
    isChatMinimized = false;
    document.getElementById('chatWidget').style.display = 'flex';
    document.getElementById('chatMinimized').style.display = 'none';
    document.getElementById('notificationDot').style.display = 'none';
    hasNewMessage = false;
}

async function sendMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // 显示用户消息
    addMessage(message, 'user');
    
    // 清空输入框
    input.value = '';
    
    // 禁用发送按钮
    const sendBtn = document.getElementById('sendBtn');
    sendBtn.disabled = true;
    sendBtn.textContent = '发送中...';
    
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${accessToken}`
            },
            body: JSON.stringify({ message: message })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            if (data.status === 'success') {
                addMessage(data.response, 'agent');
            } else {
                addMessage(`抱歉，处理消息时出现错误：${data.error || '未知错误'}`, 'agent');
            }
        } else {
            if (response.status === 401) {
                // Token过期，重新登录
                logout();
            } else {
                addMessage('抱歉，服务器处理消息时出错。', 'agent');
            }
        }
    } catch (error) {
        console.error('发送消息错误:', error);
        addMessage('抱歉，网络连接失败，请稍后重试。', 'agent');
    } finally {
        // 恢复发送按钮
        sendBtn.disabled = false;
        sendBtn.textContent = '发送';
    }
}

function addMessage(content, sender) {
    const messagesContainer = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = content;
    
    messageDiv.appendChild(contentDiv);
    messagesContainer.appendChild(messageDiv);
    
    // 平滑滚动到底部
    scrollToBottom(messagesContainer);
    
    // 如果聊天窗口最小化且有新消息，显示通知
    if (isChatMinimized && sender === 'agent') {
        hasNewMessage = true;
        document.getElementById('notificationDot').style.display = 'block';
    }
}

function scrollToBottom(container) {
    // 使用平滑滚动动画
    container.scrollTo({
        top: container.scrollHeight,
        behavior: 'smooth'
    });
}

// 添加键盘快捷键支持滚动
function addScrollShortcuts() {
    const messagesContainer = document.getElementById('chatMessages');
    
    // 监听键盘事件
    document.addEventListener('keydown', function(e) {
        if (e.ctrlKey && e.key === 'Home') {
            // Ctrl + Home 滚动到顶部
            e.preventDefault();
            messagesContainer.scrollTo({ top: 0, behavior: 'smooth' });
        } else if (e.ctrlKey && e.key === 'End') {
            // Ctrl + End 滚动到底部
            e.preventDefault();
            scrollToBottom(messagesContainer);
        }
    });
}

async function checkAgentHealth() {
    try {
        const response = await fetch('/api/agent/health', {
            headers: {
                'Authorization': `Bearer ${accessToken}`
            }
        });
        
        const data = await response.json();
        const statusElement = document.getElementById('agentStatus');
        
        if (response.ok && data.status === 'healthy') {
            statusElement.textContent = '在线';
            statusElement.className = 'status-online';
        } else {
            statusElement.textContent = '离线';
            statusElement.className = 'status-offline';
        }
    } catch (error) {
        console.error('检查智能体状态失败:', error);
        const statusElement = document.getElementById('agentStatus');
        statusElement.textContent = '检测失败';
        statusElement.className = 'status-offline';
    }
}

// 工具函数
function showError(message) {
    // 创建错误提示元素
    const errorDiv = document.createElement('div');
    errorDiv.className = 'error-toast';
    errorDiv.textContent = message;
    
    document.body.appendChild(errorDiv);
    
    // 3秒后自动移除
    setTimeout(() => {
        errorDiv.remove();
    }, 3000);
}
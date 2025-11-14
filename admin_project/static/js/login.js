document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    const errorMessage = document.getElementById('errorMessage');
    
    loginForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        
        // 清除之前的错误信息
        errorMessage.textContent = '';
        
        try {
            const response = await fetch('/api/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    username: username,
                    password: password
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                // 保存token到localStorage
                localStorage.setItem('access_token', data.access_token);
                localStorage.setItem('username', data.username);
                
                // 跳转到主页
                window.location.href = '/';
            } else {
                errorMessage.textContent = data.detail || '登录失败';
            }
        } catch (error) {
            errorMessage.textContent = '网络错误，请稍后重试';
            console.error('Login error:', error);
        }
    });
    
    // 回车键提交
    document.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            loginForm.dispatchEvent(new Event('submit'));
        }
    });
});
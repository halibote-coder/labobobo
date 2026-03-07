/**
 * 手机端认证检查工具
 * 在其他页面中引入此脚本，自动检查用户登录状态
 */

// 检查用户是否已登录
function checkAuth() {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    const tokenExpiry = localStorage.getItem('token_expiry');

    if (!token || !user) {
        // 未登录，重定向到手机端登录页面
        window.location.href = '/mobile/auth/signup';
        return null;
    }

    // 检查token是否过期
    if (tokenExpiry) {
        const expiryTime = parseInt(tokenExpiry);
        const currentTime = Date.now();
        
        if (currentTime >= expiryTime) {
            // Token已过期，清除登录信息
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            localStorage.removeItem('token_expiry');
            document.cookie = 'token=; path=/; max-age=0';
            
            window.location.href = '/mobile/auth/signup';
            return null;
        }
    }

    try {
        // 设置axios默认头部
        if (window.axios) {
            window.axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
        }
        return {
            token: token,
            user: JSON.parse(user)
        };
    } catch (error) {
        console.error('解析用户信息失败:', error);
        // 清除无效的登录信息
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        localStorage.removeItem('token_expiry');
        window.location.href = '/mobile/auth/signup';
        return null;
    }
}

// 获取当前用户信息
function getCurrentUser() {
    const userStr = localStorage.getItem('user');
    if (!userStr) return null;

    try {
        return JSON.parse(userStr);
    } catch (error) {
        console.error('解析用户信息失败:', error);
        return null;
    }
}

// 获取认证令牌
function getAuthToken() {
    return localStorage.getItem('token');
}

// 检查用户是否已登录
function isAuthenticated() {
    const token = localStorage.getItem('token');
    const tokenExpiry = localStorage.getItem('token_expiry');
    
    if (!token) return false;
    
    // 检查token是否过期
    if (tokenExpiry) {
        const expiryTime = parseInt(tokenExpiry);
        const currentTime = Date.now();
        
        if (currentTime >= expiryTime) {
            // Token已过期
            return false;
        }
    }
    
    return true;
}

// 登出功能
function logout(redirectToAuth = true) {
    // 清除本地存储
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    localStorage.removeItem('token_expiry');
    document.cookie = 'token=; path=/; max-age=0';

    // 清除axios头部
    if (window.axios && window.axios.defaults.headers.common['Authorization']) {
        delete window.axios.defaults.headers.common['Authorization'];
    }

    // 如果需要，重定向到手机端登录页面
    if (redirectToAuth) {
        window.location.href = '/mobile/auth/signup';
    }
}

// 登录功能（可用于API调用成功后）
function login(token, user) {
    // 设置2小时过期时间
    const expiryTime = Date.now() + (2 * 60 * 60 * 1000);
    
    localStorage.setItem('token', token);
    localStorage.setItem('user', JSON.stringify(user));
    localStorage.setItem('token_expiry', expiryTime.toString());
    
    // 设置cookie，2小时过期
    document.cookie = `token=${token}; path=/; max-age=7200`;

    if (window.axios) {
        window.axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    }
}

// 页面加载时自动检查（可选）
function initAuthCheck() {
    // 检查当前页面是否为认证页面
    const isAuthPage = window.location.pathname.includes('mobile_auth.html') ||
        window.location.pathname.endsWith('mobile_auth.html');

    if (!isAuthPage) {
        // 如果不是认证页面，检查登录状态
        const authData  = checkAuth();
        if (!authData ) {
            return false; // 已重定向
        }
        return authData ;
    }
    return true; // 是认证页面
}

// 导出功能
window.Auth = {
    check: checkAuth,
    getUser: getCurrentUser,
    getToken: getAuthToken,
    isAuthenticated: isAuthenticated,
    logout: logout,
    login: login,
    init: initAuthCheck
};

// 页面加载时检查认证并导出authInfo
window.authInfo = Auth.check();
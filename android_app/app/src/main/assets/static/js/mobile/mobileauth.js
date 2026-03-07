new Vue({
    el: '#mobileAuthApp',
    data: {
        currentTab: 'login',

        loginForm: {
            username: '',
            password: ''
        },

        registerForm: {
            username: '',
            email: '',
            password: '',
            confirmPassword: ''
        },

        loading: false,
        showWechatLogin: false,
        wechatQrCode: null
    },
    methods: {
        switchTab(tab) {
            this.currentTab = tab;
        },

        async handleLogin() {
            if (!this.loginForm.username.trim() || !this.loginForm.password.trim()) {
                window.showNotification('请输入用户名和密码', 'error');
                return;
            }

            this.loading = true;
            try {
                const response = await fetch('/mobile/auth/login', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        username: this.loginForm.username,
                        password: this.loginForm.password
                    })
                });

                const result = await response.json();

                if (response.ok && result.data && result.data.token) {
                    const token = result.data.token;
                    const user = result.data.user;
                    
                    const expiryTime = Date.now() + (2 * 60 * 60 * 1000);
                    
                    localStorage.setItem('token', token);
                    localStorage.setItem('user', JSON.stringify(user));
                    localStorage.setItem('token_expiry', expiryTime.toString());
                    
                    document.cookie = `token=${token}; path=/; max-age=7200`;
                    
                    window.location.href = '/mobile/mood/index';
                } else {
                    window.showNotification(result.message || '登录失败', 'error');
                }
            } catch (error) {
                console.error('登录失败:', error);
                window.showNotification('登录失败，请稍后重试', 'error');
            } finally {
                this.loading = false;
            }
        },

        async handleRegister() {
            if (!this.registerForm.username.trim()) {
                window.showNotification('请输入用户名', 'error');
                return;
            }

            if (!this.registerForm.email.trim()) {
                window.showNotification('请输入邮箱', 'error');
                return;
            }

            if (!this.registerForm.password.trim()) {
                window.showNotification('请输入密码', 'error');
                return;
            }

            if (this.registerForm.password.length < 6) {
                window.showNotification('密码至少6位', 'error');
                return;
            }

            if (this.registerForm.password !== this.registerForm.confirmPassword) {
                window.showNotification('两次密码不一致', 'error');
                return;
            }

            this.loading = true;
            try {
                const response = await fetch('/mobile/auth/register', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        username: this.registerForm.username,
                        email: this.registerForm.email,
                        password: this.registerForm.password
                    })
                });

                const result = await response.json();

                if (response.ok) {
                    window.showNotification('注册成功，请检查邮箱进行验证', 'success');
                    this.switchTab('login');
                } else {
                    window.showNotification(result.message || '注册失败', 'error');
                }
            } catch (error) {
                console.error('注册失败:', error);
                window.showNotification('注册失败，请稍后重试', 'error');
            } finally {
                this.loading = false;
            }
        },

        async getWechatQrCode() {
            try {
                const response = await fetch('/mobile/auth/wechat/login', {
                    method: 'GET',
                    headers: {
                        'Content-Type': 'application/json'
                    }
                });

                const result = await response.json();

                if (result.code === 0 || result.data && result.data.auth_url) {
                    this.wechatQrCode = result.data.auth_url;
                } else {
                    window.showNotification(result.message || '获取二维码失败', 'error');
                }
            } catch (error) {
                console.error('获取微信二维码失败:', error);
                window.showNotification('获取二维码失败', 'error');
            }
        }
    },
    watch: {
        showWechatLogin(newVal) {
            if (newVal && !this.wechatQrCode) {
                this.getWechatQrCode();
            }
        }
    }
});
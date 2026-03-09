new Vue({
    el: '#mobileAuthApp',
    data: {
        currentTab: 'login',

        loginForm: {
            username: '',
            password: '',
            agreed: false
        },

        registerForm: {
            username: '',
            email: '',
            password: '',
            confirmPassword: '',
            agreed: false
        },

        loading: false
    },
    mounted() {
        const redirectUrl = new URLSearchParams(window.location.search).get('redirect');
        if (redirectUrl) {
            this.redirectUrl = redirectUrl;
        }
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

            if (!this.loginForm.agreed) {
                window.showNotification('请先阅读并同意隐私政策和用户服务协议', 'error');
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
                    localStorage.setItem('token', result.data.token);
                    localStorage.setItem('user', JSON.stringify(result.data.user));
                    document.cookie = `token=${result.data.token}; path=/; max-age=86400`;
                    
                    const redirectUrl = this.redirectUrl || '/mobile/mood/index';
                    window.location.href = redirectUrl;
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

            if (!this.registerForm.agreed) {
                window.showNotification('请先阅读并同意隐私政策和用户服务协议', 'error');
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
            const width = 500;
            const height = 600;
            const left = (window.screen.width - width) / 2;
            const top = (window.screen.height - height) / 2;
            
            const popup = window.open('/mobile/auth/wechat/qrcode/page', 'wechatLogin', `width=${width},height=${height},left=${left},top=${top},resizable=no,scrollbars=no`);
            
            const checkPopup = setInterval(() => {
                if (popup.closed) {
                    clearInterval(checkPopup);
                }
            }, 1000);
        }
    }
});
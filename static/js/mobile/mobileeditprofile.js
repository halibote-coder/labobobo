new Vue({
    el: '#mobileEditProfileApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        profile: {
            username: '',
            email: '',
            bio: '',
            gender: '',
            location: '',
            occupation: '',
            website: '',
            avatar: ''
        },

        showAvatarUpload: false,
        selectedAvatarFile: null,
        avatarPreview: null,
        uploading: false,
        saving: false
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/auth/signup';
            return;
        }

        this.loadProfile();
    },
    methods: {
        async loadProfile() {
            try {
                const response = await fetch('/mobile/user/profile', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.profile = {
                        username: result.data.user.username || '',
                        email: result.data.user.email || '',
                        bio: result.data.user.bio || '',
                        gender: result.data.user.gender || '',
                        location: result.data.user.location || '',
                        occupation: result.data.user.occupation || '',
                        website: result.data.user.website || '',
                        avatar: result.data.user.avatar || ''
                    };
                }
            } catch (error) {
                console.error('加载个人资料失败:', error);
                window.showNotification('加载个人资料失败', 'error');
            }
        },

        async saveProfile() {
            if (!this.profile.username.trim()) {
                window.showNotification('用户名不能为空', 'error');
                return;
            }

            this.saving = true;
            try {
                const response = await fetch('/mobile/user/profile', {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify(this.profile)
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.currentUser.username = this.profile.username;
                    this.currentUser.email = this.profile.email;
                    this.currentUser.avatar = this.profile.avatar;
                    localStorage.setItem('user', JSON.stringify(this.currentUser));
                    window.showNotification('保存成功', 'success');
                    setTimeout(() => {
                        this.goBack();
                    }, 1000);
                } else {
                    window.showNotification(result.message || '保存失败', 'error');
                }
            } catch (error) {
                console.error('保存个人资料失败:', error);
                window.showNotification('保存失败', 'error');
            } finally {
                this.saving = false;
            }
        },

        handleAvatarUpload(event) {
            const file = event.target.files[0];
            if (!file) return;

            if (!file.type.startsWith('image/')) {
                window.showNotification('请选择图片文件', 'error');
                return;
            }

            if (file.size > 5 * 1024 * 1024) {
                window.showNotification('图片大小不能超过5MB', 'error');
                return;
            }

            this.selectedAvatarFile = file;
            const reader = new FileReader();
            reader.onload = (e) => {
                this.avatarPreview = e.target.result;
            };
            reader.readAsDataURL(file);
        },

        async uploadAvatar() {
            if (!this.selectedAvatarFile) {
                window.showNotification('请选择图片', 'error');
                return;
            }

            this.uploading = true;
            try {
                const formData = new FormData();
                formData.append('avatar', this.selectedAvatarFile);

                const response = await fetch('/mobile/user/insertavatar', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: formData
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.profile.avatar = result.data.url;
                    this.currentUser.avatar = result.data.url;
                    localStorage.setItem('user', JSON.stringify(this.currentUser));
                    window.showNotification('头像上传成功', 'success');
                    this.showAvatarUpload = false;
                    this.selectedAvatarFile = null;
                    this.avatarPreview = null;
                } else {
                    window.showNotification(result.message || '上传失败', 'error');
                }
            } catch (error) {
                console.error('上传头像失败:', error);
                window.showNotification('上传失败', 'error');
            } finally {
                this.uploading = false;
            }
        },

        goBack() {
            window.location.href = `/mobile/user/index?userid=${this.currentUser.id}`;
        }
    }
});
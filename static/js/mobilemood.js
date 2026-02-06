
new Vue({
    el: '#mobileMoodApp',
    data: {
        currentUser: authInfo ? authInfo.user : null,
        token: authInfo ? authInfo.token : null,

        currentTab: 'all',
        visitedUserId: null,
        isViewingUser: false,

        moods: [],
        friends: [],
        profileMoods: [],
        profileStats: {
            moods_count: 0,
            followers_count: 0,
            following_count: 0
        },

        loading: false,
        loadingMore: false,
        hasMore: false,
        currentPage: 1,

        showPublishModal: false,
        showImagePreview: false,
        showAvatarUpload: false,
        showEditProfile: false,
        showMessageModal: false,
        previewImages: [],
        currentImageIndex: 0,

        publishForm: {
            content: '',
            location: '',
            visibility: 'public',
            images: []
        },

        editProfileForm: {
            username: '',
            email: '',
            bio: '',
            location: ''
        },

        messageForm: {
            content: ''
        }
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/mood/mobile/auth';
            return;
        }
        this.loadMoods();
    },
    methods: {
        switchTab(tab) {
            this.currentTab = tab;
            this.isViewingUser = false;
            this.visitedUserId = null;
            if (tab === 'all' || tab === 'my') {
                this.loadMoods();
            }
        },

        goToFriends() {
            window.location.href = '/mood/mobile/friends';
        },

        goToProfile() {
            window.location.href = `/mood/mobile/profile?userid=${this.currentUser.id}`;
        },

        goToPublish() {
            window.location.href = '/mood/mobile/publish';
        },

        async viewUserProfile(userId) {
            window.location.href = `/mood/mobile/visit?userid=${userId}`;
        },

        async loadVisitedUser(userId) {
            this.loading = true;
            try {
                const [statsResponse, moodsResponse] = await Promise.all([
                    fetch(`/user/stats/${userId}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    fetch(`/mood/list?userid=${userId}&page=1&pageSize=10`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    })
                ]);

                const statsResult = await statsResponse.json();
                const moodsResult = await moodsResponse.json();

                if (statsResult.code === 0) {
                    this.profileStats = {
                        moods_count: statsResult.data.moods_count || 0,
                        followers_count: statsResult.data.followers_count || 0,
                        following_count: statsResult.data.following_count || 0
                    };
                }

                if (moodsResult.code === 0) {
                    this.profileMoods = moodsResult.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                }
            } catch (error) {
                console.error('加载用户信息失败:', error);
                window.showNotification('加载用户信息失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        backToAll() {
            this.isViewingUser = false;
            this.visitedUserId = null;
            this.currentTab = 'all';
            this.loadMoods();
        },

        async loadMoods() {
            this.loading = true;
            try {
                const params = {
                    page: 1,
                    pageSize: 10
                };

                if (this.currentTab === 'my') {
                    params.userid = this.currentUser.id;
                }

                const response = await fetch(`/mood/list?${new URLSearchParams(params)}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.moods = result.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                    this.hasMore = result.data.has_more;
                    this.currentPage = 1;
                }
            } catch (error) {
                console.error('加载动态失败:', error);
                window.showNotification('加载动态失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        async loadMore() {
            if (this.loadingMore || !this.hasMore) return;

            this.loadingMore = true;
            try {
                const params = {
                    page: this.currentPage + 1,
                    pageSize: 10
                };

                if (this.currentTab === 'my') {
                    params.userid = this.currentUser.id;
                }

                const response = await fetch(`/mood/list?${new URLSearchParams(params)}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    const newMoods = result.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                    this.moods = [...this.moods, ...newMoods];
                    this.hasMore = result.data.has_more;
                    this.currentPage++;
                }
            } catch (error) {
                console.error('加载更多失败:', error);
                window.showNotification('加载更多失败', 'error');
            } finally {
                this.loadingMore = false;
            }
        },

        async loadFriends() {
            this.loading = true;
            try {
                const response = await fetch('/friends/list', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.friends = result.data || [];
                }
            } catch (error) {
                console.error('加载好友失败:', error);
                window.showNotification('加载好友失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        async loadProfile() {
            this.loading = true;
            try {
                const [statsResponse, moodsResponse] = await Promise.all([
                    fetch(`/user/stats/${this.currentUser.id}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    fetch(`/mood/list?userid=${this.currentUser.id}&page=1&pageSize=10`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    })
                ]);

                const statsResult = await statsResponse.json();
                const moodsResult = await moodsResponse.json();

                if (statsResult.code === 0) {
                    this.profileStats = {
                        moods_count: statsResult.data.moods_count || 0,
                        followers_count: statsResult.data.followers_count || 0,
                        following_count: statsResult.data.following_count || 0
                    };
                }

                if (moodsResult.code === 0) {
                    this.profileMoods = moodsResult.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                }
            } catch (error) {
                console.error('加载个人信息失败:', error);
                window.showNotification('加载个人信息失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        async loadProfileMoods() {
            try {
                const response = await fetch(`/mood/visit?userid=${this.currentUser.id}&page=1&pageSize=10`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.profileMoods = result.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                }
            } catch (error) {
                console.error('加载个人动态失败:', error);
            }
        },

        formatTime(timeString) {
            if (!timeString) return '';
            const date = new Date(timeString);
            const now = new Date();
            const diff = now - date;

            const minute = 60 * 1000;
            const hour = 60 * minute;
            const day = 24 * hour;

            if (diff < minute) {
                return '刚刚';
            } else if (diff < hour) {
                return `${Math.floor(diff / minute)}分钟前`;
            } else if (diff < day) {
                return `${Math.floor(diff / hour)}小时前`;
            } else if (diff < 7 * day) {
                return `${Math.floor(diff / day)}天前`;
            } else {
                return date.toLocaleDateString('zh-CN');
            }
        },

        async publishMood() {
            if (!this.publishForm.content.trim()) {
                window.showNotification('请输入动态内容', 'error');
                return;
            }

            try {
                const formData = new FormData();
                formData.append('content', this.publishForm.content);
                formData.append('location', this.publishForm.location);
                formData.append('visibility', this.publishForm.visibility);

                this.publishForm.images.forEach(image => {
                    formData.append('images', image);
                });

                const response = await fetch('/mood/insertmood', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: formData
                });

                const result = await response.json();
                if (result.code === 0) {
                    window.showNotification('发布成功', 'success');
                    this.showPublishModal = false;
                    this.resetPublishForm();
                    this.loadMoods();
                } else {
                    window.showNotification(result.message || '发布失败', 'error');
                }
            } catch (error) {
                console.error('发布动态失败:', error);
                window.showNotification('发布动态失败', 'error');
            }
        },

        async toggleLike(mood) {
            try {
                const response = await fetch(`/mood/like/${mood.id}`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    mood.is_liked = !mood.is_liked;
                    mood.likes = mood.is_liked ? (mood.likes || 0) + 1 : Math.max(0, (mood.likes || 0) - 1);
                }
            } catch (error) {
                console.error('点赞失败:', error);
                window.showNotification('操作失败', 'error');
            }
        },

        showComments(mood) {
            mood.showComments = !mood.showComments;
            if (mood.showComments && (!mood.comments || mood.comments.length === 0)) {
                this.loadComments(mood);
            }
        },

        async loadComments(mood) {
            try {
                const response = await fetch(`/mood/comments/${mood.id}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    mood.comments = result.data.comments || [];
                }
            } catch (error) {
                console.error('加载评论失败:', error);
            }
        },

        async addComment(mood) {
            if (!mood.newComment.trim()) {
                return;
            }

            try {
                const response = await fetch(`/mood/comment/${mood.id}`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        content: mood.newComment
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    mood.newComment = '';
                    mood.comments_count = (mood.comments_count || 0) + 1;
                    await this.loadComments(mood);
                    window.showNotification('评论成功', 'success');
                } else {
                    window.showNotification(result.message || '评论失败', 'error');
                }
            } catch (error) {
                console.error('评论失败:', error);
                window.showNotification('评论失败', 'error');
            }
        },

        async deleteComment(moodId, commentId) {
            window.confirmDialog('确定要删除这条评论吗？', async () => {
                try {
                    const response = await fetch(`/mood/comment/${commentId}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    });

                    const result = await response.json();
                    if (result.code === 0) {
                        const mood = this.moods.find(m => m.id === moodId) || this.profileMoods.find(m => m.id === moodId);
                        if (mood) {
                            mood.comments = mood.comments.filter(c => c.id !== commentId);
                            mood.comments_count = Math.max(0, (mood.comments_count || 0) - 1);
                        }
                        window.showNotification('删除成功', 'success');
                    } else {
                        window.showNotification(result.message || '删除失败', 'error');
                    }
                } catch (error) {
                    console.error('删除评论失败:', error);
                    window.showNotification('删除失败', 'error');
                }
            });
        },

        async deleteMood(mood) {
            window.confirmDialog('确定要删除这条动态吗？', async () => {
                try {
                    const response = await fetch(`/mood/deletemood/${mood.id}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    });

                    const result = await response.json();
                    if (result.code === 0) {
                        this.moods = this.moods.filter(m => m.id !== mood.id);
                        this.profileMoods = this.profileMoods.filter(m => m.id !== mood.id);
                        window.showNotification('删除成功', 'success');
                    } else {
                        window.showNotification(result.message || '删除失败', 'error');
                    }
                } catch (error) {
                    console.error('删除动态失败:', error);
                    window.showNotification('删除失败', 'error');
                }
            });
        },

        async handleImageUpload(event) {
            const files = Array.from(event.target.files);
            if (files.length === 0) return;

            if (this.publishForm.images.length + files.length > 9) {
                window.showNotification('最多上传9张图片', 'error');
                return;
            }

            for (const file of files) {
                if (!file.type.startsWith('image/')) {
                    window.showNotification('请选择图片文件', 'error');
                    continue;
                }

                if (file.size > 5 * 1024 * 1024) {
                    window.showNotification('图片大小不能超过5MB', 'error');
                    continue;
                }

                try {
                    const formData = new FormData();
                    formData.append('images', file);

                    const response = await fetch('/mood/upload/images', {
                        method: 'POST',
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        },
                        body: formData
                    });

                    const result = await response.json();
                    if (result.code === 0 && result.data && result.data.images) {
                        this.publishForm.images.push(...result.data.images);
                    } else {
                        window.showNotification('图片上传失败', 'error');
                    }
                } catch (error) {
                    console.error('图片上传失败:', error);
                    window.showNotification('图片上传失败', 'error');
                }
            }
        },

        removeImage(index) {
            this.publishForm.images.splice(index, 1);
        },

        previewImage(images, index) {
            this.previewImages = images;
            this.currentImageIndex = index;
            this.showImagePreview = true;
        },

        closeImagePreview() {
            this.showImagePreview = false;
        },

        prevImage() {
            if (this.currentImageIndex > 0) {
                this.currentImageIndex--;
            }
        },

        nextImage() {
            if (this.currentImageIndex < this.previewImages.length - 1) {
                this.currentImageIndex++;
            }
        },

        viewUserProfile(userId) {
            window.location.href = `/mobile/visit?userid=${userId}`;
        },

        resetPublishForm() {
            this.publishForm = {
                content: '',
                location: '',
                visibility: 'public',
                images: []
            };
        },

        logout() {
            window.confirmDialog('确定要退出登录吗？', () => {
                localStorage.removeItem('authInfo');
                window.location.href = '/mobile/auth';
            });
        },

        async handleAvatarUpload(event) {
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

            try {
                const formData = new FormData();
                formData.append('avatar', file);

                const response = await fetch('/user/avatar', {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: formData
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.currentUser.avatar = result.data.url;
                    localStorage.setItem('user', JSON.stringify(this.currentUser));
                    window.showNotification('头像上传成功', 'success');
                    this.showAvatarUpload = false;
                } else {
                    window.showNotification(result.message || '上传失败', 'error');
                }
            } catch (error) {
                console.error('头像上传失败:', error);
                window.showNotification('头像上传失败', 'error');
            }
        },

        openEditProfile() {
            this.editProfileForm = {
                username: this.currentUser.username,
                email: this.currentUser.email,
                bio: this.currentUser.bio || '',
                location: this.currentUser.location || ''
            };
            this.showEditProfile = true;
        },

        async saveProfile() {
            if (!this.editProfileForm.username.trim()) {
                window.showNotification('用户名不能为空', 'error');
                return;
            }

            if (!this.editProfileForm.email.trim()) {
                window.showNotification('邮箱不能为空', 'error');
                return;
            }

            try {
                const response = await fetch('/user/profile', {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify(this.editProfileForm)
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.currentUser.username = this.editProfileForm.username;
                    this.currentUser.email = this.editProfileForm.email;
                    this.currentUser.bio = this.editProfileForm.bio;
                    this.currentUser.location = this.editProfileForm.location;
                    localStorage.setItem('user', JSON.stringify(this.currentUser));
                    window.showNotification('保存成功', 'success');
                    this.showEditProfile = false;
                } else {
                    window.showNotification(result.message || '保存失败', 'error');
                }
            } catch (error) {
                console.error('保存个人资料失败:', error);
                window.showNotification('保存失败', 'error');
            }
        },

        async sendMessage() {
            if (!this.messageForm.content.trim()) {
                window.showNotification('请输入消息内容', 'error');
                return;
            }

            try {
                const response = await fetch('/messages/send', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        receiver_id: this.visitedUserId,
                        content: this.messageForm.content
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    window.showNotification('发送成功', 'success');
                    this.messageForm.content = '';
                    this.showMessageModal = false;
                } else {
                    window.showNotification(result.message || '发送失败', 'error');
                }
            } catch (error) {
                console.error('发送私信失败:', error);
                window.showNotification('发送失败', 'error');
            }
        }
    }
});
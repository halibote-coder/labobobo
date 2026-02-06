new Vue({
    el: '#mobileUserProfileApp',
    data: {
        currentUser: authInfo ? authInfo.user : null,
        token: authInfo ? authInfo.token : null,

        userId: null,
        user: {},
        stats: {
            moods_count: 0,
            followers_count: 0,
            following_count: 0
        },
        moods: [],

        loading: false,
        isFollowing: false,
        isCurrentUser: false,

        showImagePreview: false,
        showMessageModal: false,
        previewImages: [],
        currentImageIndex: 0,

        messageForm: {
            content: ''
        }
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/mood/mobile/auth';
            return;
        }

        const urlParams = new URLSearchParams(window.location.search);
        this.userId = parseInt(urlParams.get('userid'));

        if (!this.userId) {
            window.location.href = '/mood/mobile';
            return;
        }

        this.isCurrentUser = this.userId === this.currentUser.id;
        this.loadUserProfile();
    },
    methods: {
        async loadUserProfile() {
            this.loading = true;
            try {
                const [userResponse, statsResponse, moodsResponse, friendStatusResponse] = await Promise.all([
                    fetch(`/user/profile/${this.userId}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    fetch(`/user/stats/${this.userId}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    fetch(`/mood/list?userid=${this.userId}&page=1&pageSize=10`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    }),
                    fetch(`/friends/status/${this.userId}`, {
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    })
                ]);

                const userResult = await userResponse.json();
                const statsResult = await statsResponse.json();
                const moodsResult = await moodsResponse.json();
                const friendStatusResult = await friendStatusResponse.json();

                if (userResult.code === 0) {
                    this.user = userResult.data;
                }

                if (statsResult.code === 0) {
                    this.stats = {
                        moods_count: statsResult.data.moods_count || 0,
                        followers_count: statsResult.data.followers_count || 0,
                        following_count: statsResult.data.following_count || 0
                    };
                }

                if (moodsResult.code === 0) {
                    this.moods = moodsResult.data.moods.map(mood => ({
                        ...mood,
                        showComments: false,
                        newComment: ''
                    }));
                }

                if (friendStatusResult.code === 0) {
                    this.isFollowing = friendStatusResult.data.is_friend || false;
                }
            } catch (error) {
                console.error('加载用户信息失败:', error);
                window.showNotification('加载用户信息失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        goBack() {
            window.location.href = '/mood/mobile';
        },

        async toggleFollow() {
            if (this.isCurrentUser) return;

            try {
                const url = this.isFollowing ? `/friends/delete/${this.userId}` : `/friends/request`;
                const method = this.isFollowing ? 'DELETE' : 'POST';

                const response = await fetch(url, {
                    method: method,
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: this.isFollowing ? null : JSON.stringify({ friend_id: this.userId })
                });

                const result = await response.json();
                if (result.code === 0) {
                    this.isFollowing = !this.isFollowing;
                    if (this.isFollowing) {
                        this.stats.followers_count++;
                    } else {
                        this.stats.followers_count--;
                    }
                    window.showNotification(this.isFollowing ? '关注成功' : '已取消关注', 'success');
                } else {
                    window.showNotification(result.message || '操作失败', 'error');
                }
            } catch (error) {
                console.error('关注操作失败:', error);
                window.showNotification('操作失败', 'error');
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
                        receiver_id: this.userId,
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
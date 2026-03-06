new Vue({
    el: '#mobileFeedbackApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        feedbacks: [],
        totalCount: 0,
        loading: false,
        loadingMore: false,
        hasMore: false,
        currentPage: 1,
        pageSize: 20,

        showAddFeedback: false,
        showDetailModal: false,
        selectedFeedback: null,

        feedbackForm: {
            type: '',
            content: ''
        },
        submitting: false
    },
    mounted() {
        if (!this.currentUser || !this.token) {
            window.location.href = '/auth/signup';
            return;
        }
        this.loadFeedbacks();
    },
    methods: {
        loadFeedbacks() {
            this.loading = true;
            axios.get('/mobile/feedback/list', {
                headers: {
                    'Authorization': 'Bearer ' + this.token
                },
                params: {
                    page: this.currentPage,
                    page_size: this.pageSize
                }
            }).then(response => {
                if (response.data.code === 0) {
                    if (this.currentPage === 1) {
                        this.feedbacks = response.data.data.feedbacks || [];
                    } else {
                        this.feedbacks = this.feedbacks.concat(response.data.data.feedbacks || []);
                    }
                    this.hasMore = response.data.has_more;
                    this.totalCount = response.data.data.totalCount || 0;
                } else {
                    window.showNotification(response.data.message, 'error');
                }
            }).catch(error => {
                console.error('加载反馈失败:', error);
                window.showNotification('加载反馈失败', 'error');
            }).finally(() => {
                this.loading = false;
                this.loadingMore = false;
            });
        },

        loadMore() {
            if (this.loadingMore || !this.hasMore) return;
            this.currentPage++;
            this.loadingMore = true;
            this.loadFeedbacks();
        },

        viewFeedback(feedback) {
            this.selectedFeedback = feedback;
            this.showDetailModal = true;
        },

        deleteFeedback(feedback) {
            window.confirmDialog('确定要删除这条反馈吗？', () => {
                axios.delete(`/mobile/feedback/${feedback.id}`, {
                    headers: {
                        'Authorization': 'Bearer ' + this.token
                    }
                }).then(response => {
                    if (response.data.code === 0) {
                        this.feedbacks = this.feedbacks.filter(item => item.id !== feedback.id);
                        this.totalCount--;
                        window.showNotification('删除成功', 'success');
                    } else {
                        window.showNotification(response.data.message, 'error');
                    }
                }).catch(error => {
                    console.error('删除反馈失败:', error);
                    window.showNotification('删除反馈失败', 'error');
                });
            });
        },

        submitFeedback() {
            if (!this.feedbackForm.type) {
                window.showNotification('请选择反馈类型', 'error');
                return;
            }
            if (!this.feedbackForm.content || !this.feedbackForm.content.trim()) {
                window.showNotification('请输入反馈内容', 'error');
                return;
            }

            this.submitting = true;
            axios.post('/mobile/feedback/add', {
                type: this.feedbackForm.type,
                content: this.feedbackForm.content
            }, {
                headers: {
                    'Authorization': 'Bearer ' + this.token
                }
            }).then(response => {
                if (response.data.code === 0) {
                    window.showNotification('提交成功', 'success');
                    this.showAddFeedback = false;
                    this.resetForm();
                    this.currentPage = 1;
                    this.loadFeedbacks();
                } else {
                    window.showNotification(response.data.message, 'error');
                }
            }).catch(error => {
                console.error('提交反馈失败:', error);
                window.showNotification('提交反馈失败', 'error');
            }).finally(() => {
                this.submitting = false;
            });
        },

        resetForm() {
            this.feedbackForm = {
                type: '',
                content: ''
            };
        },

        getTypeIcon(type) {
            const icons = {
                'bug': 'fas fa-bug',
                'feature': 'fas fa-lightbulb',
                'other': 'fas fa-comment-dots'
            };
            return icons[type] || 'fas fa-comment-dots';
        },

        getTypeName(type) {
            const names = {
                'bug': '问题反馈',
                'feature': '功能建议',
                'question': '问题咨询',
                'other': '其他'
            };
            return names[type] || '其他';
        },

        getStatusName(status) {
            const names = {
                'pending': '待处理',
                'processing': '处理中',
                'resolved': '已解决',
                'closed': '已关闭'
            };
            return names[status] || '未知';
        },

        formatTime(time) {
            if (!time) return '';
            const date = new Date(time);
            const now = new Date();
            const diff = now - date;

            const minute = 60 * 1000;
            const hour = 60 * minute;
            const day = 24 * hour;

            if (diff < minute) {
                return '刚刚';
            } else if (diff < hour) {
                return Math.floor(diff / minute) + '分钟前';
            } else if (diff < day) {
                return Math.floor(diff / hour) + '小时前';
            } else if (diff < 7 * day) {
                return Math.floor(diff / day) + '天前';
            } else {
                const year = date.getFullYear();
                const month = String(date.getMonth() + 1).padStart(2, '0');
                const dayStr = String(date.getDate()).padStart(2, '0');
                return `${year}-${month}-${dayStr}`;
            }
        },

        goBack() {
            window.location.href = '/mobile/services/';
        }
    }
});

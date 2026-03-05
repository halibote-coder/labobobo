new Vue({
    el: '#mobileMessagesApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        currentTab: 'inbox',
        messages: [],
        loading: false,
        loadingMore: false,
        page: 1,
        pageSize: 20,
        hasMore: true,
        total: 0,

        unreadCount: 0,
        readCount: 0,
        readFilter: null,

        showComposeModal: false,
        showDetailModal: false,
        selectedMessage: null,
        sending: false,

        composeForm: {
            receiver_id: null,
            receiver_name: '',
            content: ''
        },
        searchResults: [],
        searchTimer: null
    },

    mounted() {
        this.loadUnreadCount();
        this.loadMessages();
        this.setupScrollListener();
    },

    beforeDestroy() {
        this.removeScrollListener();
    },

    methods: {
        setupScrollListener() {
            const scrollHandler = () => {
                const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
                const windowHeight = window.innerHeight;
                const documentHeight = document.documentElement.scrollHeight;
                
                if (scrollTop + windowHeight >= documentHeight - 100 && !this.loading && !this.loadingMore && this.hasMore) {
                    this.loadMore();
                }
            };
            
            window.addEventListener('scroll', scrollHandler);
            this.scrollHandler = scrollHandler;
        },

        removeScrollListener() {
            if (this.scrollHandler) {
                window.removeEventListener('scroll', this.scrollHandler);
            }
        },

        goToMood() {
            window.location.href = '/mobile/mood/index';
        },

        switchTab(tab) {
            this.currentTab = tab;
            this.page = 1;
            this.hasMore = true;
            this.messages = [];
            this.readFilter = null;
            this.loadMessages();
        },

        setReadFilter(filter) {
            this.readFilter = filter;
            this.page = 1;
            this.hasMore = true;
            this.messages = [];
            this.loadMessages();
        },

        async loadMessages() {
            this.loading = true;
            try {
                const endpoint = this.currentTab === 'inbox' ? '/mobile/messages/listmessage/inbox' : '/mobile/messages/listmessage/sent';
                let url = `${endpoint}?page=${this.page}&pageSize=${this.pageSize}`;
                
                if (this.currentTab === 'inbox' && this.readFilter !== null) {
                    url += `&is_read=${this.readFilter}`;
                }
                
                const response = await fetch(url, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                
                const data = await response.json();
                
                if (data.code === 0 && data.data.messages) {
                    if (this.page === 1) {
                        this.messages = data.data.messages;
                    } else {
                        this.messages = [...this.messages, ...data.data.messages];
                    }
                    this.hasMore = data.data.has_more;
                    this.total = data.data.total;
                    
                    if (this.currentTab === 'inbox' && this.readFilter === 1) {
                        this.readCount = data.data.total;
                    }
                }
            } catch (error) {
                console.error('加载消息失败:', error);
                window.showNotification('加载失败', 'error');
            } finally {
                this.loading = false;
            }
        },

        async loadMore() {
            if (this.loadingMore || !this.hasMore) return;
            
            this.loadingMore = true;
            this.page++;
            await this.loadMessages();
            this.loadingMore = false;
        },

        async loadUnreadCount() {
            try {
                const response = await fetch('/mobile/messages/listmessage/unread', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                
                const data = await response.json();
                
                if (data.code === 0) {
                    this.unreadCount = data.data.unread_count;
                }
            } catch (error) {
                console.error('获取未读数量失败:', error);
            }
        },

        viewMessage(message) {
            this.selectedMessage = message;
            this.showDetailModal = true;
            
            if (this.currentTab === 'inbox' && !message.is_read) {
                this.markAsRead(message.id);
            }
        },

        async markAsRead(messageId) {
            try {
                const response = await fetch(`/mobile/messages/updatemessage/${messageId}`, {
                    method: 'PUT',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                
                const result = await response.json();
                if (result.code === 0) {
                    const message = this.messages.find(m => m.id === messageId);
                    if (message) {
                        message.is_read = 1;
                    }
                    if (this.unreadCount > 0) {
                        this.unreadCount--;
                    }
                }
            } catch (error) {
                console.error('标记已读失败:', error);
            }
        },

        async deleteMessage(message) {
            const confirmed = await window.confirmDialog('确定要删除这条消息吗？');
            if (!confirmed) return;
            
            try {
                const response = await fetch(`/mobile/messages/deletemessage/${message.id}`, {
                    method: 'DELETE',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                
                const result = await response.json();
                if (result.code === 0) {
                    const index = this.messages.findIndex(m => m.id === message.id);
                    if (index !== -1) {
                        this.messages.splice(index, 1);
                    }
                    if (!message.is_read && this.currentTab === 'inbox' && this.unreadCount > 0) {
                        this.unreadCount--;
                    }
                    this.total--;
                    window.showNotification('删除成功', 'success');
                } else {
                    window.showNotification(result.message || '删除失败', 'error');
                }
            } catch (error) {
                console.error('删除消息失败:', error);
                window.showNotification('删除失败', 'error');
            }
        },

        async clearAllRead() {
            if (this.readCount === 0) return;
            
            const confirmed = await window.confirmDialog(`确定要清空 ${this.readCount} 条已读消息吗？`);
            if (!confirmed) return;
            
            try {
                const response = await fetch('/mobile/messages/deletemessage/clear-read', {
                    method: 'DELETE',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                
                const result = await response.json();
                if (result.code === 0) {
                    this.messages = this.messages.filter(m => !m.is_read);
                    this.readCount = 0;
                    this.total -= this.readCount;
                    window.showNotification('清空成功', 'success');
                } else {
                    window.showNotification(result.message || '清空失败', 'error');
                }
            } catch (error) {
                console.error('清空已读消息失败:', error);
                window.showNotification('清空失败', 'error');
            }
        },

        searchUser() {
            if (!this.composeForm.receiver_name.trim()) {
                this.searchResults = [];
                return;
            }

            clearTimeout(this.searchTimer);
            this.searchTimer = setTimeout(() => {
                fetch(`/user/search?keyword=${this.composeForm.receiver_name}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.code === 0) {
                        this.searchResults = data.data || [];
                    } else {
                        this.searchResults = [];
                    }
                })
                .catch(error => {
                    console.error('搜索用户失败:', error);
                    this.searchResults = [];
                });
            }, 300);
        },

        selectReceiver(user) {
            this.composeForm.receiver_id = user.id;
            this.composeForm.receiver_name = user.username;
            this.searchResults = [];
        },

        async sendMessage() {
            if (!this.composeForm.receiver_id) {
                window.showNotification('请选择接收人', 'error');
                return;
            }
            if (!this.composeForm.content.trim()) {
                window.showNotification('请输入内容', 'error');
                return;
            }

            this.sending = true;
            try {
                const response = await fetch('/mobile/messages/send', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        receiver_id: this.composeForm.receiver_id,
                        content: this.composeForm.content
                    })
                });

                const data = await response.json();
                
                if (data.code === 0) {
                    this.showComposeModal = false;
                    this.resetComposeForm();
                    window.showNotification('发送成功', 'success');
                    
                    if (this.currentTab === 'sent') {
                        this.page = 1;
                        this.messages = [];
                        this.loadMessages();
                    }
                } else {
                    window.showNotification(data.message || '发送失败', 'error');
                }
            } catch (error) {
                console.error('发送消息失败:', error);
                window.showNotification('发送失败', 'error');
            } finally {
                this.sending = false;
            }
        },

        resetComposeForm() {
            this.composeForm = {
                receiver_id: null,
                receiver_name: '',
                content: ''
            };
            this.searchResults = [];
        },

        replyMessage() {
            this.showDetailModal = false;
            this.showComposeModal = true;
            this.composeForm.receiver_id = this.selectedMessage.sender_id;
            this.composeForm.receiver_name = this.selectedMessage.sender_name;
        },

        formatTime(dateString) {
            if (!dateString) return '';
            const date = new Date(dateString);
            const now = new Date();
            const diff = now - date;
            
            const oneMinute = 60 * 1000;
            const oneHour = 60 * oneMinute;
            const oneDay = 24 * oneHour;
            
            if (diff < oneMinute) {
                return '刚刚';
            } else if (diff < oneHour) {
                return `${Math.floor(diff / oneMinute)}分钟前`;
            } else if (diff < oneDay) {
                return `${Math.floor(diff / oneHour)}小时前`;
            } else if (diff < 7 * oneDay) {
                return `${Math.floor(diff / oneDay)}天前`;
            } else {
                const month = String(date.getMonth() + 1).padStart(2, '0');
                const day = String(date.getDate()).padStart(2, '0');
                return `${month}-${day}`;
            }
        }
    }
});

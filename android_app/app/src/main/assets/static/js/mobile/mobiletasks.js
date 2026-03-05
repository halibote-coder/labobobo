new Vue({
    el: '#mobileTaskApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        tasks: [],
        loading: false,
        loadingMore: false,
        
        currentTab: 'all',
        searchQuery: '',
        
        page: 1,
        pageSize: 20,
        hasMore: true,
        total: 0,
        
        stats: {
            total_tasks: 0,
            completed_tasks: 0,
            overdue_tasks: 0,
            completion_rate: 0
        },

        showAddTask: false,
        showEditTask: false,
        showTaskDetail: false,
        showLongPressMenu: false,
        showFilterMenu: false,
        selectedTask: null,
        saving: false,

        selectedTasks: [],

        refreshing: false,
        refreshTranslate: 0,
        refreshStartY: 0,
        refreshThreshold: 60,

        longPressTimer: null,
        longPressThreshold: 500,
        longPressTask: null,
        touchStartTime: 0,
        touchStartX: 0,
        touchStartY: 0,
        isSwiping: false,

        selectedQuadrant: '',
        sortBy: 'due_date',
        sortOrder: 'desc',

        taskForm: {
            id: null,
            title: '',
            content: '',
            quadrant: '1',
            due_date: '',
            completed: false,
            repeat_type: ''
        },

        quadrants: [
            { id: '1', name: '重要且紧急' },
            { id: '2', name: '重要不紧急' },
            { id: '3', name: '紧急不重要' },
            { id: '4', name: '不紧急不重要' }
        ]
    },
    computed: {
        filteredTasks() {
            let tasks = this.tasks.slice();

            if (this.searchQuery) {
                const query = this.searchQuery.toLowerCase();
                tasks = tasks.filter(task =>
                    task.title.toLowerCase().includes(query) ||
                    (task.content && task.content.toLowerCase().includes(query))
                );
            }

            if (this.selectedQuadrant) {
                tasks = tasks.filter(task => task.quadrant === this.selectedQuadrant);
            }

            switch (this.currentTab) {
                case 'today':
                    const today = new Date();
                    const todayStr = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`;
                    tasks = tasks.filter(task => task.due_date === todayStr);
                    break;
                case 'overdue':
                    const todayDate = new Date();
                    todayDate.setHours(0, 0, 0, 0);
                    tasks = tasks.filter(task => {
                        if (!task.due_date || task.completed) return false;
                        const dueDate = new Date(task.due_date);
                        return dueDate < todayDate;
                    });
                    break;
                case 'completed':
                    tasks = tasks.filter(task => task.completed);
                    break;
            }

            return tasks.sort((a, b) => {
                if (a.isNew !== b.isNew) {
                    return a.isNew ? -1 : 1;
                }
                if (this.currentTab !== 'all' && a.completed !== b.completed) {
                    return a.completed ? 1 : -1;
                }

                let comparison = 0;
                switch (this.sortBy) {
                    case 'due_date':
                        if (a.due_date && b.due_date) {
                            comparison = new Date(a.due_date) - new Date(b.due_date);
                        } else if (a.due_date) {
                            comparison = -1;
                        } else if (b.due_date) {
                            comparison = 1;
                        }
                        break;
                    case 'created_at':
                        if (a.created_at && b.created_at) {
                            comparison = new Date(a.created_at) - new Date(b.created_at);
                        } else if (a.created_at) {
                            comparison = -1;
                        } else if (b.created_at) {
                            comparison = 1;
                        }
                        break;
                    case 'priority':
                        const priorityOrder = { '1': 1, '2': 2, '3': 3, '4': 4 };
                        const aPriority = priorityOrder[a.quadrant] || 5;
                        const bPriority = priorityOrder[b.quadrant] || 5;
                        comparison = aPriority - bPriority;
                        break;
                }

                return this.sortOrder === 'asc' ? comparison : -comparison;
            });
        }
    },
    mounted() {
        this.loadTasks();
        this.loadStats();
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

        async loadTasks() {
            this.loading = true;
            this.page = 1;
            try {
                const response = await fetch(`/mobile/tasks/listtask?page=${this.page}&pageSize=${this.pageSize}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                const data = await response.json();
                if (data.code === 0 && data.data.tasks) {
                    this.tasks = data.data.tasks;
                    this.hasMore = data.data.has_more;
                    this.total = data.data.total;
                    this.loadStats();
                }
            } catch (error) {
                console.error('加载任务失败:', error);
            } finally {
                this.loading = false;
            }
        },

        async loadMore() {
            if (this.loadingMore || !this.hasMore) return;
            
            this.loadingMore = true;
            this.page++;
            try {
                const response = await fetch(`/mobile/tasks/listtask?page=${this.page}&pageSize=${this.pageSize}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                const data = await response.json();
                if (data.code === 0 && data.data.tasks) {
                    this.tasks = [...this.tasks, ...data.data.tasks];
                    this.hasMore = data.data.has_more;
                }
            } catch (error) {
                console.error('加载更多任务失败:', error);
            } finally {
                this.loadingMore = false;
            }
        },

        async loadStats() {
            try {
                const response = await fetch('/mobile/tasks/listtask/stats', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                const data = await response.json();
                if (data.code === 0 && data.data) {
                    this.stats = {
                        total_tasks: data.data.total_tasks || 0,
                        completed_tasks: data.data.completed_tasks || 0,
                        overdue_tasks: data.data.overdue_tasks || 0,
                        completion_rate: data.data.completion_rate || 0
                    };
                }
            } catch (error) {
                console.error('加载统计失败:', error);
                this.stats = {
                    total_tasks: this.total || 0,
                    completed_tasks: this.tasks.filter(task => task.completed).length,
                    overdue_tasks: this.tasks.filter(task => {
                        if (!task.due_date || task.completed) return false;
                        const dueDate = new Date(task.due_date);
                        return dueDate < new Date();
                    }).length,
                    completion_rate: this.total > 0 
                        ? (this.tasks.filter(task => task.completed).length / this.total) * 100 
                        : 0
                };
            }
        },

        switchTab(tab) {
            if (tab === 'stats') {
                window.location.href = '/mobile/tasks/stats';
                return;
            }
            this.currentTab = tab;
            this.page = 1;
            this.hasMore = true;
            this.loadTasks();
        },

        handleSearch() {
            this.filteredTasks;
        },

        getQuadrantName(quadrant) {
            const quadrantInfo = this.quadrants.find(q => q.id === quadrant);
            return quadrantInfo ? quadrantInfo.name : '未知';
        },

        formatDate(dateString) {
            if (!dateString) return '';
            const date = new Date(dateString);
            const today = new Date();
            const tomorrow = new Date(today);
            tomorrow.setDate(tomorrow.getDate() + 1);

            today.setHours(0, 0, 0, 0);
            tomorrow.setHours(0, 0, 0, 0);
            date.setHours(0, 0, 0, 0);

            if (date.getTime() === today.getTime()) {
                return '今天';
            } else if (date.getTime() === tomorrow.getTime()) {
                return '明天';
            } else {
                const year = date.getFullYear();
                const month = String(date.getMonth() + 1).padStart(2, '0');
                const day = String(date.getDate()).padStart(2, '0');
                return `${year}-${month}-${day}`;
            }
        },

        formatDateTime(dateString) {
            if (!dateString) return '';
            const date = new Date(dateString);
            const year = date.getFullYear();
            const month = String(date.getMonth() + 1).padStart(2, '0');
            const day = String(date.getDate()).padStart(2, '0');
            const hours = String(date.getHours()).padStart(2, '0');
            const minutes = String(date.getMinutes()).padStart(2, '0');
            return `${year}-${month}-${day} ${hours}:${minutes}`;
        },

        formatTaskData(task) {
            if (!task) return null;
            const formattedTask = {
                ...task,
                due_date: task.due_date ? this.formatDate(task.due_date) : '',
                created_at: task.created_at ? (typeof task.created_at === 'string' ? task.created_at : this.formatDateTime(task.created_at)) : '',
                updated_at: task.updated_at ? (typeof task.updated_at === 'string' ? task.updated_at : this.formatDateTime(task.updated_at)) : ''
            };
            
            this.checkTaskDueStatus(formattedTask);
            return formattedTask;
        },

        checkTaskDueStatus(task) {
            if (!task.due_date || task.completed) {
                task.isOverdue = false;
                task.isNearDue = false;
                return;
            }

            const today = new Date();
            today.setHours(0, 0, 0, 0);
            
            const dueDate = new Date(task.due_date);
            dueDate.setHours(0, 0, 0, 0);

            const diffDays = Math.ceil((dueDate - today) / (1000 * 60 * 60 * 24));
            
            task.isOverdue = diffDays < 0;
            task.isNearDue = diffDays >= 0 && diffDays <= 2;
        },

        toggleFilterMenu() {
            this.showFilterMenu = !this.showFilterMenu;
        },

        selectQuadrant(quadrant) {
            this.selectedQuadrant = quadrant;
        },

        selectSort(sortBy) {
            this.sortBy = sortBy;
        },

        selectSortOrder(sortOrder) {
            this.sortOrder = sortOrder;
        },

        resetFilters() {
            this.selectedQuadrant = '';
            this.sortBy = 'due_date';
            this.sortOrder = 'desc';
        },

        async toggleTaskCompletion(task) {
            task.isCompleting = true;
            try {
                const response = await fetch(`/mobile/tasks/updatetask/${task.id}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        completed: !task.completed
                    })
                });

                const result = await response.json();
                if (result.code === 0) {
                    task.completed = !task.completed;
                    this.loadStats();
                    window.showNotification(task.completed ? '任务已完成' : '任务已恢复', 'success');
                } else {
                    window.showNotification(result.message || '操作失败', 'error');
                }
            } catch (error) {
                console.error('更新任务状态失败:', error);
                window.showNotification('操作失败', 'error');
            } finally {
                task.isCompleting = false;
            }
        },

        async saveTask() {
            if (!this.taskForm.title.trim()) {
                window.showNotification('请输入任务标题', 'error');
                return;
            }

            if (!this.taskForm.quadrant) {
                window.showNotification('请选择象限分类', 'error');
                return;
            }

            this.saving = true;
            try {
                const response = await fetch('/mobile/tasks/inserttask', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        title: this.taskForm.title,
                        content: this.taskForm.content,
                        quadrant: this.taskForm.quadrant,
                        due_date: this.taskForm.due_date,
                        completed: this.taskForm.completed,
                        repeat_type: this.taskForm.repeat_type
                    })
                });

                if (response.ok) {
                    const result = await response.json();
                    if (result.code === 0) {
                        const formattedTask = this.formatTaskData(result.data);
                        formattedTask.isNew = true;
                        this.tasks.unshift(formattedTask);
                        this.total++;
                        this.loadStats();
                        this.showAddTask = false;
                        this.resetTaskForm();
                        window.showNotification('任务添加成功', 'success');
                        
                        setTimeout(() => {
                            formattedTask.isNew = false;
                        }, 3000);
                    } else {
                        window.showNotification(result.message || '添加任务失败', 'error');
                    }
                } else {
                    window.showNotification('添加任务失败', 'error');
                }
            } catch (error) {
                console.error('添加任务失败:', error);
                window.showNotification('添加任务失败', 'error');
            } finally {
                this.saving = false;
            }
        },

        async updateTask() {
            if (!this.taskForm.title.trim()) {
                window.showNotification('请输入任务标题', 'error');
                return;
            }

            if (!this.taskForm.quadrant) {
                window.showNotification('请选择象限分类', 'error');
                return;
            }

            this.saving = true;
            try {
                const response = await fetch(`/mobile/tasks/updatetask/${this.taskForm.id}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        title: this.taskForm.title,
                        content: this.taskForm.content,
                        quadrant: this.taskForm.quadrant,
                        due_date: this.taskForm.due_date,
                        completed: this.taskForm.completed,
                        repeat_type: this.taskForm.repeat_type
                    })
                });

                if (response.ok) {
                    const result = await response.json();
                    if (result.code === 0) {
                        const formattedTask = this.formatTaskData(result.data);
                        const index = this.tasks.findIndex(t => t.id === this.taskForm.id);
                        if (index !== -1) {
                            this.tasks[index] = formattedTask;
                        }
                        this.loadStats();
                        this.showEditTask = false;
                        this.resetTaskForm();
                        window.showNotification('任务更新成功', 'success');
                    } else {
                        window.showNotification(result.message || '更新任务失败', 'error');
                    }
                } else {
                    window.showNotification('更新任务失败', 'error');
                }
            } catch (error) {
                console.error('更新任务失败:', error);
                window.showNotification('更新任务失败', 'error');
            } finally {
                this.saving = false;
            }
        },

        editTask(task) {
            this.taskForm = {
                id: task.id,
                title: task.title,
                content: task.content,
                quadrant: task.quadrant,
                due_date: task.due_date,
                completed: task.completed,
                repeat_type: task.repeat_type || ''
            };
            this.showEditTask = true;
        },

        editFromDetail() {
            this.showTaskDetail = false;
            this.editTask(this.selectedTask);
        },

        viewTaskDetail(task) {
            this.selectedTask = task;
            this.showTaskDetail = true;
        },

        async deleteTask(task) {
            const confirmed = await window.confirmDialog('确定要删除这个任务吗？');
            if (!confirmed) return;
            
            task.isDeleting = true;
            try {
                const response = await fetch(`/mobile/tasks/deletetask/${task.id}`, {
                    method: 'DELETE',
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });

                const result = await response.json();
                if (result.code === 0) {
                    setTimeout(() => {
                        this.tasks = this.tasks.filter(t => t.id !== task.id);
                        this.total--;
                        this.loadStats();
                        window.showNotification('任务删除成功', 'success');
                    }, 300);
                } else {
                    task.isDeleting = false;
                    window.showNotification(result.message || '删除任务失败', 'error');
                }
            } catch (error) {
                console.error('删除任务失败:', error);
                task.isDeleting = false;
                window.showNotification('删除任务失败', 'error');
            }
        },

        resetTaskForm() {
            this.taskForm = {
                id: null,
                title: '',
                content: '',
                quadrant: '1',
                due_date: '',
                completed: false
            };
        },

        handleTouchStart(e) {
            this.refreshStartY = e.touches[0].clientY;
        },

        handleTouchMove(e) {
            if (this.refreshing) return;
            
            const currentY = e.touches[0].clientY;
            const diff = currentY - this.refreshStartY;
            
            if (diff > 0) {
                this.refreshTranslate = Math.min(diff * 0.5, 100);
            }
        },

        async handleTouchEnd() {
            if (this.refreshing) return;
            
            if (this.refreshTranslate >= this.refreshThreshold) {
                this.refreshTranslate = this.refreshThreshold;
                await this.refreshTasks();
            } else {
                this.refreshTranslate = 0;
            }
        },

        async refreshTasks() {
            this.refreshing = true;
            try {
                await this.loadTasks();
                window.showNotification('刷新成功', 'success');
            } catch (error) {
                console.error('刷新失败:', error);
                window.showNotification('刷新失败', 'error');
            } finally {
                this.refreshing = false;
                this.refreshTranslate = 0;
            }
        },

        get refreshText() {
            if (this.refreshing) return '刷新中...';
            if (this.refreshTranslate >= this.refreshThreshold) return '释放立即刷新';
            return '下拉刷新';
        },

        handleTouchStartItem(task, event) {
            this.touchStartTime = Date.now();
            this.touchStartX = event.touches[0].clientX;
            this.touchStartY = event.touches[0].clientY;
            this.longPressTask = task;
            this.isSwiping = false;
            
            this.longPressTimer = setTimeout(() => {
                this.showLongPressMenu = true;
            }, this.longPressThreshold);
        },

        handleTouchMoveItem(task, event) {
            const currentX = event.touches[0].clientX;
            const currentY = event.touches[0].clientY;
            const moveX = Math.abs(currentX - this.touchStartX);
            const moveY = Math.abs(currentY - this.touchStartY);
            
            if (moveX > 10 || moveY > 10) {
                this.isSwiping = true;
                clearTimeout(this.longPressTimer);
            }
        },

        handleTouchEndItem(task) {
            clearTimeout(this.longPressTimer);
            
            const touchDuration = Date.now() - this.touchStartTime;
            if (touchDuration < this.longPressThreshold && !this.isSwiping) {
                this.viewTaskDetail(task);
            }
        },

        isTaskSelected(taskId) {
            return this.selectedTasks.includes(taskId);
        },

        toggleTaskSelection(task) {
            const index = this.selectedTasks.indexOf(task.id);
            if (index === -1) {
                this.selectedTasks.push(task.id);
            } else {
                this.selectedTasks.splice(index, 1);
            }
        },

        clearSelection() {
            this.selectedTasks = [];
        },

        async batchComplete() {
            if (this.selectedTasks.length === 0) return;
            
            try {
                const promises = this.selectedTasks.map(taskId => 
                    fetch(`/mobile/tasks/updatetask/${taskId}`, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json',
                            'Authorization': `Bearer ${this.token}`
                        },
                        body: JSON.stringify({ completed: true })
                    })
                );
                
                await Promise.all(promises);
                
                this.tasks.forEach(task => {
                    if (this.selectedTasks.includes(task.id)) {
                        task.completed = true;
                    }
                });
                
                this.selectedTasks = [];
                this.loadStats();
                window.showNotification('批量完成成功', 'success');
            } catch (error) {
                console.error('批量完成失败:', error);
                window.showNotification('批量完成失败', 'error');
            }
        },

        async batchUncomplete() {
            if (this.selectedTasks.length === 0) return;
            
            try {
                const promises = this.selectedTasks.map(taskId => 
                    fetch(`/mobile/tasks/updatetask/${taskId}`, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json',
                            'Authorization': `Bearer ${this.token}`
                        },
                        body: JSON.stringify({ completed: false })
                    })
                );
                
                await Promise.all(promises);
                
                this.tasks.forEach(task => {
                    if (this.selectedTasks.includes(task.id)) {
                        task.completed = false;
                    }
                });
                
                this.selectedTasks = [];
                this.loadStats();
                window.showNotification('批量恢复成功', 'success');
            } catch (error) {
                console.error('批量恢复失败:', error);
                window.showNotification('批量恢复失败', 'error');
            }
        },

        async batchDelete() {
            if (this.selectedTasks.length === 0) return;
            
            const confirmed = await window.confirmDialog(`确定要删除选中的 ${this.selectedTasks.length} 个任务吗？`);
            if (!confirmed) return;
            
            try {
                const promises = this.selectedTasks.map(taskId => 
                    fetch(`/mobile/tasks/deletetask/${taskId}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    })
                );
                
                await Promise.all(promises);
                
                this.tasks = this.tasks.filter(task => !this.selectedTasks.includes(task.id));
                this.total -= this.selectedTasks.length;
                this.selectedTasks = [];
                this.loadStats();
                window.showNotification('批量删除成功', 'success');
            } catch (error) {
                console.error('批量删除失败:', error);
                window.showNotification('批量删除失败', 'error');
            }
        },

        quickComplete() {
            if (this.longPressTask) {
                this.toggleTaskCompletion(this.longPressTask);
                this.showLongPressMenu = false;
            }
        },

        quickUncomplete() {
            if (this.longPressTask) {
                this.toggleTaskCompletion(this.longPressTask);
                this.showLongPressMenu = false;
            }
        },

        quickEdit() {
            if (this.longPressTask) {
                this.editTask(this.longPressTask);
                this.showLongPressMenu = false;
            }
        },

        quickDelete() {
            if (this.longPressTask) {
                this.deleteTask(this.longPressTask);
                this.showLongPressMenu = false;
            }
        },

        goToMood() {
            window.location.href = '/mobile/mood/index';
        },

        goToStats() {
            window.location.href = '/mobile/tasks/stats';
        },

        async logout() {
            const confirmed = await window.confirmDialog('确定要退出登录吗？');
            if (confirmed) {
                localStorage.removeItem('token');
                localStorage.removeItem('user');
                window.location.href = '/mobile/auth/signup';
            }
        }
    }
});

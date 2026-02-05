
new Vue({
    el: '#mobileTaskApp',
    data: {
        currentUser: authInfo.user,
        token: authInfo.token,

        tasks: [],
        loading: false,
        
        currentTab: 'all',
        searchQuery: '',
        
        stats: {
            total_tasks: 0,
            completed_tasks: 0,
            overdue_tasks: 0,
            completion_rate: 0
        },

        showAddTask: false,
        showEditTask: false,
        showTaskDetail: false,
        selectedTask: null,

        taskForm: {
            id: null,
            title: '',
            content: '',
            quadrant: '1',
            due_date: '',
            completed: false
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

            switch (this.currentTab) {
                case 'today':
                    const today = new Date().toISOString().split('T')[0];
                    tasks = tasks.filter(task => task.due_date === today);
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
                if (a.completed !== b.completed) {
                    return a.completed ? 1 : -1;
                }
                if (a.due_date && b.due_date) {
                    return new Date(a.due_date) - new Date(b.due_date);
                }
                return b.id - a.id;
            });
        }
    },
    mounted() {
        this.loadTasks();
        this.loadStats();
    },
    methods: {
        async loadTasks() {
            this.loading = true;
            try {
                const response = await fetch('/tasks/list', {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                const data = await response.json();
                if (data.code === 0 && data.data.tasks) {
                    this.tasks = data.data.tasks;
                    this.loadStats();
                }
            } catch (error) {
                console.error('加载任务失败:', error);
            } finally {
                this.loading = false;
            }
        },

        async loadStats() {
            try {
                const response = await fetch('/tasks/list/stats', {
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
                const today = new Date().toISOString().split('T')[0];
                const todayDate = new Date();
                todayDate.setHours(0, 0, 0, 0);

                const completedTasks = this.tasks.filter(task => task.completed);
                const overdueTasks = this.tasks.filter(task => {
                    if (!task.due_date || task.completed) return false;
                    const dueDate = new Date(task.due_date);
                    return dueDate < todayDate;
                });

                this.stats = {
                    total_tasks: this.tasks.length,
                    completed_tasks: completedTasks.length,
                    overdue_tasks: overdueTasks.length,
                    completion_rate: this.tasks.length > 0 
                        ? (completedTasks.length / this.tasks.length) * 100 
                        : 0
                };
            }
        },

        switchTab(tab) {
            this.currentTab = tab;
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
                return dateString;
            }
        },

        formatDateTime(dateString) {
            if (!dateString) return '';
            const date = new Date(dateString);
            return date.toLocaleString('zh-CN', {
                year: 'numeric',
                month: '2-digit',
                day: '2-digit',
                hour: '2-digit',
                minute: '2-digit'
            });
        },

        async toggleTaskCompletion(task) {
            try {
                const response = await fetch(`/tasks/onetask/${task.id}`, {
                    method: 'PUT',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${this.token}`
                    },
                    body: JSON.stringify({
                        completed: !task.completed
                    })
                });

                if (response.ok) {
                    task.completed = !task.completed;
                    this.loadStats();
                    window.showNotification(task.completed ? '任务已完成' : '任务已恢复', 'success');
                } else {
                    window.showNotification('操作失败', 'error');
                }
            } catch (error) {
                console.error('更新任务状态失败:', error);
                window.showNotification('操作失败', 'error');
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

            try {
                const response = await fetch('/tasks/list', {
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
                        completed: this.taskForm.completed
                    })
                });

                if (response.ok) {
                    const newTask = await response.json();
                    this.tasks.unshift(newTask);
                    this.loadStats();
                    this.showAddTask = false;
                    this.resetTaskForm();
                    window.showNotification('任务添加成功', 'success');
                } else {
                    window.showNotification('添加任务失败', 'error');
                }
            } catch (error) {
                console.error('添加任务失败:', error);
                window.showNotification('添加任务失败', 'error');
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

            try {
                const response = await fetch(`/tasks/list/${this.taskForm.id}`, {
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
                        completed: this.taskForm.completed
                    })
                });

                if (response.ok) {
                    const updatedTask = await response.json();
                    const index = this.tasks.findIndex(t => t.id === this.taskForm.id);
                    if (index !== -1) {
                        this.tasks[index] = updatedTask;
                    }
                    this.loadStats();
                    this.showEditTask = false;
                    this.resetTaskForm();
                    window.showNotification('任务更新成功', 'success');
                } else {
                    window.showNotification('更新任务失败', 'error');
                }
            } catch (error) {
                console.error('更新任务失败:', error);
                window.showNotification('更新任务失败', 'error');
            }
        },

        editTask(task) {
            this.taskForm = {
                id: task.id,
                title: task.title,
                content: task.content,
                quadrant: task.quadrant,
                due_date: task.due_date,
                completed: task.completed
            };
            this.showEditTask = true;
        },

        viewTaskDetail(task) {
            this.selectedTask = task;
            this.showTaskDetail = true;
        },

        deleteTask(task) {
            window.confirmDialog('确定要删除这个任务吗？', async () => {
                try {
                    const response = await fetch(`/tasks/list/delete/${task.id}`, {
                        method: 'DELETE',
                        headers: {
                            'Authorization': `Bearer ${this.token}`
                        }
                    });

                    if (response.ok) {
                        this.tasks = this.tasks.filter(t => t.id !== task.id);
                        this.loadStats();
                        window.showNotification('任务删除成功', 'success');
                    } else {
                        window.showNotification('删除任务失败', 'error');
                    }
                } catch (error) {
                    console.error('删除任务失败:', error);
                    window.showNotification('删除任务失败', 'error');
                }
            });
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

        logout() {
            window.confirmDialog('确定要退出登录吗？', () => {
                localStorage.removeItem('authInfo');
                window.location.href = '/auth/signup';
            });
        }
    }
});
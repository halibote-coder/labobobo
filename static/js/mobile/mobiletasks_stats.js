new Vue({
    el: '#mobileTaskStatsApp',
    data: {
        currentUser: window.authInfo ? window.authInfo.user : null,
        token: window.authInfo ? window.authInfo.token : null,

        statsPeriod: 'day',
        statsLoading: false,
        detailedStats: {
            total_tasks: 0,
            completed_tasks: 0,
            overdue_tasks: 0,
            completion_rate: 0,
            trend_data: [],
            quadrant_data: []
        },
        trendChart: null,
        quadrantChart: null
    },
    mounted() {
        this.loadDetailedStats();
    },
    beforeDestroy() {
        if (this.trendChart) {
            this.trendChart.destroy();
        }
        if (this.quadrantChart) {
            this.quadrantChart.destroy();
        }
    },
    methods: {
        goBack() {
            window.location.href = '/mobile/tasks/index';
        },

        switchStatsPeriod(period) {
            this.statsPeriod = period;
            this.loadDetailedStats();
        },

        async loadDetailedStats() {
            this.statsLoading = true;
            try {
                const response = await fetch(`/mobile/tasks/list/detailed_stats?period=${this.statsPeriod}`, {
                    headers: {
                        'Authorization': `Bearer ${this.token}`
                    }
                });
                const data = await response.json();
                console.log('Debug API response:', data);
                if (data.code === 0 && data.data) {
                    this.detailedStats = {
                        total_tasks: data.data.total_tasks || 0,
                        completed_tasks: data.data.completed_tasks || 0,
                        overdue_tasks: data.data.overdue_tasks || 0,
                        completion_rate: data.data.completion_rate || 0,
                        trend_data: data.data.trend_data || [],
                        quadrant_data: data.data.quadrant_data || []
                    };
                    console.log('Debug detailedStats:', this.detailedStats);
                    this.$nextTick(() => {
                        this.renderTrendChart();
                        this.renderQuadrantChart();
                    });
                }
            } catch (error) {
                console.error('加载详细统计失败:', error);
                window.showNotification('加载统计失败', 'error');
            } finally {
                this.statsLoading = false;
            }
        },

        renderTrendChart() {
            const ctx = document.getElementById('trendChart');
            if (!ctx) return;

            if (this.trendChart) {
                this.trendChart.destroy();
            }

            const labels = this.detailedStats.trend_data.map(item => {
                if (item.date) {
                    const date = new Date(item.date);
                    return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' });
                }
                return item.date || '';
            });
            const totalData = this.detailedStats.trend_data.map(item => item.total || 0);
            const completedData = this.detailedStats.trend_data.map(item => item.completed || 0);

            this.trendChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [
                        {
                            label: '任务数',
                            data: totalData,
                            borderColor: '#4a90e2',
                            backgroundColor: 'rgba(74, 144, 226, 0.1)',
                            fill: true,
                            tension: 0.4
                        },
                        {
                            label: '完成数',
                            data: completedData,
                            borderColor: '#52c41a',
                            backgroundColor: 'rgba(82, 196, 26, 0.1)',
                            fill: true,
                            tension: 0.4
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                stepSize: 1
                            }
                        }
                    }
                }
            });
        },

        renderQuadrantChart() {
            const ctx = document.getElementById('quadrantChart');
            if (!ctx) return;

            if (this.quadrantChart) {
                this.quadrantChart.destroy();
            }

            const quadrantNames = ['重要且紧急', '重要不紧急', '紧急不重要', '不紧急不重要'];
            const quadrantColors = ['#ff4d4f', '#faad14', '#1890ff', '#52c41a'];
            const quadrantCounts = this.detailedStats.quadrant_data.map(item => item.count || 0);

            this.quadrantChart = new Chart(ctx, {
                type: 'pie',
                data: {
                    labels: quadrantNames,
                    datasets: [{
                        data: quadrantCounts,
                        backgroundColor: quadrantColors,
                        borderWidth: 2,
                        borderColor: '#fff'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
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

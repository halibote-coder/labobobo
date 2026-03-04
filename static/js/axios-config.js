axios.interceptors.request.use(
    function(config) {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    function(error) {
        return Promise.reject(error);
    }
);

axios.interceptors.response.use(
    function(response) {
        return response;
    },
    function(error) {
        if (error.response && error.response.status === 401) {
            localStorage.removeItem('token');
            localStorage.removeItem('user');

            const isMobile = window.location.pathname.startsWith('/mobile');
            if (isMobile) {
                window.location.href = '/mobile/auth/signup';
            } else {
                window.location.href = '/auth/signup';
            }
        }
        return Promise.reject(error);
    }
);

(function() {
    const token = localStorage.getItem('token');
    const path = window.location.pathname;

    // Redirect to dashboard if logged in and trying to access auth pages
    if (token && (path === '/login' || path === '/register' || path === '/')) {
        window.location.href = '/dashboard';
    }

    // Redirect to login if not logged in and trying to access dashboard
    if (!token && path === '/dashboard') {
        window.location.href = '/login';
    }
})();

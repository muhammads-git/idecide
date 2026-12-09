
async function apiFetch(url, options = {}) {
    const request = new Request(url, {
        ...options,
        credentials: "include"
    });

    // Original request ki copy, retry ke liye.
    const retryRequest = request.clone();

    let response = await fetch(request);

    // Login, register aur refresh par automatic refresh nahi karna.
    const authRoutes = ["/login", "/register", "/refresh"];

    const requestURL = new URL(url, window.location.origin);
    const isAuthRoute = authRoutes.includes(requestURL.pathname);

    if (response.status !== 401 || isAuthRoute) {
        return response;
    }

    // Access token expired: refresh attempt.
    const refreshResponse = await fetch("/refresh", {
        method: "POST",
        credentials: "include"
    });

    if (!refreshResponse.ok) {
        window.location.href = "/login";
        return refreshResponse;
    }

    // Refresh successful: retry original request.
    response = await fetch(retryRequest);

    if (response.status === 401) {
        window.location.href = "/login";
    }

    return response;
}

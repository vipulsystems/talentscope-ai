//  src/api/axiosInstance.js

// src/api/axiosInstance.js

import axios from "axios";

// ✅ Use environment variable
const axiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000/api/v1",
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 10000, // 10 sec
});


// ===================== REQUEST INTERCEPTOR =====================

axiosInstance.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("access_token");

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);


// ===================== RESPONSE INTERCEPTOR =====================

axiosInstance.interceptors.response.use(
  (response) => response,

  (error) => {
    const status = error.response?.status;

    // 🔥 Handle auth errors globally
    if (status === 401) {
      localStorage.removeItem("access_token");
      window.location.href = "/"; // redirect to login
    }

    return Promise.reject(error);
  }
);


export default axiosInstance;
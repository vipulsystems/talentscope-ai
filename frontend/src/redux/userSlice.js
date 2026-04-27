// src/redux/userSlice.js

import { createSlice } from "@reduxjs/toolkit";

// ===================== SAFE PARSE =====================
const safeParse = (value) => {
  try {
    return JSON.parse(value);
  } catch {
    return null;
  }
};

// ===================== INITIAL STATE =====================
const storedUser = safeParse(localStorage.getItem("user"));
const storedToken = localStorage.getItem("access_token");

const initialState = {
  user: storedUser,
  access_token: storedToken || null,
  loading: true, // 🔥 start as true (auth resolving)
};

// ===================== SLICE =====================
const userSlice = createSlice({
  name: "user",
  initialState,

  reducers: {
    // 🔥 Used for both login + restore
    setUser: (state, action) => {
      const { user, access_token } = action.payload || {};

      state.user = user || null;
      state.access_token = access_token || null;
      state.loading = false;

      if (access_token) {
        localStorage.setItem("access_token", access_token);
      }

      if (user) {
        localStorage.setItem("user", JSON.stringify(user));
      }
    },

    // 🔥 Explicit hydration complete (optional but clean)
    finishLoading: (state) => {
      state.loading = false;
    },

    logout: (state) => {
      state.user = null;
      state.access_token = null;
      state.loading = false;

      localStorage.removeItem("access_token");
      localStorage.removeItem("user");
    },

    setLoading: (state, action) => {
      state.loading = action.payload;
    },
  },
});

// ===================== EXPORTS =====================
export const { setUser, logout, setLoading, finishLoading } = userSlice.actions;

export default userSlice.reducer;
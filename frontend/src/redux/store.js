// src/redux/store.js

import { configureStore } from "@reduxjs/toolkit";
import userReducer from "./userSlice";

export const store = configureStore({
  reducer: {
    user: userReducer,
  },

  // ✅ Enable DevTools only in development
  devTools: import.meta.env.MODE !== "production",

  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        // Ignore non-serializable fields (like FormData, files)
        ignoredActions: ["user/setUser"],
        ignoredPaths: ["user.access_token"],
      },
    }),
});
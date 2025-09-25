import { configureStore, createSlice } from '@reduxjs/toolkit';

// Auth slice
const authSlice = createSlice({
  name: 'auth',
  initialState: {
    isAuthenticated: false,
    user: null,
    loading: false,
    error: null
  },
  reducers: {
    setAuthenticated: (state, action) => {
      state.isAuthenticated = action.payload;
    },
    setUser: (state, action) => {
      state.user = action.payload;
    }
  }
});

// Documents slice
const documentsSlice = createSlice({
  name: 'documents',
  initialState: {
    documents: [],
    loading: false,
    error: null
  },
  reducers: {
    setDocuments: (state, action) => {
      state.documents = action.payload;
    }
  }
});

// Results slice
const resultsSlice = createSlice({
  name: 'results',
  initialState: {
    results: [],
    loading: false,
    error: null
  },
  reducers: {
    setResults: (state, action) => {
      state.results = action.payload;
    }
  }
});

// Export actions
export const { setAuthenticated, setUser } = authSlice.actions;
export const { setDocuments } = documentsSlice.actions;
export const { setResults } = resultsSlice.actions;

// Create the store
export const store = configureStore({
  reducer: {
    auth: authSlice.reducer,
    documents: documentsSlice.reducer,
    results: resultsSlice.reducer
  }
});
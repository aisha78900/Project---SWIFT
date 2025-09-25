import React, { useEffect, useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useDispatch } from 'react-redux';

// Mock SDK for Casdoor - in a real implementation, you would import the actual SDK
// import * as CasdoorSDK from 'casdoor-js-sdk';

interface CasdoorConfig {
  serverUrl: string;
  clientId: string;
  appName: string;
  organizationName: string;
  redirectPath: string;
}

interface CasdoorUser {
  id: string;
  name: string;
  displayName: string;
  email: string;
  phone: string;
  avatar: string;
  role: string;
  permissions: string[];
}

const CasdoorAuth: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const dispatch = useDispatch();
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Casdoor configuration - in a real app, this would come from environment variables
  const casdoorConfig: CasdoorConfig = {
    serverUrl: 'https://casdoor.example.org',
    clientId: 'swift-client-id',
    appName: 'swift-app',
    organizationName: 'swift-org',
    redirectPath: '/callback'
  };

  useEffect(() => {
    // Check if this is a callback from Casdoor
    if (location.pathname === casdoorConfig.redirectPath) {
      handleCallback();
    } else {
      // Check if user is already logged in
      const token = localStorage.getItem('casdoor_token');
      if (token) {
        fetchUserInfo(token);
      } else {
        setIsLoading(false);
      }
    }
  }, [location.pathname]);

  const handleCallback = async () => {
    try {
      setIsLoading(true);
      
      // In a real implementation, you would use the Casdoor SDK to handle the callback
      // const code = new URLSearchParams(location.search).get('code');
      // const token = await CasdoorSDK.getAuthToken(code);
      
      // For demo purposes, we'll simulate a successful login
      const mockToken = 'mock-jwt-token-' + Math.random().toString(36).substring(2);
      localStorage.setItem('casdoor_token', mockToken);
      
      // Fetch user info with the token
      await fetchUserInfo(mockToken);
      
      // Redirect to home page
      navigate('/');
    } catch (err) {
      console.error('Login error:', err);
      setError('Failed to authenticate with Casdoor. Please try again.');
      setIsLoading(false);
    }
  };

  const fetchUserInfo = async (token: string) => {
    try {
      // In a real implementation, you would use the Casdoor SDK to get user info
      // const userInfo = await CasdoorSDK.getUserInfo(token);
      
      // For demo purposes, we'll simulate a user
      const mockUser: CasdoorUser = {
        id: 'user-123',
        name: 'doctor_smith',
        displayName: 'Dr. John Smith',
        email: 'john.smith@hospital.org',
        phone: '+1234567890',
        avatar: 'https://i.pravatar.cc/150?u=doctor_smith',
        role: 'physician',
        permissions: ['read:all', 'write:clinical', 'export:reports']
      };
      
      // Dispatch user info to Redux store
      dispatch({
        type: 'auth/setUser',
        payload: mockUser
      });
      
      dispatch({
        type: 'auth/setAuthenticated',
        payload: true
      });
      
      setIsLoading(false);
    } catch (err) {
      console.error('Error fetching user info:', err);
      setError('Failed to fetch user information. Please try logging in again.');
      localStorage.removeItem('casdoor_token');
      setIsLoading(false);
    }
  };

  const login = () => {
    // In a real implementation, you would redirect to Casdoor login page
    // const url = CasdoorSDK.getSigninUrl();
    // window.location.href = url;
    
    // For demo purposes, we'll simulate the redirect and callback
    console.log('Redirecting to Casdoor login...');
    setTimeout(() => {
      navigate(casdoorConfig.redirectPath + '?code=mock-auth-code');
    }, 1000);
  };

  const logout = () => {
    // Clear local storage and Redux store
    localStorage.removeItem('casdoor_token');
    
    dispatch({
      type: 'auth/setUser',
      payload: null
    });
    
    dispatch({
      type: 'auth/setAuthenticated',
      payload: false
    });
    
    // In a real implementation, you might also want to redirect to Casdoor logout
    // window.location.href = CasdoorSDK.getSignoutUrl();
  };

  // This component doesn't render anything itself, but provides authentication functions
  return null;
};

// Export the component and authentication functions
export { CasdoorAuth };

// Custom hook for using authentication throughout the app
export const useAuth = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  
  const login = () => {
    // Redirect to Casdoor login page
    console.log('Redirecting to Casdoor login...');
    setTimeout(() => {
      navigate('/callback?code=mock-auth-code');
    }, 1000);
  };
  
  const logout = () => {
    // Clear local storage and Redux store
    localStorage.removeItem('casdoor_token');
    
    dispatch({
      type: 'auth/setUser',
      payload: null
    });
    
    dispatch({
      type: 'auth/setAuthenticated',
      payload: false
    });
    
    navigate('/');
  };
  
  return { login, logout };
};

export default CasdoorAuth;
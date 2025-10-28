const API_BASE_URL = 'http://localhost:8000/api/v1';

interface AdminData {
  id: string;
  email: string;
  is_active: boolean;
  created_at: string;
}

interface LoginResponse {
  access_token: string;
  token_type: string;
  first_access?: boolean;
  user_type?: 'admin' | 'client';
  admin?: AdminData;
  client?: any;
}

export const api = {
  baseURL: API_BASE_URL,
  
  async login(email: string, password: string): Promise<LoginResponse> {
    // ⚠️ O endpoint usa form-data, não JSON!
    const formData = new URLSearchParams();
    formData.append('grant_type', 'password');  // OAuth2 password flow
    formData.append('username', email);  // Note: 'username', não 'email'
    formData.append('password', password);
    
    const endpoint = `${API_BASE_URL}/auth/token`;
    
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      const error: any = new Error(errorData.detail || 'Login failed');
      error.status = response.status;
      error.data = errorData;
      throw error;
    }
    
    const data = await response.json();
    
    // Store token
    if (data.access_token) {
      this.setToken(data.access_token);
    }
    
    // Store first_access status
    if (data.first_access !== undefined) {
      this.setFirstAccess(data.first_access);
    }
    
    // Store user type (determined by backend)
    if (data.user_type) {
      localStorage.setItem('user_type', data.user_type);
    }
    
    return data;
  },
  
  // Store token in localStorage
  setToken(token: string) {
    localStorage.setItem('auth_token', token);
  },
  
  getToken(): string | null {
    return localStorage.getItem('auth_token');
  },
  
  clearToken() {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('admin_id');
    localStorage.removeItem('first_access');
    localStorage.removeItem('user_type');
  },
  
  setFirstAccess(firstAccess: boolean) {
    localStorage.setItem('first_access', String(firstAccess));
  },
  
  getFirstAccess(): boolean {
    const value = localStorage.getItem('first_access');
    return value === 'true';
  },

  // Store admin ID
  setAdminId(adminId: string) {
    localStorage.setItem('admin_id', adminId);
  },

  getAdminId(): string | null {
    return localStorage.getItem('admin_id');
  },

  // Update admin/client password on first access
  async changePassword(newPassword: string): Promise<AdminData> {
    const token = this.getToken();
    const userType = localStorage.getItem('user_type') || 'admin';
    
    if (!token) {
      throw new Error('Not authenticated');
    }

    const endpoint = userType === 'client'
      ? `${API_BASE_URL}/clients/change-password`
      : `${API_BASE_URL}/admins/change-password`;

    const response = await fetch(endpoint, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify({
        new_password: newPassword,
      }),
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      const error: any = new Error(errorData.detail || 'Failed to update password');
      error.status = response.status;
      error.data = errorData;
      throw error;
    }
    
    return await response.json();
  },

  // Get user type
  getUserType(): 'admin' | 'client' | null {
    const userType = localStorage.getItem('user_type');
    return (userType as 'admin' | 'client') || null;
  },

  // Forgot password - Client flow
  async forgotPassword(email: string): Promise<{ message: string }> {
    const response = await fetch(`${API_BASE_URL}/clients/forgot-password/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email }),
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      const error: any = new Error(errorData.detail || 'Failed to request password reset');
      error.status = response.status;
      error.data = errorData;
      throw error;
    }
    
    return await response.json();
  },

  // Verify reset code
  async verifyResetCode(code: string): Promise<{ valid: boolean; email?: string; error?: string }> {
    const response = await fetch(`${API_BASE_URL}/clients/verify-reset-code/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ code }),
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      const error: any = new Error(errorData.detail || 'Failed to verify code');
      error.status = response.status;
      error.data = errorData;
      throw error;
    }
    
    return await response.json();
  },

  // Reset password with code
  async resetPasswordCode(code: string, newPassword: string): Promise<any> {
    const response = await fetch(`${API_BASE_URL}/clients/reset-password-with-code/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        code,
        new_password: newPassword,
      }),
    });
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      const error: any = new Error(errorData.detail || 'Failed to reset password');
      error.status = response.status;
      error.data = errorData;
      throw error;
    }
    
    return await response.json();
  },

  // Store reset token (from URL or response)
  setResetToken(token: string) {
    sessionStorage.setItem('password_reset_token', token);
  },

  getResetToken(): string | null {
    return sessionStorage.getItem('password_reset_token');
  },

  clearResetToken() {
    sessionStorage.removeItem('password_reset_token');
  },
};


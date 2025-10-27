import React, { useState, useEffect } from 'react';
import {
  Box,
  Container,
  Paper,
  TextField,
  Button,
  Typography,
  Alert,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  CircularProgress,
  Divider,
  Link,
  Chip,
  InputAdornment,
  IconButton
} from '@mui/material';
import { Visibility, VisibilityOff, AccountBalance } from '@mui/icons-material';
import { useForm, Controller } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import * as yup from 'yup';
import { useNavigate, useSearchParams, useLocation } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { motion } from 'framer-motion';

import type { RootState, AppDispatch } from '../store/store';
import { login, clearError } from '../store/slices/authSlice';
import type { LoginCredentials } from '../types';

// Validation schema
const schema = yup.object().shape({
  email: yup
    .string()
    .email('Invalid email format')
    .required('Email is required'),
  password: yup
    .string()
    .min(6, 'Password must be at least 6 characters')
    .required('Password is required'),
  role: yup
    .string()
    .oneOf(['admin', 'business', 'individual'], 'Please select a role')
    .required('Role is required'),
});

const Login: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const dispatch = useDispatch<AppDispatch>();
  const { loading, error, user } = useSelector((state: RootState) => state.auth);
  
  const [searchParams] = useSearchParams();
  const [showPassword, setShowPassword] = useState(false);
  const [selectedRole, setSelectedRole] = useState<string>('');

  // Get the role from URL params (for direct admin access)
  const roleFromUrl = searchParams.get('role');

  const {
    control,
    handleSubmit,
    setValue,
    formState: { errors, isValid }
  } = useForm<LoginCredentials>({
    resolver: yupResolver(schema),
    mode: 'onChange',
    defaultValues: {
      email: '',
      password: '',
      role: roleFromUrl || ''
    }
  });

  // Set role from URL if present
  useEffect(() => {
    if (roleFromUrl) {
      setValue('role', roleFromUrl);
      setSelectedRole(roleFromUrl);
    }
  }, [roleFromUrl, setValue]);

  // Redirect if already logged in
  useEffect(() => {
    if (user) {
      const from = location.state?.from?.pathname || getDashboardPath(user.role);
      navigate(from, { replace: true });
    }
  }, [user, navigate, location]);

  const getDashboardPath = (role: string): string => {
    switch (role) {
      case 'admin':
        return '/admin';
      case 'business':
      case 'individual':
        return '/dashboard';
      default:
        return '/dashboard';
    }
  };

  const onSubmit = async (data: LoginCredentials) => {
    dispatch(clearError());
    
    try {
      const result = await dispatch(login(data)).unwrap();
      if (result) {
        const from = location.state?.from?.pathname || getDashboardPath(result.role);
        navigate(from, { replace: true });
      }
    } catch (error) {
      // Error is handled by the Redux slice
      console.error('Login failed:', error);
    }
  };

  const handleRoleChange = (role: string) => {
    setSelectedRole(role);
    setValue('role', role);
  };

  const getRoleInfo = (role: string) => {
    switch (role) {
      case 'admin':
        return {
          title: 'Admin Portal',
          description: 'Access administrative features and manage the platform',
          color: '#d32f2f',
          bgColor: '#ffebee'
        };
      case 'business':
        return {
          title: 'Business Portal',
          description: 'Manage business loans and corporate financing',
          color: '#1976d2',
          bgColor: '#e3f2fd'
        };
      case 'individual':
        return {
          title: 'Individual Portal',
          description: 'Personal loans and individual financing',
          color: '#388e3c',
          bgColor: '#e8f5e8'
        };
      default:
        return {
          title: 'Login',
          description: 'Please select your account type',
          color: '#1976d2',
          bgColor: '#f3f4f6'
        };
    }
  };

  const roleInfo = getRoleInfo(selectedRole);

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        py: 3
      }}
    >
      <Container maxWidth="sm">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <Paper
            elevation={10}
            sx={{
              p: 4,
              borderRadius: 3,
              backdropFilter: 'blur(10px)',
              bgcolor: 'rgba(255, 255, 255, 0.95)'
            }}
          >
            {/* Header */}
            <Box sx={{ textAlign: 'center', mb: 4 }}>
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.2, type: 'spring', stiffness: 200 }}
              >
                <AccountBalance
                  sx={{
                    fontSize: 48,
                    color: 'primary.main',
                    mb: 2
                  }}
                />
              </motion.div>
              <Typography variant="h4" component="h1" gutterBottom fontWeight="bold">
                {roleInfo.title}
              </Typography>
              <Typography variant="body1" color="text.secondary">
                {roleInfo.description}
              </Typography>
            </Box>

            {/* Role Selection */}
            <Box sx={{ mb: 3 }}>
              <Typography variant="subtitle1" gutterBottom fontWeight="medium">
                Account Type
              </Typography>
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                {['admin', 'business', 'individual'].map((role) => {
                  const info = getRoleInfo(role);
                  return (
                    <Chip
                      key={role}
                      label={role.charAt(0).toUpperCase() + role.slice(1)}
                      clickable
                      variant={selectedRole === role ? 'filled' : 'outlined'}
                      onClick={() => handleRoleChange(role)}
                      sx={{
                        minWidth: 100,
                        py: 2,
                        ...(selectedRole === role && {
                          bgcolor: info.color,
                          color: 'white',
                          '&:hover': {
                            bgcolor: info.color,
                            opacity: 0.9
                          }
                        })
                      }}
                    />
                  );
                })}
              </Box>
            </Box>

            {selectedRole && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                transition={{ duration: 0.3 }}
              >
                <Box
                  sx={{
                    p: 2,
                    mb: 3,
                    borderRadius: 2,
                    bgcolor: roleInfo.bgColor,
                    border: `1px solid ${roleInfo.color}20`
                  }}
                >
                  <Typography variant="body2" color="text.secondary">
                    You are logging in as <strong>{selectedRole}</strong>
                  </Typography>
                </Box>
              </motion.div>
            )}

            {/* Error Alert */}
            {error && (
              <Alert severity="error" sx={{ mb: 3 }}>
                {error}
              </Alert>
            )}

            {/* Login Form */}
            <Box component="form" onSubmit={handleSubmit(onSubmit)} noValidate>
              <Controller
                name="email"
                control={control}
                render={({ field }) => (
                  <TextField
                    {...field}
                    fullWidth
                    label="Email Address"
                    type="email"
                    error={!!errors.email}
                    helperText={errors.email?.message}
                    sx={{ mb: 2 }}
                    disabled={!selectedRole}
                  />
                )}
              />

              <Controller
                name="password"
                control={control}
                render={({ field }) => (
                  <TextField
                    {...field}
                    fullWidth
                    label="Password"
                    type={showPassword ? 'text' : 'password'}
                    error={!!errors.password}
                    helperText={errors.password?.message}
                    sx={{ mb: 3 }}
                    disabled={!selectedRole}
                    InputProps={{
                      endAdornment: (
                        <InputAdornment position="end">
                          <IconButton
                            onClick={() => setShowPassword(!showPassword)}
                            edge="end"
                          >
                            {showPassword ? <VisibilityOff /> : <Visibility />}
                          </IconButton>
                        </InputAdornment>
                      ),
                    }}
                  />
                )}
              />

              <Button
                type="submit"
                fullWidth
                variant="contained"
                size="large"
                disabled={!selectedRole || !isValid || loading}
                sx={{
                  mb: 3,
                  py: 1.5,
                  fontSize: '1.1rem',
                  fontWeight: 'bold',
                  bgcolor: selectedRole ? getRoleInfo(selectedRole).color : 'grey.400'
                }}
              >
                {loading ? (
                  <CircularProgress size={24} color="inherit" />
                ) : (
                  `Login as ${selectedRole?.charAt(0).toUpperCase() + selectedRole?.slice(1) || 'User'}`
                )}
              </Button>
            </Box>

            <Divider sx={{ my: 3 }} />

            {/* Footer Links */}
            <Box sx={{ textAlign: 'center' }}>
              <Typography variant="body2" color="text.secondary">
                Don't have an account?{' '}
                <Link
                  href="/register"
                  sx={{
                    color: 'primary.main',
                    textDecoration: 'none',
                    '&:hover': {
                      textDecoration: 'underline'
                    }
                  }}
                >
                  Sign up here
                </Link>
              </Typography>
              
              <Box sx={{ mt: 2 }}>
                <Link
                  href="/"
                  sx={{
                    color: 'text.secondary',
                    textDecoration: 'none',
                    '&:hover': {
                      color: 'primary.main'
                    }
                  }}
                >
                  ← Back to Home
                </Link>
              </Box>
            </Box>

            {/* Demo Credentials */}
            {process.env.NODE_ENV === 'development' && (
              <Box sx={{ mt: 3, p: 2, bgcolor: 'grey.100', borderRadius: 1 }}>
                <Typography variant="caption" display="block" gutterBottom>
                  <strong>Demo Credentials:</strong>
                </Typography>
                <Typography variant="caption" display="block">
                  Admin: admin@demo.com / admin123
                </Typography>
                <Typography variant="caption" display="block">
                  Business: business@demo.com / business123
                </Typography>
                <Typography variant="caption" display="block">
                  Individual: user@demo.com / user123
                </Typography>
              </Box>
            )}
          </Paper>
        </motion.div>
      </Container>
    </Box>
  );
};

export default Login;
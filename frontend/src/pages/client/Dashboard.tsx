import React, { useEffect, useState } from 'react';
import {
  Box,
  Container,
  Grid,
  Card,
  CardContent,
  CardActions,
  Typography,
  Button,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  IconButton,
  Avatar,
  Paper,
  Divider,
  Alert,
  CircularProgress,
  Fab,
  Dialog,
  DialogTitle,
  DialogContent
} from '@mui/material';
import {
  Add,
  AccountBalance,
  Payment,
  Description,
  CheckCircle,
  Warning,
  Schedule,
  AttachMoney,
  TrendingUp,
  Refresh
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { format } from 'date-fns';

import { useDispatch, useSelector } from 'react-redux';
import type { RootState, AppDispatch } from '../../store/store';
import { fetchLoans, fetchLoanProducts, fetchNotifications } from '../../store/slices/loansSlice';
import { fetchNotifications as fetchNotificationsAction } from '../../store/slices/notificationsSlice';
import type { Loan, LoanProduct, Notification } from '../../types';
import LoanApplicationForm from './LoanApplicationForm';
import DocumentUploadDialog from '../common/DocumentUploadDialog';

const ClientDashboard: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch<AppDispatch>();
  const { user } = useSelector((state: RootState) => state.auth);
  const { loans, loanProducts, loading } = useSelector((state: RootState) => state.loans);
  const { notifications } = useSelector((state: RootState) => state.notifications);
  
  const [loanApplicationOpen, setLoanApplicationOpen] = useState(false);
  const [documentUploadOpen, setDocumentUploadOpen] = useState(false);
  const [selectedLoanId, setSelectedLoanId] = useState<string | null>(null);

  useEffect(() => {
    // Fetch user's loans
    dispatch(fetchLoans({}));
    
    // Fetch loan products
    dispatch(fetchLoanProducts());
    
    // Fetch notifications
    dispatch(fetchNotificationsAction());
  }, [dispatch]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'approved':
      case 'active':
      case 'completed':
        return 'success';
      case 'pending':
        return 'warning';
      case 'rejected':
      case 'defaulted':
        return 'error';
      default:
        return 'default';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'approved':
      case 'completed':
        return <CheckCircle />;
      case 'pending':
        return <Schedule />;
      case 'rejected':
      case 'defaulted':
        return <Warning />;
      case 'active':
        return <TrendingUp />;
      default:
        return <AccountBalance />;
    }
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  const activeLoans = loans.filter(loan => ['approved', 'active', 'disbursed'].includes(loan.status));
  const pendingLoans = loans.filter(loan => loan.status === 'pending');
  const recentDocuments = notifications.filter(n => n.type === 'document').slice(0, 5);

  // Calculate summary stats
  const totalLoanAmount = activeLoans.reduce((sum, loan) => sum + loan.amount, 0);
  const upcomingPayments = loans
    .filter(loan => loan.status === 'active')
    .flatMap(loan => [])
    .slice(0, 5); // This would come from repayments API

  const summaryStats = [
    {
      title: 'Active Loans',
      value: activeLoans.length,
      icon: <AccountBalance />,
      color: '#1976d2',
      description: 'Loans currently being serviced'
    },
    {
      title: 'Total Amount',
      value: formatCurrency(totalLoanAmount),
      icon: <AttachMoney />,
      color: '#388e3c',
      description: 'Outstanding loan balance'
    },
    {
      title: 'Pending Applications',
      value: pendingLoans.length,
      icon: <Schedule />,
      color: '#f57c00',
      description: 'Awaiting approval'
    },
    {
      title: 'Documents',
      value: recentDocuments.length,
      icon: <Description />,
      color: '#7b1fa2',
      description: 'Recent uploads'
    }
  ];

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="60vh">
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      {/* Header */}
      <Box sx={{ mb: 4 }}>
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <Typography variant="h4" component="h1" gutterBottom>
            Welcome back, {user?.full_name || 'User'}!
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Here's an overview of your loan portfolio and recent activities.
          </Typography>
        </motion.div>
      </Box>

      {/* Summary Stats */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {summaryStats.map((stat, index) => (
          <Grid item xs={12} sm={6} md={3} key={index}>
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: index * 0.1 }}
            >
              <Card sx={{ height: '100%' }}>
                <CardContent>
                  <Box display="flex" alignItems="center" justifyContent="space-between">
                    <Box>
                      <Typography variant="h4" fontWeight="bold" color={stat.color}>
                        {stat.value}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        {stat.title}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        {stat.description}
                      </Typography>
                    </Box>
                    <Avatar sx={{ bgcolor: stat.color, width: 56, height: 56 }}>
                      {stat.icon}
                    </Avatar>
                  </Box>
                </CardContent>
              </Card>
            </motion.div>
          </Grid>
        ))}
      </Grid>

      <Grid container spacing={3}>
        {/* Active Loans */}
        <Grid item xs={12} md={8}>
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
          >
            <Card>
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                  <Typography variant="h6">Active Loans</Typography>
                  <Button
                    variant="outlined"
                    size="small"
                    onClick={() => navigate('/loans')}
                  >
                    View All
                  </Button>
                </Box>
                
                {activeLoans.length === 0 ? (
                  <Alert severity="info">
                    You don't have any active loans. 
                    <Button 
                      size="small" 
                      onClick={() => setLoanApplicationOpen(true)}
                      sx={{ ml: 1 }}
                    >
                      Apply for a loan
                    </Button>
                  </Alert>
                ) : (
                  <List>
                    {activeLoans.slice(0, 3).map((loan, index) => (
                      <React.Fragment key={loan.id}>
                        <ListItem>
                          <ListItemIcon>
                            {getStatusIcon(loan.status)}
                          </ListItemIcon>
                          <ListItemText
                            primary={
                              <Box display="flex" justifyContent="space-between" alignItems="center">
                                <Typography variant="subtitle1">
                                  {loan.loan_product?.name || 'Loan Application'}
                                </Typography>
                                <Chip 
                                  label={loan.status} 
                                  color={getStatusColor(loan.status) as any}
                                  size="small"
                                />
                              </Box>
                            }
                            secondary={
                              <Box>
                                <Typography variant="body2">
                                  Amount: {formatCurrency(loan.amount)} • 
                                  Term: {loan.term_months} months
                                </Typography>
                                <Typography variant="caption" color="text.secondary">
                                  Monthly Payment: {formatCurrency(loan.monthly_payment)} • 
                                  Due: {format(new Date(loan.due_date), 'MMM dd, yyyy')}
                                </Typography>
                              </Box>
                            }
                          />
                        </ListItem>
                        {index < activeLoans.slice(0, 3).length - 1 && <Divider />}
                      </React.Fragment>
                    ))}
                  </List>
                )}
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Recent Activities */}
        <Grid item xs={12} md={4}>
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
          >
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Recent Activities
                </Typography>
                
                {notifications.length === 0 ? (
                  <Typography variant="body2" color="text.secondary">
                    No recent activities
                  </Typography>
                ) : (
                  <List dense>
                    {notifications.slice(0, 5).map((notification) => (
                      <ListItem key={notification.id} sx={{ px: 0 }}>
                        <ListItemText
                          primary={notification.title}
                          secondary={format(new Date(notification.created_at), 'MMM dd, HH:mm')}
                          primaryTypographyProps={{ variant: 'body2' }}
                          secondaryTypographyProps={{ variant: 'caption' }}
                        />
                      </ListItem>
                    ))}
                  </List>
                )}
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Upcoming Payments */}
        {upcomingPayments.length > 0 && (
          <Grid item xs={12}>
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: 0.4 }}
            >
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Upcoming Payments
                  </Typography>
                  
                  <List>
                    {upcomingPayments.map((payment, index) => (
                      <React.Fragment key={payment.id}>
                        <ListItem>
                          <ListItemIcon>
                            <Payment color="primary" />
                          </ListItemIcon>
                          <ListItemText
                            primary={`Payment Due - ${formatCurrency(payment.amount)}`}
                            secondary={`Due Date: ${format(new Date(payment.due_date), 'MMM dd, yyyy')}`}
                          />
                          <Button variant="outlined" size="small">
                            Pay Now
                          </Button>
                        </ListItem>
                        {index < upcomingPayments.length - 1 && <Divider />}
                      </React.Fragment>
                    ))}
                  </List>
                </CardContent>
              </Card>
            </motion.div>
          </Grid>
        )}
      </Grid>

      {/* Floating Action Button */}
      <Fab
        color="primary"
        aria-label="apply for loan"
        sx={{ position: 'fixed', bottom: 16, right: 16 }}
        onClick={() => setLoanApplicationOpen(true)}
      >
        <Add />
      </Fab>

      {/* Loan Application Dialog */}
      <Dialog
        open={loanApplicationOpen}
        onClose={() => setLoanApplicationOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Apply for New Loan</DialogTitle>
        <DialogContent>
          <LoanApplicationForm
            loanProducts={loanProducts}
            onClose={() => setLoanApplicationOpen(false)}
            onSuccess={() => {
              setLoanApplicationOpen(false);
              dispatch(fetchLoans({}));
            }}
          />
        </DialogContent>
      </Dialog>

      {/* Document Upload Dialog */}
      <Dialog
        open={documentUploadOpen}
        onClose={() => setDocumentUploadOpen(false)}
        maxWidth="sm"
        fullWidth
      >
        <DialogTitle>Upload Document</DialogTitle>
        <DialogContent>
          <DocumentUploadDialog
            loanId={selectedLoanId}
            onClose={() => {
              setDocumentUploadOpen(false);
              setSelectedLoanId(null);
            }}
            onSuccess={() => {
              setDocumentUploadOpen(false);
              setSelectedLoanId(null);
            }}
          />
        </DialogContent>
      </Dialog>
    </Container>
  );
};

export default ClientDashboard;
import React, { useEffect, useState } from 'react';
import {
  Box,
  Container,
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  IconButton,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  Avatar,
  CircularProgress,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Alert,
  Fab,
  Menu,
  MenuItem,
  ListItemIcon,
  ListItemText
} from '@mui/material';
import {
  AccountBalance,
  People,
  AttachMoney,
  TrendingUp,
  Approval,
  Visibility,
  CheckCircle,
  Cancel,
  MoreVert,
  Refresh,
  Download,
  Add,
  FilterList
} from '@mui/icons-material';
import { motion } from 'framer-motion';
import { format } from 'date-fns';
import { useNavigate } from 'react-router-dom';

import { useDispatch, useSelector } from 'react-redux';
import type { RootState, AppDispatch } from '../../store/store';
import { 
  fetchLoans, 
  approveLoan, 
  rejectLoan,
  fetchLoanProducts 
} from '../../store/slices/loansSlice';
import { fetchNotifications } from '../../store/slices/notificationsSlice';
import type { Loan, LoanProduct } from '../../types';
import RejectReasonDialog from '../common/RejectReasonDialog';

const AdminDashboard: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch<AppDispatch>();
  const { loans, loanProducts, loading } = useSelector((state: RootState) => state.loans);
  const { user } = useSelector((state: RootState) => state.auth);
  
  const [stats, setStats] = useState({
    totalLoans: 0,
    pendingApprovals: 0,
    disbursedAmount: 0,
    activeLoans: 0,
    overdueAmount: 0
  });
  const [selectedLoan, setSelectedLoan] = useState<Loan | null>(null);
  const [actionMenuAnchor, setActionMenuAnchor] = useState<null | HTMLElement>(null);
  const [rejectDialogOpen, setRejectDialogOpen] = useState(false);
  const [viewLoanDialogOpen, setViewLoanDialogOpen] = useState(false);

  useEffect(() => {
    // Fetch data
    dispatch(fetchLoans({}));
    dispatch(fetchLoanProducts());
    dispatch(fetchNotifications());
  }, [dispatch]);

  // Calculate stats
  useEffect(() => {
    if (loans.length > 0) {
      const totalLoans = loans.length;
      const pendingApprovals = loans.filter(loan => loan.status === 'pending').length;
      const disbursedAmount = loans
        .filter(loan => ['disbursed', 'active', 'completed'].includes(loan.status))
        .reduce((sum, loan) => sum + loan.amount, 0);
      const activeLoans = loans.filter(loan => loan.status === 'active').length;
      const overdueAmount = loans
        .filter(loan => loan.status === 'overdue')
        .reduce((sum, loan) => sum + loan.amount, 0);

      setStats({
        totalLoans,
        pendingApprovals,
        disbursedAmount,
        activeLoans,
        overdueAmount
      });
    }
  }, [loans]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'approved':
      case 'active':
      case 'completed':
      case 'disbursed':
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

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  const handleApproveLoan = async (loan: Loan) => {
    try {
      await dispatch(approveLoan(loan.id)).unwrap();
      setActionMenuAnchor(null);
    } catch (error) {
      console.error('Approval failed:', error);
    }
  };

  const handleRejectLoan = async (loan: Loan, reason: string) => {
    try {
      await dispatch(rejectLoan({ id: loan.id, reason })).unwrap();
      setRejectDialogOpen(false);
      setSelectedLoan(null);
      setActionMenuAnchor(null);
    } catch (error) {
      console.error('Rejection failed:', error);
    }
  };

  const getLoanProductName = (productId: string) => {
    const product = loanProducts.find(p => p.id === productId);
    return product?.name || 'Unknown Product';
  };

  const dashboardStats = [
    {
      title: 'Total Loans',
      value: stats.totalLoans,
      icon: <AccountBalance />,
      color: '#1976d2',
      description: 'All loan applications'
    },
    {
      title: 'Pending Approvals',
      value: stats.pendingApprovals,
      icon: <Approval />,
      color: '#f57c00',
      description: 'Awaiting review'
    },
    {
      title: 'Disbursed Amount',
      value: formatCurrency(stats.disbursedAmount),
      icon: <AttachMoney />,
      color: '#388e3c',
      description: 'Total disbursed funds'
    },
    {
      title: 'Active Loans',
      value: stats.activeLoans,
      icon: <TrendingUp />,
      color: '#7b1fa2',
      description: 'Currently being serviced'
    }
  ];

  const pendingLoans = loans.filter(loan => loan.status === 'pending');
  const recentLoans = loans
    .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
    .slice(0, 10);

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
            Admin Dashboard
          </Typography>
          <Typography variant="body1" color="text.secondary">
            Welcome back, {user?.full_name}! Here's your loan management overview.
          </Typography>
        </motion.div>
      </Box>

      {/* Summary Stats */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        {dashboardStats.map((stat, index) => (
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
        {/* Pending Approvals */}
        <Grid item xs={12} lg={8}>
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
          >
            <Card>
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                  <Typography variant="h6">Pending Loan Approvals</Typography>
                  <Button
                    variant="outlined"
                    size="small"
                    onClick={() => navigate('/admin/loans?status=pending')}
                  >
                    View All
                  </Button>
                </Box>

                {pendingLoans.length === 0 ? (
                  <Alert severity="success">
                    No pending loan approvals at the moment.
                  </Alert>
                ) : (
                  <TableContainer component={Paper} variant="outlined">
                    <Table>
                      <TableHead>
                        <TableRow>
                          <TableCell>Loan ID</TableCell>
                          <TableCell>Product</TableCell>
                          <TableCell>Amount</TableCell>
                          <TableCell>Applicant</TableCell>
                          <TableCell>Applied Date</TableCell>
                          <TableCell>Actions</TableCell>
                        </TableRow>
                      </TableHead>
                      <TableBody>
                        {pendingLoans.slice(0, 5).map((loan) => (
                          <TableRow key={loan.id}>
                            <TableCell>
                              <Typography variant="body2" fontFamily="monospace">
                                {loan.id.slice(-8)}
                              </Typography>
                            </TableCell>
                            <TableCell>
                              <Typography variant="body2">
                                {getLoanProductName(loan.loan_product_id)}
                              </Typography>
                            </TableCell>
                            <TableCell>
                              <Typography variant="body2" fontWeight="medium">
                                {formatCurrency(loan.amount)}
                              </Typography>
                            </TableCell>
                            <TableCell>
                              <Typography variant="body2">
                                User #{loan.user_id.slice(-6)}
                              </Typography>
                            </TableCell>
                            <TableCell>
                              <Typography variant="body2">
                                {format(new Date(loan.created_at), 'MMM dd, yyyy')}
                              </Typography>
                            </TableCell>
                            <TableCell>
                              <IconButton
                                size="small"
                                onClick={(event) => {
                                  setSelectedLoan(loan);
                                  setActionMenuAnchor(event.currentTarget);
                                }}
                              >
                                <MoreVert />
                              </IconButton>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </TableContainer>
                )}
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Quick Actions */}
        <Grid item xs={12} lg={4}>
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
          >
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Quick Actions
                </Typography>
                
                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                  <Button
                    variant="outlined"
                    startIcon={<Approval />}
                    onClick={() => navigate('/admin/loans?status=pending')}
                    disabled={pendingLoans.length === 0}
                    fullWidth
                  >
                    Review Pending Loans ({pendingLoans.length})
                  </Button>
                  
                  <Button
                    variant="outlined"
                    startIcon={<People />}
                    onClick={() => navigate('/admin/users')}
                    fullWidth
                  >
                    Manage Users
                  </Button>
                  
                  <Button
                    variant="outlined"
                    startIcon={<AccountBalance />}
                    onClick={() => navigate('/admin/products')}
                    fullWidth
                  >
                    Loan Products
                  </Button>
                  
                  <Button
                    variant="outlined"
                    startIcon={<Download />}
                    onClick={() => navigate('/admin/reports')}
                    fullWidth
                  >
                    Generate Reports
                  </Button>
                </Box>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Recent Activity */}
        <Grid item xs={12}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.4 }}
          >
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Recent Loan Activity
                </Typography>
                
                <TableContainer component={Paper} variant="outlined">
                  <Table>
                    <TableHead>
                      <TableRow>
                        <TableCell>Loan ID</TableCell>
                        <TableCell>Product</TableCell>
                        <TableCell>Amount</TableCell>
                        <TableCell>Status</TableCell>
                        <TableCell>Applicant</TableCell>
                        <TableCell>Applied Date</TableCell>
                        <TableCell>Actions</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {recentLoans.map((loan) => (
                        <TableRow key={loan.id}>
                          <TableCell>
                            <Typography variant="body2" fontFamily="monospace">
                              {loan.id.slice(-8)}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {getLoanProductName(loan.loan_product_id)}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2" fontWeight="medium">
                              {formatCurrency(loan.amount)}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Chip 
                              label={loan.status} 
                              color={getStatusColor(loan.status) as any}
                              size="small"
                            />
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              User #{loan.user_id.slice(-6)}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <Typography variant="body2">
                              {format(new Date(loan.created_at), 'MMM dd, yyyy')}
                            </Typography>
                          </TableCell>
                          <TableCell>
                            <IconButton
                              size="small"
                              onClick={() => {
                                setSelectedLoan(loan);
                                setViewLoanDialogOpen(true);
                              }}
                            >
                              <Visibility />
                            </IconButton>
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>
      </Grid>

      {/* Action Menu */}
      <Menu
        anchorEl={actionMenuAnchor}
        open={Boolean(actionMenuAnchor)}
        onClose={() => setActionMenuAnchor(null)}
      >
        <MenuItem onClick={() => {
          if (selectedLoan) {
            setViewLoanDialogOpen(true);
            setActionMenuAnchor(null);
          }
        }}>
          <ListItemIcon>
            <Visibility fontSize="small" />
          </ListItemIcon>
          <ListItemText>View Details</ListItemText>
        </MenuItem>
        
        <MenuItem 
          onClick={() => {
            if (selectedLoan) {
              handleApproveLoan(selectedLoan);
            }
          }}
        >
          <ListItemIcon>
            <CheckCircle fontSize="small" />
          </ListItemIcon>
          <ListItemText>Approve</ListItemText>
        </MenuItem>
        
        <MenuItem onClick={() => {
          setRejectDialogOpen(true);
          setActionMenuAnchor(null);
        }}>
          <ListItemIcon>
            <Cancel fontSize="small" />
          </ListItemIcon>
          <ListItemText>Reject</ListItemText>
        </MenuItem>
      </Menu>

      {/* Reject Reason Dialog */}
      <RejectReasonDialog
        open={rejectDialogOpen}
        loan={selectedLoan}
        onClose={() => {
          setRejectDialogOpen(false);
          setSelectedLoan(null);
        }}
        onReject={handleRejectLoan}
      />

      {/* View Loan Dialog */}
      <Dialog
        open={viewLoanDialogOpen}
        onClose={() => {
          setViewLoanDialogOpen(false);
          setSelectedLoan(null);
        }}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>Loan Details</DialogTitle>
        <DialogContent>
          {selectedLoan && (
            <Box>
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="body2" color="text.secondary">Loan ID</Typography>
                  <Typography variant="body1" fontFamily="monospace">
                    {selectedLoan.id}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="body2" color="text.secondary">Status</Typography>
                  <Chip 
                    label={selectedLoan.status} 
                    color={getStatusColor(selectedLoan.status) as any}
                    size="small"
                  />
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="body2" color="text.secondary">Product</Typography>
                  <Typography variant="body1">
                    {getLoanProductName(selectedLoan.loan_product_id)}
                  </Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="body2" color="text.secondary">Amount</Typography>
                  <Typography variant="body1" fontWeight="medium">
                    {formatCurrency(selectedLoan.amount)}
                  </Typography>
                </Grid>
                <Grid item xs={12}>
                  <Typography variant="body2" color="text.secondary">Purpose</Typography>
                  <Typography variant="body1">
                    {selectedLoan.purpose}
                  </Typography>
                </Grid>
              </Grid>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => {
            setViewLoanDialogOpen(false);
            setSelectedLoan(null);
          }}>
            Close
          </Button>
          {selectedLoan?.status === 'pending' && (
            <>
              <Button 
                color="error" 
                onClick={() => {
                  setViewLoanDialogOpen(false);
                  setRejectDialogOpen(true);
                }}
              >
                Reject
              </Button>
              <Button 
                color="success" 
                variant="contained"
                onClick={() => handleApproveLoan(selectedLoan)}
              >
                Approve
              </Button>
            </>
          )}
        </DialogActions>
      </Dialog>
    </Container>
  );
};

export default AdminDashboard;
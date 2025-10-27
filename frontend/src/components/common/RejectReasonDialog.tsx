import React, { useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Typography,
  Box,
  Alert
} from '@mui/material';
import { motion } from 'framer-motion';
import type { Loan } from '../../types';

interface RejectReasonDialogProps {
  open: boolean;
  loan: Loan | null;
  onClose: () => void;
  onReject: (loan: Loan, reason: string) => void;
}

const RejectReasonDialog: React.FC<RejectReasonDialogProps> = ({
  open,
  loan,
  onClose,
  onReject
}) => {
  const [reason, setReason] = useState('');
  const [errors, setErrors] = useState<{ reason?: string }>({});

  const validateForm = () => {
    const newErrors: { reason?: string } = {};

    if (!reason.trim()) {
      newErrors.reason = 'Please provide a reason for rejection';
    } else if (reason.trim().length < 10) {
      newErrors.reason = 'Reason must be at least 10 characters long';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = () => {
    if (!loan) return;

    if (validateForm()) {
      onReject(loan, reason.trim());
    }
  };

  const handleClose = () => {
    setReason('');
    setErrors({});
    onClose();
  };

  const commonReasons = [
    'Insufficient income documentation',
    'Credit score below minimum requirements',
    'Missing required documents',
    'Incomplete application information',
    'Loan amount exceeds maximum limit',
    'High debt-to-income ratio',
    'Unstable employment history',
    'Ineligible collateral',
    'Other - see comments'
  ];

  return (
    <Dialog
      open={open}
      onClose={handleClose}
      maxWidth="sm"
      fullWidth
      PaperComponent={motion.div}
      PaperProps={{
        initial: { scale: 0.9, opacity: 0 },
        animate: { scale: 1, opacity: 1 },
        exit: { scale: 0.9, opacity: 0 },
        transition: { duration: 0.2 }
      }}
    >
      <DialogTitle>
        <Box>
          <Typography variant="h6" component="div">
            Reject Loan Application
          </Typography>
          {loan && (
            <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
              Loan ID: {loan.id.slice(-8)}
            </Typography>
          )}
        </Box>
      </DialogTitle>

      <DialogContent>
        <Box sx={{ mb: 2 }}>
          <Alert severity="warning">
            Please provide a clear and constructive reason for rejecting this loan application. 
            The applicant will be notified of this decision.
          </Alert>
        </Box>

        <TextField
          autoFocus
          fullWidth
          multiline
          rows={4}
          label="Rejection Reason"
          placeholder="Please provide a detailed explanation for the rejection..."
          value={reason}
          onChange={(e) => {
            setReason(e.target.value);
            if (errors.reason) {
              setErrors({ ...errors, reason: undefined });
            }
          }}
          error={!!errors.reason}
          helperText={errors.reason}
          sx={{ mb: 3 }}
        />

        <Typography variant="subtitle2" gutterBottom>
          Common reasons:
        </Typography>
        
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
          {commonReasons.map((commonReason) => (
            <Button
              key={commonReason}
              variant={reason === commonReason ? "contained" : "outlined"}
              size="small"
              onClick={() => setReason(commonReason)}
              sx={{ mb: 1 }}
            >
              {commonReason}
            </Button>
          ))}
        </Box>

        {reason.length > 0 && reason.length < 10 && (
          <Box sx={{ mt: 1 }}>
            <Typography variant="caption" color="error">
              Reason must be at least 10 characters ({10 - reason.length} more needed)
            </Typography>
          </Box>
        )}
      </DialogContent>

      <DialogActions>
        <Button onClick={handleClose}>
          Cancel
        </Button>
        <Button
          variant="contained"
          color="error"
          onClick={handleSubmit}
          disabled={!reason.trim() || reason.trim().length < 10}
        >
          Reject Loan
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default RejectReasonDialog;
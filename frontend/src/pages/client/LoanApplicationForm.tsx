import React, { useState, useEffect } from 'react';
import {
  Box,
  Stepper,
  Step,
  StepLabel,
  Button,
  Typography,
  TextField,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Grid,
  Card,
  CardContent,
  CardActions,
  Alert,
  CircularProgress,
  IconButton,
  Chip,
  StepButton,
  Paper
} from '@mui/material';
import {
  ArrowBack,
  ArrowForward,
  Check,
  AttachMoney,
  Business,
  Description,
  DocumentScanner
} from '@mui/icons-material';
import { useForm, Controller, FormProvider } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import * as yup from 'yup';
import { motion, AnimatePresence } from 'framer-motion';
import { useDropzone } from 'react-dropzone';

import { useDispatch, useSelector } from 'react-redux';
import type { RootState, AppDispatch } from '../../store/store';
import { createLoan, checkEligibility } from '../../store/slices/loansSlice';
import type { LoanProduct } from '../../types';

// Validation schemas for each step
const step1Schema = yup.object().shape({
  loanProductId: yup.string().required('Please select a loan product'),
  amount: yup.number().min(1, 'Amount must be greater than 0').required('Amount is required'),
  termMonths: yup.number().min(1, 'Term must be at least 1 month').required('Term is required'),
});

const step2Schema = yup.object().shape({
  purpose: yup.string().required('Please specify the loan purpose'),
  collateralType: yup.string().when('loanProductId', {
    is: (val: string) => {
      // You might want to check if the selected product requires collateral
      return true;
    },
    then: (schema) => schema.required('Collateral type is required'),
    otherwise: (schema) => schema
  }),
  collateralValue: yup.number().when('collateralType', {
    is: (val: string) => !!val,
    then: (schema) => schema.min(1, 'Collateral value must be greater than 0').required('Collateral value is required'),
    otherwise: (schema) => schema
  }),
});

const step3Schema = yup.object().shape({
  businessName: yup.string().when('isBusinessLoan', {
    is: true,
    then: (schema) => schema.required('Business name is required'),
    otherwise: (schema) => schema
  }),
  businessRegistrationNumber: yup.string().when('isBusinessLoan', {
    is: true,
    then: (schema) => schema.required('Business registration number is required'),
    otherwise: (schema) => schema
  }),
  annualRevenue: yup.number().when('isBusinessLoan', {
    is: true,
    then: (schema) => schema.min(0, 'Annual revenue must be positive').required('Annual revenue is required'),
    otherwise: (schema) => schema
  }),
  yearsInBusiness: yup.number().when('isBusinessLoan', {
    is: true,
    then: (schema) => schema.min(0, 'Years in business must be positive').required('Years in business is required'),
    otherwise: (schema) => schema
  }),
});

const step4Schema = yup.object().shape({
  hasAcceptedTerms: yup.boolean().oneOf([true], 'You must accept the terms and conditions'),
});

interface LoanApplicationFormProps {
  loanProducts: LoanProduct[];
  onClose: () => void;
  onSuccess: () => void;
}

interface FormData {
  loanProductId: string;
  amount: number;
  termMonths: number;
  purpose: string;
  collateralType?: string;
  collateralValue?: number;
  businessName?: string;
  businessRegistrationNumber?: string;
  annualRevenue?: number;
  yearsInBusiness?: number;
  isBusinessLoan: boolean;
  hasAcceptedTerms: boolean;
}

const LoanApplicationForm: React.FC<LoanApplicationFormProps> = ({
  loanProducts,
  onClose,
  onSuccess
}) => {
  const dispatch = useDispatch<AppDispatch>();
  const { loading, eligibilityResults } = useSelector((state: RootState) => state.loans);
  
  const [activeStep, setActiveStep] = useState(0);
  const [completed, setCompleted] = useState<{ [k: number]: boolean }>({});
  const [selectedProduct, setSelectedProduct] = useState<LoanProduct | null>(null);
  const [eligibilityChecked, setEligibilityChecked] = useState(false);

  const steps = [
    'Loan Details',
    'Purpose & Collateral',
    'Business Information',
    'Documents & Review'
  ];

  const methods = useForm<FormData>({
    resolver: yupResolver(step1Schema),
    mode: 'onChange',
    defaultValues: {
      loanProductId: '',
      amount: 0,
      termMonths: 0,
      purpose: '',
      isBusinessLoan: false,
      hasAcceptedTerms: false,
    }
  });

  const { control, watch, setValue, handleSubmit, trigger, formState: { errors, isValid } } = methods;
  const watchedValues = watch();

  // Update validation schema based on current step
  useEffect(() => {
    const getCurrentSchema = () => {
      switch (activeStep) {
        case 0: return step1Schema;
        case 1: return step2Schema;
        case 2: return step3Schema;
        case 3: return step4Schema;
        default: return step1Schema;
      }
    };
    
    methods.resolver = yupResolver(getCurrentSchema());
  }, [activeStep, methods]);

  // Update business loan flag when loan product changes
  useEffect(() => {
    if (watchedValues.loanProductId) {
      const product = loanProducts.find(p => p.id === watchedValues.loanProductId);
      if (product) {
        setSelectedProduct(product);
        setValue('isBusinessLoan', product.type === 'business');
      }
    }
  }, [watchedValues.loanProductId, loanProducts, setValue]);

  const handleNext = async () => {
    const currentStepFields = getCurrentStepFields(activeStep);
    const isStepValid = await trigger(currentStepFields);
    
    if (isStepValid) {
      const newCompleted = { ...completed };
      newCompleted[activeStep] = true;
      setCompleted(newCompleted);
      
      if (activeStep === 0 && !eligibilityChecked) {
        await checkEligibilityForStep1();
      } else if (activeStep === steps.length - 1) {
        await handleSubmit(onSubmit)();
      } else {
        setActiveStep(activeStep + 1);
      }
    }
  };

  const handleBack = () => {
    setActiveStep(activeStep - 1);
  };

  const handleStep = (step: number) => () => {
    setActiveStep(step);
  };

  const getCurrentStepFields = (step: number): (keyof FormData)[] => {
    switch (step) {
      case 0: return ['loanProductId', 'amount', 'termMonths'];
      case 1: return ['purpose', 'collateralType', 'collateralValue'];
      case 2: return ['businessName', 'businessRegistrationNumber', 'annualRevenue', 'yearsInBusiness'];
      case 3: return ['hasAcceptedTerms'];
      default: return [];
    }
  };

  const checkEligibilityForStep1 = async () => {
    if (watchedValues.loanProductId && watchedValues.amount > 0) {
      try {
        await dispatch(checkEligibility({
          productId: watchedValues.loanProductId,
          amount: watchedValues.amount
        })).unwrap();
        setEligibilityChecked(true);
      } catch (error) {
        console.error('Eligibility check failed:', error);
      }
    }
  };

  const onSubmit = async (data: FormData) => {
    try {
      await dispatch(createLoan({
        loan_product_id: data.loanProductId,
        amount: data.amount,
        term_months: data.termMonths,
        purpose: data.purpose,
        business_info: data.isBusinessLoan ? {
          business_name: data.businessName,
          registration_number: data.businessRegistrationNumber,
          annual_revenue: data.annualRevenue,
          years_in_business: data.yearsInBusiness,
        } : undefined,
        collateral_info: data.collateralType ? {
          type: data.collateralType,
          value: data.collateralValue,
        } : undefined,
      })).unwrap();
      
      onSuccess();
    } catch (error) {
      console.error('Loan application failed:', error);
    }
  };

  const renderStepContent = (step: number) => {
    switch (step) {
      case 0:
        return (
          <motion.div
            key="step0"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
          >
            <Grid container spacing={3}>
              <Grid item xs={12}>
                <Typography variant="h6" gutterBottom>
                  Select Loan Product
                </Typography>
              </Grid>
              
              <Grid item xs={12}>
                <FormControl fullWidth error={!!errors.loanProductId}>
                  <InputLabel>Loan Product</InputLabel>
                  <Controller
                    name="loanProductId"
                    control={control}
                    render={({ field }) => (
                      <Select {...field} label="Loan Product">
                        {loanProducts.map((product) => (
                          <MenuItem key={product.id} value={product.id}>
                            <Box>
                              <Typography variant="body1">{product.name}</Typography>
                              <Typography variant="caption" color="text.secondary">
                                {product.description}
                              </Typography>
                            </Box>
                          </MenuItem>
                        ))}
                      </Select>
                    )}
                  />
                </FormControl>
                {errors.loanProductId && (
                  <Typography variant="caption" color="error" sx={{ mt: 0.5, display: 'block' }}>
                    {errors.loanProductId.message}
                  </Typography>
                )}
              </Grid>

              {selectedProduct && (
                <Grid item xs={12}>
                  <Card>
                    <CardContent>
                      <Typography variant="h6" gutterBottom>{selectedProduct.name}</Typography>
                      <Typography variant="body2" color="text.secondary" paragraph>
                        {selectedProduct.description}
                      </Typography>
                      <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap', mb: 2 }}>
                        <Chip label={`Amount: $${selectedProduct.min_amount.toLocaleString()} - $${selectedProduct.max_amount.toLocaleString()}`} />
                        <Chip label={`Term: ${selectedProduct.min_term_months}-${selectedProduct.max_term_months} months`} />
                        <Chip label={`Rate: ${selectedProduct.interest_rate_min}% - ${selectedProduct.interest_rate_max}%`} />
                      </Box>
                    </CardContent>
                  </Card>
                </Grid>
              )}

              <Grid item xs={12} sm={6}>
                <Controller
                  name="amount"
                  control={control}
                  render={({ field }) => (
                    <TextField
                      {...field}
                      fullWidth
                      label="Loan Amount"
                      type="number"
                      InputProps={{
                        startAdornment: <AttachMoney sx={{ mr: 1 }} />,
                      }}
                      error={!!errors.amount}
                      helperText={errors.amount?.message}
                      disabled={!selectedProduct}
                      inputProps={{ min: selectedProduct?.min_amount, max: selectedProduct?.max_amount }}
                    />
                  )}
                />
              </Grid>

              <Grid item xs={12} sm={6}>
                <Controller
                  name="termMonths"
                  control={control}
                  render={({ field }) => (
                    <TextField
                      {...field}
                      fullWidth
                      label="Loan Term (Months)"
                      type="number"
                      select={false}
                      error={!!errors.termMonths}
                      helperText={errors.termMonths?.message}
                      disabled={!selectedProduct}
                      inputProps={{ min: selectedProduct?.min_term_months, max: selectedProduct?.max_term_months }}
                    />
                  )}
                />
              </Grid>

              {eligibilityResults[watchedValues.loanProductId] && (
                <Grid item xs={12}>
                  <Alert 
                    severity={eligibilityResults[watchedValues.loanProductId].eligible ? 'success' : 'error'}
                  >
                    {eligibilityResults[watchedValues.loanProductId].message}
                  </Alert>
                </Grid>
              )}
            </Grid>
          </motion.div>
        );

      case 1:
        return (
          <motion.div
            key="step1"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
          >
            <Grid container spacing={3}>
              <Grid item xs={12}>
                <Typography variant="h6" gutterBottom>
                  Loan Purpose & Collateral
                </Typography>
              </Grid>

              <Grid item xs={12}>
                <Controller
                  name="purpose"
                  control={control}
                  render={({ field }) => (
                    <TextField
                      {...field}
                      fullWidth
                      label="Loan Purpose"
                      multiline
                      rows={3}
                      error={!!errors.purpose}
                      helperText={errors.purpose?.message}
                      placeholder="Describe the purpose of this loan..."
                    />
                  )}
                />
              </Grid>

              {selectedProduct?.type === 'business' && (
                <Grid item xs={12} sm={6}>
                  <Controller
                    name="collateralType"
                    control={control}
                    render={({ field }) => (
                      <TextField
                        {...field}
                        fullWidth
                        label="Collateral Type"
                        error={!!errors.collateralType}
                        helperText={errors.collateralType?.message}
                        placeholder="e.g., Equipment, Real Estate, Inventory"
                      />
                    )}
                  />
                </Grid>
              )}

              {selectedProduct?.type === 'business' && (
                <Grid item xs={12} sm={6}>
                  <Controller
                    name="collateralValue"
                    control={control}
                    render={({ field }) => (
                      <TextField
                        {...field}
                        fullWidth
                        label="Collateral Value"
                        type="number"
                        InputProps={{
                          startAdornment: <AttachMoney sx={{ mr: 1 }} />,
                        }}
                        error={!!errors.collateralValue}
                        helperText={errors.collateralValue?.message}
                      />
                    )}
                  />
                </Grid>
              )}
            </Grid>
          </motion.div>
        );

      case 2:
        return (
          <motion.div
            key="step2"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
          >
            {watchedValues.isBusinessLoan ? (
              <Grid container spacing={3}>
                <Grid item xs={12}>
                  <Typography variant="h6" gutterBottom>
                    Business Information
                  </Typography>
                </Grid>

                <Grid item xs={12} sm={6}>
                  <Controller
                    name="businessName"
                    control={control}
                    render={({ field }) => (
                      <TextField
                        {...field}
                        fullWidth
                        label="Business Name"
                        error={!!errors.businessName}
                        helperText={errors.businessName?.message}
                        InputProps={{
                          startAdornment: <Business sx={{ mr: 1 }} />,
                        }}
                      />
                    )}
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <Controller
                    name="businessRegistrationNumber"
                    control={control}
                    render={({ field }) => (
                      <TextField
                        {...field}
                        fullWidth
                        label="Registration Number"
                        error={!!errors.businessRegistrationNumber}
                        helperText={errors.businessRegistrationNumber?.message}
                      />
                    )}
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <Controller
                    name="annualRevenue"
                    control={control}
                    render={({ field }) => (
                      <TextField
                        {...field}
                        fullWidth
                        label="Annual Revenue"
                        type="number"
                        InputProps={{
                          startAdornment: <AttachMoney sx={{ mr: 1 }} />,
                        }}
                        error={!!errors.annualRevenue}
                        helperText={errors.annualRevenue?.message}
                      />
                    )}
                  />
                </Grid>

                <Grid item xs={12} sm={6}>
                  <Controller
                    name="yearsInBusiness"
                    control={control}
                    render={({ field }) => (
                      <TextField
                        {...field}
                        fullWidth
                        label="Years in Business"
                        type="number"
                        error={!!errors.yearsInBusiness}
                        helperText={errors.yearsInBusiness?.message}
                      />
                    )}
                  />
                </Grid>
              </Grid>
            ) : (
              <Alert severity="info">
                This loan does not require business information.
              </Alert>
            )}
          </motion.div>
        );

      case 3:
        return (
          <motion.div
            key="step3"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.3 }}
          >
            <Box>
              <Typography variant="h6" gutterBottom>
                Review & Submit
              </Typography>
              
              <Card sx={{ mb: 3 }}>
                <CardContent>
                  <Typography variant="subtitle1" gutterBottom>
                    Application Summary
                  </Typography>
                  <Box sx={{ mt: 2 }}>
                    <Typography variant="body2">
                      <strong>Loan Product:</strong> {selectedProduct?.name}
                    </Typography>
                    <Typography variant="body2">
                      <strong>Amount:</strong> ${watchedValues.amount?.toLocaleString()}
                    </Typography>
                    <Typography variant="body2">
                      <strong>Term:</strong> {watchedValues.termMonths} months
                    </Typography>
                    <Typography variant="body2">
                      <strong>Purpose:</strong> {watchedValues.purpose}
                    </Typography>
                    {watchedValues.isBusinessLoan && (
                      <>
                        <Typography variant="body2">
                          <strong>Business:</strong> {watchedValues.businessName}
                        </Typography>
                        <Typography variant="body2">
                          <strong>Annual Revenue:</strong> ${watchedValues.annualRevenue?.toLocaleString()}
                        </Typography>
                      </>
                    )}
                  </Box>
                </CardContent>
              </Card>

              <Controller
                name="hasAcceptedTerms"
                control={control}
                render={({ field }) => (
                  <Box sx={{ display: 'flex', alignItems: 'flex-start', gap: 1 }}>
                    <input
                      type="checkbox"
                      {...field}
                      checked={field.value}
                      style={{ marginTop: 4 }}
                    />
                    <Typography variant="body2">
                      I accept the{' '}
                      <Button variant="text" size="small">
                        Terms and Conditions
                      </Button>{' '}
                      and{' '}
                      <Button variant="text" size="small">
                        Privacy Policy
                      </Button>
                    </Typography>
                  </Box>
                )}
              />
              {errors.hasAcceptedTerms && (
                <Typography variant="caption" color="error" sx={{ mt: 0.5, display: 'block' }}>
                  {errors.hasAcceptedTerms.message}
                </Typography>
              )}
            </Box>
          </motion.div>
        );

      default:
        return null;
    }
  };

  return (
    <FormProvider {...methods}>
      <Box sx={{ mt: 3 }}>
        <Stepper activeStep={activeStep} sx={{ mb: 4 }}>
          {steps.map((label, index) => {
            const labelProps: any = {};
            if (completed[index]) {
              labelProps.optional = <Typography variant="caption">Completed</Typography>;
              labelProps.error = false;
            }
            
            return (
              <Step key={label} completed={completed[index]}>
                <StepButton
                  onClick={handleStep(index)}
                  disabled={index > 0 && !completed[index - 1]}
                >
                  <StepLabel {...labelProps}>{label}</StepLabel>
                </StepButton>
              </Step>
            );
          })}
        </Stepper>

        <AnimatePresence mode="wait">
          <form onSubmit={handleSubmit(onSubmit)}>
            {renderStepContent(activeStep)}
            
            <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 4 }}>
              <Button
                disabled={activeStep === 0 || loading}
                onClick={handleBack}
                startIcon={<ArrowBack />}
              >
                Back
              </Button>
              
              <Box sx={{ display: 'flex', gap: 2 }}>
                <Button onClick={onClose}>
                  Cancel
                </Button>
                <Button
                  variant="contained"
                  onClick={handleNext}
                  disabled={loading}
                  endIcon={activeStep === steps.length - 1 ? null : <ArrowForward />}
                >
                  {loading ? (
                    <CircularProgress size={20} />
                  ) : activeStep === steps.length - 1 ? (
                    'Submit Application'
                  ) : (
                    'Next'
                  )}
                </Button>
              </Box>
            </Box>
          </form>
        </AnimatePresence>
      </Box>
    </FormProvider>
  );
};

export default LoanApplicationForm;
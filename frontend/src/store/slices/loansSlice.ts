import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';
import { loansApi, loanProductsApi } from '../../services/api';
import type { Loan, LoanProduct, ApiResponse, PaginatedResponse } from '../../types';

// Async thunks
export const fetchLoans = createAsyncThunk(
  'loans/fetchLoans',
  async (params?: { status?: string; page?: number; limit?: number }, { rejectWithValue }) => {
    try {
      const response = await loansApi.getLoans(params);
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

export const fetchLoan = createAsyncThunk(
  'loans/fetchLoan',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await loansApi.getLoan(id);
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

export const createLoan = createAsyncThunk(
  'loans/createLoan',
  async (loanData: Partial<Loan>, { rejectWithValue }) => {
    try {
      const response = await loansApi.createLoan(loanData);
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

export const updateLoan = createAsyncThunk(
  'loans/updateLoan',
  async ({ id, loanData }: { id: string; loanData: Partial<Loan> }, { rejectWithValue }) => {
    try {
      const response = await loansApi.updateLoan(id, loanData);
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

export const deleteLoan = createAsyncThunk(
  'loans/deleteLoan',
  async (id: string, { rejectWithValue }) => {
    try {
      await loansApi.deleteLoan(id);
      return id;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

export const approveLoan = createAsyncThunk(
  'loans/approveLoan',
  async (id: string, { rejectWithValue }) => {
    try {
      const response = await loansApi.approveLoan(id);
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

export const rejectLoan = createAsyncThunk(
  'loans/rejectLoan',
  async ({ id, reason }: { id: string; reason: string }, { rejectWithValue }) => {
    try {
      const response = await loansApi.rejectLoan(id, reason);
      return response.data;
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

export const fetchLoanProducts = createAsyncThunk(
  'loans/fetchLoanProducts',
  async (_, { rejectWithValue }) => {
    try {
      const response = await loanProductsApi.getLoanProducts();
      return response.data || [];
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

export const checkEligibility = createAsyncThunk(
  'loans/checkEligibility',
  async ({ productId, amount }: { productId: string; amount: number }, { rejectWithValue }) => {
    try {
      const response = await loanProductsApi.checkEligibility(productId, amount);
      return { productId, result: response.data };
    } catch (error: any) {
      return rejectWithValue(error.response?.data || error.message);
    }
  }
);

interface LoansState {
  loans: Loan[];
  loanProducts: LoanProduct[];
  selectedLoan: Loan | null;
  loading: boolean;
  error: string | null;
  total: number;
  page: number;
  pages: number;
  eligibilityResults: Record<string, { eligible: boolean; message: string }>;
}

const initialState: LoansState = {
  loans: [],
  loanProducts: [],
  selectedLoan: null,
  loading: false,
  error: null,
  total: 0,
  page: 1,
  pages: 1,
  eligibilityResults: {},
};

const loansSlice = createSlice({
  name: 'loans',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setSelectedLoan: (state, action: PayloadAction<Loan | null>) => {
      state.selectedLoan = action.payload;
    },
    clearLoans: (state) => {
      state.loans = [];
      state.selectedLoan = null;
    },
    updateLoanInList: (state, action: PayloadAction<Loan>) => {
      const index = state.loans.findIndex(loan => loan.id === action.payload.id);
      if (index !== -1) {
        state.loans[index] = action.payload;
      }
    },
    addLoanToList: (state, action: PayloadAction<Loan>) => {
      state.loans.unshift(action.payload);
      state.total += 1;
    },
    removeLoanFromList: (state, action: PayloadAction<string>) => {
      state.loans = state.loans.filter(loan => loan.id !== action.payload);
      state.total -= 1;
    },
  },
  extraReducers: (builder) => {
    // Fetch loans
    builder
      .addCase(fetchLoans.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchLoans.fulfilled, (state, action) => {
        state.loading = false;
        state.loans = action.payload?.items || [];
        state.total = action.payload?.total || 0;
        state.page = action.payload?.page || 1;
        state.pages = action.payload?.pages || 1;
      })
      .addCase(fetchLoans.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // Fetch single loan
    builder
      .addCase(fetchLoan.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchLoan.fulfilled, (state, action) => {
        state.loading = false;
        state.selectedLoan = action.payload;
      })
      .addCase(fetchLoan.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // Create loan
    builder
      .addCase(createLoan.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createLoan.fulfilled, (state, action) => {
        state.loading = false;
        state.loans.unshift(action.payload);
        state.selectedLoan = action.payload;
        state.total += 1;
      })
      .addCase(createLoan.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // Update loan
    builder
      .addCase(updateLoan.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateLoan.fulfilled, (state, action) => {
        state.loading = false;
        const index = state.loans.findIndex(loan => loan.id === action.payload.id);
        if (index !== -1) {
          state.loans[index] = action.payload;
        }
        if (state.selectedLoan?.id === action.payload.id) {
          state.selectedLoan = action.payload;
        }
      })
      .addCase(updateLoan.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // Delete loan
    builder
      .addCase(deleteLoan.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(deleteLoan.fulfilled, (state, action) => {
        state.loading = false;
        state.loans = state.loans.filter(loan => loan.id !== action.payload);
        state.total -= 1;
        if (state.selectedLoan?.id === action.payload) {
          state.selectedLoan = null;
        }
      })
      .addCase(deleteLoan.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // Approve loan
    builder
      .addCase(approveLoan.fulfilled, (state, action) => {
        const index = state.loans.findIndex(loan => loan.id === action.payload.id);
        if (index !== -1) {
          state.loans[index] = action.payload;
        }
        if (state.selectedLoan?.id === action.payload.id) {
          state.selectedLoan = action.payload;
        }
      })
      .addCase(approveLoan.rejected, (state, action) => {
        state.error = action.payload as string;
      });

    // Reject loan
    builder
      .addCase(rejectLoan.fulfilled, (state, action) => {
        const index = state.loans.findIndex(loan => loan.id === action.payload.id);
        if (index !== -1) {
          state.loans[index] = action.payload;
        }
        if (state.selectedLoan?.id === action.payload.id) {
          state.selectedLoan = action.payload;
        }
      })
      .addCase(rejectLoan.rejected, (state, action) => {
        state.error = action.payload as string;
      });

    // Fetch loan products
    builder
      .addCase(fetchLoanProducts.fulfilled, (state, action) => {
        state.loanProducts = action.payload;
      })
      .addCase(fetchLoanProducts.rejected, (state, action) => {
        state.error = action.payload as string;
      });

    // Check eligibility
    builder
      .addCase(checkEligibility.fulfilled, (state, action) => {
        const { productId, result } = action.payload;
        state.eligibilityResults[productId] = result;
      });
  },
});

export const {
  clearError,
  setSelectedLoan,
  clearLoans,
  updateLoanInList,
  addLoanToList,
  removeLoanFromList,
} = loansSlice.actions;

export default loansSlice.reducer;
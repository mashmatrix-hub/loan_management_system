import React, { useState } from 'react';
import {
  Box,
  Typography,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Alert,
  LinearProgress,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  IconButton,
  Chip
} from '@mui/material';
import {
  CloudUpload,
  InsertDriveFile,
  Delete,
  CheckCircle,
  Error,
  Description
} from '@mui/icons-material';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';

import { useDispatch } from 'react-redux';
import type { AppDispatch } from '../../store/store';
import { documentsApi } from '../../services/api';

interface DocumentUploadDialogProps {
  loanId?: string | null;
  onClose: () => void;
  onSuccess: () => void;
}

interface UploadedFile {
  file: File;
  progress: number;
  status: 'uploading' | 'success' | 'error';
  error?: string;
  documentId?: string;
}

const DocumentUploadDialog: React.FC<DocumentUploadDialogProps> = ({
  loanId,
  onClose,
  onSuccess
}) => {
  const dispatch = useDispatch<AppDispatch>();
  const [selectedType, setSelectedType] = useState('');
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);

  const documentTypes = [
    { value: 'identity', label: 'Identity Document (ID, Passport)' },
    { value: 'income', label: 'Income Proof (Pay stubs, Tax returns)' },
    { value: 'business', label: 'Business Documents' },
    { value: 'collateral', label: 'Collateral Documents' },
    { value: 'other', label: 'Other Documents' }
  ];

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg'],
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    onDrop: (acceptedFiles) => {
      handleFileUpload(acceptedFiles);
    }
  });

  const handleFileUpload = async (files: File[]) => {
    if (!selectedType) {
      alert('Please select a document type first');
      return;
    }

    const newFiles: UploadedFile[] = files.map(file => ({
      file,
      progress: 0,
      status: 'uploading'
    }));

    setUploadedFiles(prev => [...prev, ...newFiles]);

    // Upload each file
    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      const index = uploadedFiles.length + i;

      try {
        await uploadFile(file, selectedType, (progress) => {
          setUploadedFiles(prev => prev.map((f, idx) => 
            idx === index ? { ...f, progress } : f
          ));
        });
        
        setUploadedFiles(prev => prev.map((f, idx) => 
          idx === index ? { ...f, status: 'success', progress: 100 } : f
        ));
      } catch (error) {
        setUploadedFiles(prev => prev.map((f, idx) => 
          idx === index ? { ...f, status: 'error', error: 'Upload failed' } : f
        ));
      }
    }
  };

  const uploadFile = async (
    file: File, 
    type: string, 
    onProgress: (progress: number) => void
  ) => {
    return new Promise<void>((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      
      xhr.upload.addEventListener('progress', (e) => {
        if (e.lengthComputable) {
          const progress = Math.round((e.loaded / e.total) * 100);
          onProgress(progress);
        }
      });

      xhr.addEventListener('load', () => {
        if (xhr.status === 200) {
          resolve();
        } else {
          reject(new Error(`Upload failed with status ${xhr.status}`));
        }
      });

      xhr.addEventListener('error', () => {
        reject(new Error('Upload failed'));
      });

      // Create form data
      const formData = new FormData();
      formData.append('file', file);
      formData.append('type', type);
      if (loanId) formData.append('loan_id', loanId);

      // Use the documentsApi upload method
      documentsApi.uploadDocument(file, type, loanId || undefined)
        .then(() => resolve())
        .catch(reject);
    });
  };

  const removeFile = (index: number) => {
    setUploadedFiles(prev => prev.filter((_, i) => i !== index));
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'success':
        return <CheckCircle color="success" />;
      case 'error':
        return <Error color="error" />;
      default:
        return <InsertDriveFile />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success':
        return 'success';
      case 'error':
        return 'error';
      default:
        return 'info';
    }
  };

  const allFilesUploaded = uploadedFiles.length > 0 && 
    uploadedFiles.every(f => f.status === 'success' || f.status === 'error');

  return (
    <Box sx={{ p: 2 }}>
      <Typography variant="h6" gutterBottom>
        Upload Documents
      </Typography>

      {!selectedType && (
        <Alert severity="info" sx={{ mb: 3 }}>
          Please select a document type before uploading files.
        </Alert>
      )}

      <FormControl fullWidth sx={{ mb: 3 }}>
        <InputLabel>Document Type</InputLabel>
        <Select
          value={selectedType}
          onChange={(e) => setSelectedType(e.target.value)}
          label="Document Type"
        >
          {documentTypes.map((type) => (
            <MenuItem key={type.value} value={type.value}>
              {type.label}
            </MenuItem>
          ))}
        </Select>
      </FormControl>

      {/* Upload Area */}
      <Box
        {...getRootProps()}
        sx={{
          border: '2px dashed',
          borderColor: isDragActive ? 'primary.main' : 'grey.300',
          borderRadius: 2,
          p: 4,
          textAlign: 'center',
          cursor: 'pointer',
          bgcolor: isDragActive ? 'action.hover' : 'transparent',
          transition: 'all 0.2s',
          mb: 3,
          '&:hover': {
            borderColor: 'primary.main',
            bgcolor: 'action.hover'
          }
        }}
      >
        <input {...getInputProps()} />
        <CloudUpload sx={{ fontSize: 48, color: 'primary.main', mb: 2 }} />
        <Typography variant="h6" gutterBottom>
          {isDragActive ? 'Drop files here' : 'Drag & drop files here'}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          or click to browse
        </Typography>
        <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
          Supported formats: PDF, DOC, DOCX, JPG, PNG (Max 10MB per file)
        </Typography>
      </Box>

      {/* Uploaded Files List */}
      {uploadedFiles.length > 0 && (
        <Box sx={{ mb: 3 }}>
          <Typography variant="subtitle1" gutterBottom>
            Uploaded Files
          </Typography>
          
          <List>
            <AnimatePresence>
              {uploadedFiles.map((uploadedFile, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.3 }}
                >
                  <ListItem
                    sx={{
                      border: '1px solid',
                      borderColor: 'divider',
                      borderRadius: 1,
                      mb: 1,
                      bgcolor: 'background.paper'
                    }}
                  >
                    <ListItemIcon>
                      {getStatusIcon(uploadedFile.status)}
                    </ListItemIcon>
                    
                    <ListItemText
                      primary={
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Typography variant="body2" noWrap>
                            {uploadedFile.file.name}
                          </Typography>
                          <Chip 
                            size="small" 
                            label={documentTypes.find(t => t.value === selectedType)?.label}
                            color="primary"
                            variant="outlined"
                          />
                        </Box>
                      }
                      secondary={
                        <Box sx={{ mt: 1 }}>
                          <Typography variant="caption" color="text.secondary">
                            {(uploadedFile.file.size / (1024 * 1024)).toFixed(2)} MB
                          </Typography>
                          
                          {uploadedFile.status === 'uploading' && (
                            <LinearProgress 
                              variant="determinate" 
                              value={uploadedFile.progress} 
                              sx={{ mt: 1 }}
                            />
                          )}
                          
                          {uploadedFile.status === 'error' && uploadedFile.error && (
                            <Typography variant="caption" color="error" sx={{ mt: 1 }}>
                              {uploadedFile.error}
                            </Typography>
                          )}
                          
                          {uploadedFile.status === 'success' && (
                            <Typography variant="caption" color="success.main" sx={{ mt: 1 }}>
                              Upload successful
                            </Typography>
                          )}
                        </Box>
                      }
                    />
                    
                    {uploadedFile.status !== 'uploading' && (
                      <IconButton
                        edge="end"
                        onClick={() => removeFile(index)}
                        size="small"
                      >
                        <Delete />
                      </IconButton>
                    )}
                  </ListItem>
                </motion.div>
              ))}
            </AnimatePresence>
          </List>
        </Box>
      )}

      {/* Action Buttons */}
      <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2 }}>
        <Button onClick={onClose}>
          Cancel
        </Button>
        <Button
          variant="contained"
          onClick={() => {
            if (allFilesUploaded) {
              onSuccess();
            }
          }}
          disabled={!allFilesUploaded}
          startIcon={<Description />}
        >
          Done
        </Button>
      </Box>
    </Box>
  );
};

export default DocumentUploadDialog;
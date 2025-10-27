import React from 'react';
import {
  Box,
  Container,
  Typography,
  Button,
  Grid,
  Card,
  CardContent,
  CardActions,
  Chip,
  Avatar,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
} from '@mui/material';
import {
  AccountBalance,
  Business,
  Home,
  DirectionsCar,
  CreditCard,
  Security,
  Speed,
  Support,
  CheckCircle,
  TrendingUp,
} from '@mui/icons-material';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';

const Landing: React.FC = () => {
  const navigate = useNavigate();

  const heroVariants = {
    hidden: { opacity: 0, y: 30 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.8 } }
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.5 } }
  };

  const loanProducts = [
    {
      icon: <Home />,
      title: 'Home Loans',
      description: 'Finance your dream home with competitive rates and flexible terms',
      amount: 'Up to $500K',
      rate: '3.5% - 6.5%',
      color: '#1976d2'
    },
    {
      icon: <Business />,
      title: 'Business Loans',
      description: 'Grow your business with working capital and equipment financing',
      amount: 'Up to $1M',
      rate: '4.5% - 8.5%',
      color: '#388e3c'
    },
    {
      icon: <DirectionsCar />,
      title: 'Auto Loans',
      description: 'Get the car you want with affordable monthly payments',
      amount: 'Up to $100K',
      rate: '2.5% - 7.5%',
      color: '#f57c00'
    },
    {
      icon: <CreditCard />,
      title: 'Personal Loans',
      description: 'Quick and convenient personal financing for any purpose',
      amount: 'Up to $50K',
      rate: '5.5% - 12.5%',
      color: '#7b1fa2'
    }
  ];

  const features = [
    {
      icon: <Speed />,
      title: 'Fast Approval',
      description: 'Get approved within 24-48 hours with our streamlined process'
    },
    {
      icon: <Security />,
      title: 'Secure & Safe',
      description: 'Bank-level security with 256-bit SSL encryption'
    },
    {
      icon: <TrendingUp />,
      title: 'Competitive Rates',
      description: 'Best market rates with no hidden fees or charges'
    },
    {
      icon: <Support />,
      title: '24/7 Support',
      description: 'Get help whenever you need it with our dedicated support team'
    }
  ];

  const benefits = [
    'No origination fees',
    'No prepayment penalties',
    'Flexible repayment terms',
    'Online application process',
    'Real-time status updates',
    'Dedicated loan specialist'
  ];

  return (
    <Box>
      {/* Hero Section */}
      <Box
        sx={{
          background: 'linear-gradient(135deg, #1976d2 0%, #42a5f5 100%)',
          color: 'white',
          py: 8,
          minHeight: '70vh',
          display: 'flex',
          alignItems: 'center'
        }}
      >
        <Container maxWidth="lg">
          <motion.div
            variants={heroVariants}
            initial="hidden"
            animate="visible"
          >
            <Typography variant="h2" component="h1" gutterBottom fontWeight="bold">
              Your Financial Future Starts Here
            </Typography>
            <Typography variant="h5" paragraph sx={{ mb: 4, opacity: 0.9 }}>
              Get the financing you need with competitive rates and fast approval. 
              Whether it's for business, home, or personal needs - we've got you covered.
            </Typography>
            <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap' }}>
              <Button
                variant="contained"
                size="large"
                onClick={() => navigate('/login')}
                sx={{
                  bgcolor: 'white',
                  color: 'primary.main',
                  '&:hover': {
                    bgcolor: 'grey.100'
                  },
                  px: 4,
                  py: 1.5
                }}
              >
                Apply Now
              </Button>
              <Button
                variant="outlined"
                size="large"
                onClick={() => navigate('/login?role=admin')}
                sx={{
                  borderColor: 'white',
                  color: 'white',
                  '&:hover': {
                    borderColor: 'white',
                    bgcolor: 'rgba(255,255,255,0.1)'
                  },
                  px: 4,
                  py: 1.5
                }}
              >
                Admin Login
              </Button>
            </Box>
          </motion.div>
        </Container>
      </Box>

      {/* Loan Products Section */}
      <Container maxWidth="lg" sx={{ py: 8 }}>
        <motion.div
          variants={itemVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true }}
        >
          <Typography variant="h3" component="h2" textAlign="center" gutterBottom>
            Loan Products
          </Typography>
          <Typography variant="h6" textAlign="center" color="text.secondary" paragraph sx={{ mb: 6 }}>
            Choose the perfect financing solution for your needs
          </Typography>
        </motion.div>

        <Grid container spacing={4}>
          {loanProducts.map((product, index) => (
            <Grid item xs={12} sm={6} md={3} key={index}>
              <motion.div
                variants={itemVariants}
                initial="hidden"
                whileInView="visible"
                viewport={{ once: true }}
                transition={{ delay: index * 0.1 }}
              >
                <Card 
                  sx={{ 
                    height: '100%', 
                    display: 'flex', 
                    flexDirection: 'column',
                    transition: 'transform 0.3s',
                    '&:hover': {
                      transform: 'translateY(-5px)',
                      boxShadow: 6
                    }
                  }}
                >
                  <CardContent sx={{ flexGrow: 1, textAlign: 'center' }}>
                    <Avatar 
                      sx={{ 
                        bgcolor: product.color, 
                        width: 56, 
                        height: 56, 
                        mx: 'auto', 
                        mb: 2 
                      }}
                    >
                      {product.icon}
                    </Avatar>
                    <Typography variant="h6" gutterBottom>
                      {product.title}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" paragraph>
                      {product.description}
                    </Typography>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Chip label={product.amount} color="primary" size="small" />
                      <Chip label={product.rate} color="success" size="small" />
                    </Box>
                  </CardContent>
                  <CardActions sx={{ justifyContent: 'center', pb: 2 }}>
                    <Button 
                      size="small" 
                      variant="outlined"
                      onClick={() => navigate('/login')}
                    >
                      Learn More
                    </Button>
                  </CardActions>
                </Card>
              </motion.div>
            </Grid>
          ))}
        </Grid>
      </Container>

      {/* Features Section */}
      <Box sx={{ bgcolor: 'grey.50', py: 8 }}>
        <Container maxWidth="lg">
          <motion.div
            variants={itemVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
          >
            <Typography variant="h3" component="h2" textAlign="center" gutterBottom>
              Why Choose Us?
            </Typography>
            <Typography variant="h6" textAlign="center" color="text.secondary" paragraph sx={{ mb: 6 }}>
              We're committed to providing the best loan experience
            </Typography>
          </motion.div>

          <Grid container spacing={4}>
            {features.map((feature, index) => (
              <Grid item xs={12} sm={6} md={3} key={index}>
                <motion.div
                  variants={itemVariants}
                  initial="hidden"
                  whileInView="visible"
                  viewport={{ once: true }}
                  transition={{ delay: index * 0.1 }}
                >
                  <Box 
                    sx={{ 
                      textAlign: 'center',
                      p: 3,
                      bgcolor: 'white',
                      borderRadius: 2,
                      boxShadow: 1,
                      height: '100%'
                    }}
                  >
                    <Avatar 
                      sx={{ 
                        bgcolor: 'primary.main', 
                        width: 64, 
                        height: 64, 
                        mx: 'auto', 
                        mb: 2 
                      }}
                    >
                      {feature.icon}
                    </Avatar>
                    <Typography variant="h6" gutterBottom>
                      {feature.title}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      {feature.description}
                    </Typography>
                  </Box>
                </motion.div>
              </Grid>
            ))}
          </Grid>
        </Container>
      </Box>

      {/* Benefits Section */}
      <Container maxWidth="lg" sx={{ py: 8 }}>
        <Grid container spacing={6} alignItems="center">
          <Grid item xs={12} md={6}>
            <motion.div
              variants={itemVariants}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
            >
              <Typography variant="h3" component="h2" gutterBottom>
                Additional Benefits
              </Typography>
              <Typography variant="h6" color="text.secondary" paragraph sx={{ mb: 4 }}>
                We're not just another lender. We're your financial partner.
              </Typography>
              <List>
                {benefits.map((benefit, index) => (
                  <ListItem key={index} sx={{ px: 0 }}>
                    <ListItemIcon>
                      <CheckCircle color="success" />
                    </ListItemIcon>
                    <ListItemText primary={benefit} />
                  </ListItem>
                ))}
              </List>
            </motion.div>
          </Grid>
          <Grid item xs={12} md={6}>
            <motion.div
              variants={itemVariants}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
            >
              <Box
                sx={{
                  bgcolor: 'primary.main',
                  color: 'white',
                  p: 4,
                  borderRadius: 3,
                  textAlign: 'center'
                }}
              >
                <AccountBalance sx={{ fontSize: 64, mb: 2 }} />
                <Typography variant="h4" gutterBottom>
                  $2.5B+
                </Typography>
                <Typography variant="h6" sx={{ opacity: 0.9 }}>
                  Total Loans Disbursed
                </Typography>
                <Typography variant="body1" sx={{ mt: 2, opacity: 0.8 }}>
                  Trusted by over 50,000 customers nationwide
                </Typography>
              </Box>
            </motion.div>
          </Grid>
        </Grid>
      </Container>

      {/* CTA Section */}
      <Box
        sx={{
          bgcolor: 'primary.main',
          color: 'white',
          py: 8,
          textAlign: 'center'
        }}
      >
        <Container maxWidth="md">
          <motion.div
            variants={itemVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
          >
            <Typography variant="h3" component="h2" gutterBottom>
              Ready to Get Started?
            </Typography>
            <Typography variant="h6" paragraph sx={{ mb: 4, opacity: 0.9 }}>
              Join thousands of satisfied customers who have achieved their financial goals with us.
            </Typography>
            <Button
              variant="contained"
              size="large"
              onClick={() => navigate('/login')}
              sx={{
                bgcolor: 'white',
                color: 'primary.main',
                '&:hover': {
                  bgcolor: 'grey.100'
                },
                px: 6,
                py: 2,
                fontSize: '1.1rem'
              }}
            >
              Start Your Application
            </Button>
          </motion.div>
        </Container>
      </Box>
    </Box>
  );
};

export default Landing;
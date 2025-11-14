import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  RefreshControl,
  TouchableOpacity,
  Dimensions,
} from 'react-native';
import { Card, Title, Paragraph, Button, Surface } from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import { LineChart, BarChart } from 'react-native-chart-kit';

const { width: screenWidth } = Dimensions.get('window');

const DashboardScreen = ({ navigation }) => {
  const [refreshing, setRefreshing] = React.useState(false);
  const [dashboardData, setDashboardData] = useState({
    marketData: {
      nifty: 19547.50,
      sensex: 65386.24,
      niftyChange: 127.30,
      sensexChange: 289.14,
    },
    portfolio: {
      totalValue: 1567890.50,
      dailyChange: 12345.67,
      dailyChangePercent: 0.79,
    },
    quantumMetrics: {
      riskScore: 42.5,
      expectedReturn: 18.5,
      sharpeRatio: 1.24,
      maxDrawdown: 8.2,
    },
    activeStrategies: 3,
    alerts: 5,
  });

  const onRefresh = React.useCallback(() => {
    setRefreshing(true);
    // Simulate API call
    setTimeout(() => {
      setRefreshing(false);
    }, 2000);
  }, []);

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(amount);
  };

  const chartConfig = {
    backgroundGradientFrom: '#fff',
    backgroundGradientTo: '#fff',
    color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
    strokeWidth: 2,
    barPercentage: 0.7,
    useShadowColorFromDataset: false,
    decimalPlaces: 0,
  };

  const performanceData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
    datasets: [
      {
        data: [12, 15, 18, 22, 19, 25],
      },
    ],
  };

  return (
    <ScrollView
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
    >
      {/* Market Overview Cards */}
      <View style={styles.marketOverview}>
        <Text style={styles.sectionTitle}>Market Overview</Text>
        <View style={styles.marketCardsContainer}>
          <TouchableOpacity style={[styles.marketCard, styles.niftyCard]}>
            <View style={styles.marketCardHeader}>
              <Text style={styles.marketCardTitle}>NIFTY 50</Text>
              <Icon name="trending-up" size={24} color="#10b981" />
            </View>
            <Text style={styles.marketValue}>
              {dashboardData.marketData.nifty.toLocaleString('en-IN')}
            </Text>
            <Text style={styles.marketChange}>
              +{dashboardData.marketData.niftyChange} (+0.65%)
            </Text>
          </TouchableOpacity>

          <TouchableOpacity style={[styles.marketCard, styles.sensexCard]}>
            <View style={styles.marketCardHeader}>
              <Text style={styles.marketCardTitle}>SENSEX</Text>
              <Icon name="trending-up" size={24} color="#10b981" />
            </View>
            <Text style={styles.marketValue}>
              {dashboardData.marketData.sensex.toLocaleString('en-IN')}
            </Text>
            <Text style={styles.marketChange}>
              +{dashboardData.marketData.sensexChange} (+0.44%)
            </Text>
          </TouchableOpacity>
        </View>
      </View>

      {/* Portfolio Summary */}
      <Card style={styles.card}>
        <Card.Content>
          <View style={styles.cardHeader}>
            <Title style={styles.cardTitle}>Portfolio Summary</Title>
            <Icon name="account-balance-wallet" size={24} color="#6366f1" />
          </View>
          <View style={styles.portfolioValueContainer}>
            <Text style={styles.portfolioValue}>
              {formatCurrency(dashboardData.portfolio.totalValue)}
            </Text>
            <Text style={[
              styles.portfolioChange,
              dashboardData.portfolio.dailyChange >= 0 ? styles.positiveChange : styles.negativeChange
            ]}>
              {dashboardData.portfolio.dailyChange >= 0 ? '+' : ''}
              {formatCurrency(dashboardData.portfolio.dailyChange)} 
              ({dashboardData.portfolio.dailyChangePercent}%)
            </Text>
          </View>
          <Button
            mode="outlined"
            onPress={() => navigation.navigate('Portfolio')}
            style={styles.actionButton}
          >
            View Portfolio Details
          </Button>
        </Card.Content>
      </Card>

      {/* Quantum Metrics */}
      <Card style={styles.card}>
        <Card.Content>
          <View style={styles.cardHeader}>
            <Title style={styles.cardTitle}>Quantum Metrics</Title>
            <Icon name="psychology" size={24} color="#8b5cf6" />
          </View>
          <View style={styles.metricsGrid}>
            <View style={styles.metricItem}>
              <Text style={styles.metricLabel}>Risk Score</Text>
              <Text style={styles.metricValue}>
                {dashboardData.quantumMetrics.riskScore}
              </Text>
            </View>
            <View style={styles.metricItem}>
              <Text style={styles.metricLabel}>Expected Return</Text>
              <Text style={styles.metricValue}>
                {dashboardData.quantumMetrics.expectedReturn}%
              </Text>
            </View>
            <View style={styles.metricItem}>
              <Text style={styles.metricLabel}>Sharpe Ratio</Text>
              <Text style={styles.metricValue}>
                {dashboardData.quantumMetrics.sharpeRatio}
              </Text>
            </View>
            <View style={styles.metricItem}>
              <Text style={styles.metricLabel}>Max Drawdown</Text>
              <Text style={styles.metricValue}>
                {dashboardData.quantumMetrics.maxDrawdown}%
              </Text>
            </View>
          </View>
        </Card.Content>
      </Card>

      {/* Performance Chart */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Monthly Performance</Title>
          <BarChart
            data={performanceData}
            width={screenWidth - 32}
            height={220}
            chartConfig={chartConfig}
            verticalLabelRotation={30}
            style={styles.chartStyle}
          />
        </Card.Content>
      </Card>

      {/* Quick Actions */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Quick Actions</Title>
          <View style={styles.actionsGrid}>
            <TouchableOpacity style={styles.actionButtonContainer}>
              <Surface style={styles.actionSurface}>
                <Icon name="show-chart" size={32} color="#6366f1" />
                <Text style={styles.actionText}>Live Charts</Text>
              </Surface>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.actionButtonContainer}>
              <Surface style={styles.actionSurface}>
                <Icon name="notifications" size={32} color="#ef4444" />
                <Text style={styles.actionText}>Alerts ({dashboardData.alerts})</Text>
              </Surface>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.actionButtonContainer}>
              <Surface style={styles.actionSurface}>
                <Icon name="assessment" size={32} color="#10b981" />
                <Text style={styles.actionText}>Backtest</Text>
              </Surface>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.actionButtonContainer}>
              <Surface style={styles.actionSurface}>
                <Icon name="security" size={32} color="#f59e0b" />
                <Text style={styles.actionText}>Risk Analysis</Text>
              </Surface>
            </TouchableOpacity>
          </View>
        </Card.Content>
      </Card>

      {/* Recent Activity */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Recent Activity</Title>
          <View style={styles.activityItem}>
            <View style={styles.activityIcon}>
              <Icon name="trending-up" size={20} color="#10b981" />
            </View>
            <View style={styles.activityContent}>
              <Text style={styles.activityTitle}>Bought RELIANCE.NS</Text>
              <Text style={styles.activitySubtitle}>₹2,50,000 • 2 hours ago</Text>
            </View>
          </View>
          
          <View style={styles.activityItem}>
            <View style={styles.activityIcon}>
              <Icon name="notifications" size={20} color="#f59e0b" />
            </View>
            <View style={styles.activityContent}>
              <Text style={styles.activityTitle}>Price alert triggered</Text>
              <Text style={styles.activitySubtitle}>TCS crossed ₹3,500 • 4 hours ago</Text>
            </View>
          </View>
          
          <View style={styles.activityItem}>
            <View style={styles.activityIcon}>
              <Icon name="psychology" size={20} color="#8b5cf6" />
            </View>
            <View style={styles.activityContent}>
              <Text style={styles.activityTitle}>Quantum optimization completed</Text>
              <Text style={styles.activitySubtitle}>Portfolio rebalanced • 1 day ago</Text>
            </View>
          </View>
        </Card.Content>
      </Card>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 12,
    marginHorizontal: 16,
  },
  marketOverview: {
    marginBottom: 16,
  },
  marketCardsContainer: {
    flexDirection: 'row',
    paddingHorizontal: 16,
    gap: 12,
  },
  marketCard: {
    flex: 1,
    padding: 16,
    borderRadius: 12,
    elevation: 3,
  },
  niftyCard: {
    backgroundColor: '#fef3c7',
  },
  sensexCard: {
    backgroundColor: '#f0f9ff',
  },
  marketCardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  marketCardTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#374151',
  },
  marketValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 4,
  },
  marketChange: {
    fontSize: 12,
    color: '#10b981',
    fontWeight: '600',
  },
  card: {
    margin: 16,
    elevation: 3,
    borderRadius: 12,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  portfolioValueContainer: {
    marginBottom: 16,
  },
  portfolioValue: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 4,
  },
  portfolioChange: {
    fontSize: 16,
    fontWeight: '600',
  },
  positiveChange: {
    color: '#10b981',
  },
  negativeChange: {
    color: '#ef4444',
  },
  actionButton: {
    borderColor: '#6366f1',
  },
  metricsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 16,
  },
  metricItem: {
    flex: 1,
    minWidth: '40%',
  },
  metricLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  metricValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  chartStyle: {
    marginVertical: 8,
    borderRadius: 8,
  },
  actionsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    justifyContent: 'space-between',
  },
  actionButtonContainer: {
    width: '48%',
  },
  actionSurface: {
    padding: 16,
    borderRadius: 8,
    alignItems: 'center',
  },
  actionText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#374151',
    marginTop: 8,
    textAlign: 'center',
  },
  activityItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#f3f4f6',
  },
  activityIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#f3f4f6',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  activityContent: {
    flex: 1,
  },
  activityTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
  },
  activitySubtitle: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 2,
  },
});

export default DashboardScreen;
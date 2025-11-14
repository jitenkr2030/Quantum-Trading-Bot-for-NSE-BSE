import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  Dimensions,
} from 'react-native';
import { Card, Title, Button, Surface, Chip } from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import { 
  LineChart, 
  BarChart, 
  PieChart, 
  ContributionGraph 
} from 'react-native-chart-kit';

const { width: screenWidth } = Dimensions.get('window');

const PortfolioScreen = ({ navigation }) => {
  const [selectedPeriod, setSelectedPeriod] = useState('1M');
  const [selectedPortfolio, setSelectedPortfolio] = useState('main');
  const [performanceData, setPerformanceData] = useState({
    totalValue: 1567890.50,
    dailyChange: 12345.67,
    dailyChangePercent: 0.79,
    monthlyReturn: 8.45,
    yearlyReturn: 24.67,
    totalReturn: 42.89,
    sharpeRatio: 1.24,
    maxDrawdown: -8.2,
    beta: 0.95,
    alpha: 2.3,
    volatility: 15.6,
    var95: -2.8,
    cvar95: -4.1,
  });

  const [holdings, setHoldings] = useState([
    {
      symbol: 'RELIANCE.NS',
      name: 'Reliance Industries',
      shares: 150,
      avgPrice: 2650.00,
      currentPrice: 2750.00,
      value: 412500.00,
      pnl: 15000.00,
      pnlPercent: 3.77,
      weight: 26.3,
      allocation: 26.3,
    },
    {
      symbol: 'TCS.NS',
      name: 'Tata Consultancy',
      shares: 200,
      avgPrice: 3200.00,
      currentPrice: 3350.00,
      value: 670000.00,
      pnl: 30000.00,
      pnlPercent: 4.69,
      weight: 42.7,
      allocation: 42.7,
    },
    {
      symbol: 'HDFCBANK.NS',
      name: 'HDFC Bank',
      shares: 300,
      avgPrice: 1580.00,
      currentPrice: 1625.00,
      value: 487500.00,
      pnl: 13500.00,
      pnlPercent: 2.85,
      weight: 31.1,
      allocation: 31.1,
    },
  ]);

  const periods = ['1D', '1W', '1M', '3M', '6M', '1Y', 'YTD', 'ALL'];
  const portfolios = [
    { id: 'main', name: 'Main Portfolio', value: 1567890.50 },
    { id: 'quantum', name: 'Quantum Strategy', value: 892340.25 },
    { id: 'growth', name: 'Growth Fund', value: 567890.12 },
  ];

  const chartConfig = {
    backgroundGradientFrom: '#fff',
    backgroundGradientTo: '#fff',
    color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
    strokeWidth: 2,
    barPercentage: 0.7,
    useShadowColorFromDataset: false,
    decimalPlaces: 2,
  };

  const performanceHistoryData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    datasets: [
      {
        data: [100000, 105000, 98000, 110000, 118000, 115000, 125000, 130000, 128000, 142000, 155000, 156789],
        color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
        strokeWidth: 3,
      },
    ],
  };

  const assetAllocationData = [
    {
      name: 'TCS',
      population: 42.7,
      color: '#6366f1',
      legendFontColor: '#374151',
      legendFontSize: 14,
    },
    {
      name: 'HDFC Bank',
      population: 31.1,
      color: '#10b981',
      legendFontColor: '#374151',
      legendFontSize: 14,
    },
    {
      name: 'Reliance',
      population: 26.3,
      color: '#f59e0b',
      legendFontColor: '#374151',
      legendFontSize: 14,
    },
  ];

  const monthlyReturnsData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    datasets: [
      {
        data: [5.2, -6.8, 12.2, 7.3, -2.5, 8.7, 4.0, -1.5, 10.9, 9.2, 9.2, 1.2],
      },
    ],
  };

  const contributionData = [
    { date: '2024-01-01', count: 4 },
    { date: '2024-01-02', count: 3 },
    { date: '2024-01-03', count: 6 },
    { date: '2024-01-04', count: 5 },
    { date: '2024-01-05', count: 3 },
    { date: '2024-01-06', count: 2 },
    { date: '2024-01-07', count: 4 },
    { date: '2024-01-08', count: 7 },
    { date: '2024-01-09', count: 5 },
    { date: '2024-01-10', count: 3 },
  ];

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(amount);
  };

  const formatPercent = (percent) => {
    return `${percent >= 0 ? '+' : ''}${percent.toFixed(2)}%`;
  };

  const getMetricColor = (value, isNegative = false) => {
    if (isNegative) {
      return value < 0 ? '#ef4444' : '#10b981';
    }
    return value >= 0 ? '#10b981' : '#ef4444';
  };

  return (
    <ScrollView style={styles.container}>
      {/* Portfolio Selection */}
      <Card style={styles.card}>
        <Card.Content>
          <View style={styles.portfolioHeader}>
            <View>
              <Text style={styles.portfolioTitle}>Portfolio Value</Text>
              <Text style={styles.portfolioValue}>
                {formatCurrency(performanceData.totalValue)}
              </Text>
              <Text style={[
                styles.portfolioChange,
                { color: getMetricColor(performanceData.dailyChangePercent) }
              ]}>
                {formatPercent(performanceData.dailyChangePercent)} today
              </Text>
            </View>
            <Surface style={styles.portfolioChangeSurface}>
              <Text style={[
                styles.portfolioChangeText,
                { color: getMetricColor(performanceData.dailyChange) }
              ]}>
                {formatCurrency(performanceData.dailyChange)}
              </Text>
            </Surface>
          </View>
        </Card.Content>
      </Card>

      {/* Period Selection */}
      <Card style={styles.card}>
        <Card.Content>
          <Text style={styles.sectionTitle}>Time Period</Text>
          <View style={styles.periodContainer}>
            {periods.map((period) => (
              <TouchableOpacity
                key={period}
                style={[
                  styles.periodButton,
                  selectedPeriod === period && styles.selectedPeriod
                ]}
                onPress={() => setSelectedPeriod(period)}
              >
                <Text style={[
                  styles.periodText,
                  selectedPeriod === period && styles.selectedPeriodText
                ]}>
                  {period}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </Card.Content>
      </Card>

      {/* Performance Metrics */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Performance Metrics</Title>
          <View style={styles.metricsGrid}>
            <View style={styles.metricCard}>
              <Text style={styles.metricLabel}>Total Return</Text>
              <Text style={[styles.metricValue, { color: getMetricColor(performanceData.totalReturn) }]}>
                {formatPercent(performanceData.totalReturn)}
              </Text>
            </View>
            
            <View style={styles.metricCard}>
              <Text style={styles.metricLabel}>YTD Return</Text>
              <Text style={[styles.metricValue, { color: getMetricColor(performanceData.yearlyReturn) }]}>
                {formatPercent(performanceData.yearlyReturn)}
              </Text>
            </View>
            
            <View style={styles.metricCard}>
              <Text style={styles.metricLabel}>Monthly Return</Text>
              <Text style={[styles.metricValue, { color: getMetricColor(performanceData.monthlyReturn) }]}>
                {formatPercent(performanceData.monthlyReturn)}
              </Text>
            </View>
            
            <View style={styles.metricCard}>
              <Text style={styles.metricLabel}>Sharpe Ratio</Text>
              <Text style={styles.metricValue}>
                {performanceData.sharpeRatio}
              </Text>
            </View>
            
            <View style={styles.metricCard}>
              <Text style={styles.metricLabel}>Max Drawdown</Text>
              <Text style={[styles.metricValue, { color: '#ef4444' }]}>
                {formatPercent(performanceData.maxDrawdown)}
              </Text>
            </View>
            
            <View style={styles.metricCard}>
              <Text style={styles.metricLabel}>Volatility</Text>
              <Text style={styles.metricValue}>
                {formatPercent(performanceData.volatility)}
              </Text>
            </View>
            
            <View style={styles.metricCard}>
              <Text style={styles.metricLabel}>Beta</Text>
              <Text style={styles.metricValue}>
                {performanceData.beta}
              </Text>
            </View>
            
            <View style={styles.metricCard}>
              <Text style={styles.metricLabel}>Alpha</Text>
              <Text style={styles.metricValue}>
                {formatPercent(performanceData.alpha)}
              </Text>
            </View>
          </View>
        </Card.Content>
      </Card>

      {/* Performance Chart */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Portfolio Performance</Title>
          <LineChart
            data={performanceHistoryData}
            width={screenWidth - 32}
            height={250}
            chartConfig={chartConfig}
            bezier
            style={styles.chart}
            withDots={true}
            withInnerLines={false}
            withOuterLines={false}
          />
        </Card.Content>
      </Card>

      {/* Asset Allocation */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Asset Allocation</Title>
          <PieChart
            data={assetAllocationData}
            width={screenWidth - 32}
            height={220}
            chartConfig={chartConfig}
            accessor="population"
            backgroundColor="transparent"
            paddingLeft="15"
            style={styles.chart}
          />
        </Card.Content>
      </Card>

      {/* Monthly Returns */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Monthly Returns</Title>
          <BarChart
            data={monthlyReturnsData}
            width={screenWidth - 32}
            height={200}
            chartConfig={{
              ...chartConfig,
              color: (opacity = 1) => {
                // Color bars based on positive/negative returns
                return (color) => {
                  const value = monthlyReturnsData.datasets[0].data[color.index];
                  return `rgba(${value >= 0 ? '16, 185, 129' : '239, 68, 68'}, ${opacity})`;
                };
              },
            }}
            style={styles.chart}
            showValuesOnTopOfBars={true}
          />
        </Card.Content>
      </Card>

      {/* Risk Metrics */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Risk Analysis</Title>
          <View style={styles.riskMetrics}>
            <View style={styles.riskItem}>
              <View style={styles.riskLabel}>
                <Icon name="security" size={20} color="#6366f1" />
                <Text style={styles.riskText}>Value at Risk (95%)</Text>
              </View>
              <Text style={[styles.riskValue, { color: '#ef4444' }]}>
                {formatPercent(performanceData.var95)}
              </Text>
            </View>
            
            <View style={styles.riskItem}>
              <View style={styles.riskLabel}>
                <Icon name="warning" size={20} color="#f59e0b" />
                <Text style={styles.riskText}>Conditional VaR</Text>
              </View>
              <Text style={[styles.riskValue, { color: '#ef4444' }]}>
                {formatPercent(performanceData.cvar95)}
              </Text>
            </View>
            
            <View style={styles.riskItem}>
              <View style={styles.riskLabel}>
                <Icon name="psychology" size={20} color="#8b5cf6" />
                <Text style={styles.riskText}>Quantum Risk Score</Text>
              </View>
              <Text style={styles.riskValue}>
                42.5
              </Text>
            </View>
          </View>
        </Card.Content>
      </Card>

      {/* Holdings */}
      <Card style={styles.card}>
        <Card.Content>
          <View style={styles.holdingsHeader}>
            <Title style={styles.cardTitle}>Current Holdings</Title>
            <Button
              mode="outlined"
              onPress={() => navigation.navigate('Backtest')}
              compact
            >
              Rebalance
            </Button>
          </View>
          
          {holdings.map((holding, index) => (
            <View key={index} style={styles.holdingItem}>
              <View style={styles.holdingInfo}>
                <Text style={styles.holdingSymbol}>{holding.symbol}</Text>
                <Text style={styles.holdingName}>{holding.name}</Text>
                <Text style={styles.holdingShares}>{holding.shares} shares</Text>
              </View>
              
              <View style={styles.holdingValues}>
                <Text style={styles.holdingValue}>
                  {formatCurrency(holding.value)}
                </Text>
                <Text style={[
                  styles.holdingPnl,
                  { color: getMetricColor(holding.pnl) }
                ]}>
                  {formatCurrency(holding.pnl)} ({formatPercent(holding.pnlPercent)})
                </Text>
                <Text style={styles.holdingWeight}>
                  {holding.weight}% of portfolio
                </Text>
              </View>
            </View>
          ))}
        </Card.Content>
      </Card>

      {/* Performance Attribution */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Performance Attribution</Title>
          <View style={styles.attributionGrid}>
            <View style={styles.attributionItem}>
              <Text style={styles.attributionLabel}>Asset Allocation</Text>
              <Text style={styles.attributionValue}>+2.3%</Text>
            </View>
            
            <View style={styles.attributionItem}>
              <Text style={styles.attributionLabel}>Security Selection</Text>
              <Text style={styles.attributionValue}>+1.8%</Text>
            </View>
            
            <View style={styles.attributionItem}>
              <Text style={styles.attributionLabel}>Interaction</Text>
              <Text style={styles.attributionValue}>+0.4%</Text>
            </View>
            
            <View style={styles.attributionItem}>
              <Text style={styles.attributionLabel}>Total Attribution</Text>
              <Text style={styles.attributionValue}>+4.5%</Text>
            </View>
          </View>
        </Card.Content>
      </Card>

      {/* Reports */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Reports & Exports</Title>
          <View style={styles.reportsGrid}>
            <TouchableOpacity style={styles.reportButton}>
              <Surface style={styles.reportSurface}>
                <Icon name="picture-as-pdf" size={24} color="#ef4444" />
                <Text style={styles.reportText}>PDF Report</Text>
              </Surface>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.reportButton}>
              <Surface style={styles.reportSurface}>
                <Icon name="table-chart" size={24} color="#10b981" />
                <Text style={styles.reportText}>Excel Export</Text>
              </Surface>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.reportButton}>
              <Surface style={styles.reportSurface}>
                <Icon name="email" size={24} color="#6366f1" />
                <Text style={styles.reportText}>Email Report</Text>
              </Surface>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.reportButton}>
              <Surface style={styles.reportSurface}>
                <Icon name="schedule" size={24} color="#f59e0b" />
                <Text style={styles.reportText}>Schedule</Text>
              </Surface>
            </TouchableOpacity>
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
  card: {
    margin: 16,
    elevation: 3,
    borderRadius: 12,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 16,
  },
  chartTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 12,
  },
  portfolioHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
  },
  portfolioTitle: {
    fontSize: 14,
    color: '#6b7280',
    marginBottom: 4,
  },
  portfolioValue: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 4,
  },
  portfolioChange: {
    fontSize: 14,
    fontWeight: '600',
  },
  portfolioChangeSurface: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    elevation: 1,
  },
  portfolioChangeText: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  periodContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  periodButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    backgroundColor: '#f3f4f6',
  },
  selectedPeriod: {
    backgroundColor: '#6366f1',
  },
  periodText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#374151',
  },
  selectedPeriodText: {
    color: '#fff',
  },
  metricsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 16,
  },
  metricCard: {
    flex: 1,
    minWidth: '40%',
    backgroundColor: '#f9fafb',
    padding: 12,
    borderRadius: 8,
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
  chart: {
    marginVertical: 8,
    borderRadius: 8,
  },
  riskMetrics: {
    gap: 16,
  },
  riskItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 8,
  },
  riskLabel: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  riskText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#374151',
    marginLeft: 8,
  },
  riskValue: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  holdingsHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  holdingItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#f3f4f6',
  },
  holdingInfo: {
    flex: 1,
  },
  holdingSymbol: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  holdingName: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 2,
  },
  holdingShares: {
    fontSize: 12,
    color: '#9ca3af',
    marginTop: 2,
  },
  holdingValues: {
    alignItems: 'flex-end',
  },
  holdingValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  holdingPnl: {
    fontSize: 12,
    fontWeight: '600',
    marginTop: 2,
  },
  holdingWeight: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 2,
  },
  attributionGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 16,
  },
  attributionItem: {
    flex: 1,
    minWidth: '40%',
    backgroundColor: '#f9fafb',
    padding: 12,
    borderRadius: 8,
  },
  attributionLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  attributionValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#10b981',
  },
  reportsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    justifyContent: 'space-between',
  },
  reportButton: {
    width: '48%',
  },
  reportSurface: {
    padding: 16,
    borderRadius: 8,
    alignItems: 'center',
  },
  reportText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#374151',
    marginTop: 8,
    textAlign: 'center',
  },
});

export default PortfolioScreen;
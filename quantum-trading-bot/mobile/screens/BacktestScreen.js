import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  TouchableOpacity,
  Dimensions,
} from 'react-native';
import { 
  Card, 
  Title, 
  Button, 
  Surface, 
  TextInput,
  Chip,
} from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import { LineChart, BarChart } from 'react-native-chart-kit';

const { width: screenWidth } = Dimensions.get('window');

const BacktestScreen = ({ route, navigation }) => {
  const [backtestResults, setBacktestResults] = useState(null);
  const [selectedStrategy, setSelectedStrategy] = useState('quantum_optimized');
  const [initialCapital, setInitialCapital] = useState('100000');
  const [startDate, setStartDate] = useState('2023-01-01');
  const [endDate, setEndDate] = useState('2024-01-01');
  const [selectedStocks, setSelectedStocks] = useState(['RELIANCE.NS', 'TCS.NS']);
  const [isRunning, setIsRunning] = useState(false);

  const strategies = [
    {
      id: 'momentum',
      name: 'Momentum Strategy',
      description: 'Follow price momentum trends',
      icon: 'trending-up',
      color: '#10b981',
    },
    {
      id: 'mean_reversion',
      name: 'Mean Reversion',
      description: 'Buy low, sell high approach',
      icon: 'timeline',
      color: '#6366f1',
    },
    {
      id: 'breakout',
      name: 'Breakout Strategy',
      description: 'Trade breakouts from ranges',
      icon: 'show-chart',
      color: '#f59e0b',
    },
    {
      id: 'quantum_optimized',
      name: 'Quantum Optimized',
      description: 'AI-powered quantum strategy',
      icon: 'psychology',
      color: '#8b5cf6',
    },
  ];

  const stocks = [
    { symbol: 'RELIANCE.NS', name: 'Reliance Industries' },
    { symbol: 'TCS.NS', name: 'Tata Consultancy' },
    { symbol: 'HDFCBANK.NS', name: 'HDFC Bank' },
    { symbol: 'INFY.NS', name: 'Infosys' },
    { symbol: 'ICICIBANK.NS', name: 'ICICI Bank' },
    { symbol: 'ITC.NS', name: 'ITC Limited' },
  ];

  // Mock backtest results
  const mockResults = {
    totalReturn: 24.67,
    annualReturn: 18.45,
    sharpeRatio: 1.32,
    maxDrawdown: -8.23,
    winRate: 65.4,
    totalTrades: 87,
    profitableTrades: 57,
    avgWin: 2.8,
    avgLoss: -1.6,
    profitFactor: 1.75,
    volatility: 15.6,
    beta: 0.95,
    alpha: 3.2,
    var95: -2.8,
    cvar95: -4.1,
    calmarRatio: 2.24,
    sortinoRatio: 1.89,
    equityCurve: [
      100000, 101500, 98500, 103200, 107800, 105400, 112300, 108900, 
      115600, 121200, 118400, 124500, 120300, 126800, 131200, 124500
    ],
    monthlyReturns: [2.3, -1.8, 4.1, 2.9, -0.8, 3.4, 2.1, -1.2, 4.5, 3.8, 2.1, 1.4],
    tradeHistory: [
      { date: '2023-02-15', symbol: 'RELIANCE.NS', type: 'BUY', price: 2650, quantity: 100 },
      { date: '2023-03-20', symbol: 'RELIANCE.NS', type: 'SELL', price: 2780, quantity: 100 },
      { date: '2023-04-10', symbol: 'TCS.NS', type: 'BUY', price: 3200, quantity: 50 },
      { date: '2023-05-15', symbol: 'TCS.NS', type: 'SELL', price: 3450, quantity: 50 },
    ],
  };

  useEffect(() => {
    // Auto-run backtest when component mounts
    runBacktest();
  }, []);

  const runBacktest = async () => {
    setIsRunning(true);
    
    // Simulate API call
    setTimeout(() => {
      setBacktestResults(mockResults);
      setIsRunning(false);
    }, 3000);
  };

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

  const getChangeColor = (value) => {
    return value >= 0 ? '#10b981' : '#ef4444';
  };

  const chartConfig = {
    backgroundGradientFrom: '#fff',
    backgroundGradientTo: '#fff',
    color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
    strokeWidth: 2,
    barPercentage: 0.7,
    useShadowColorFromDataset: false,
    decimalPlaces: 2,
  };

  const equityCurveData = {
    labels: backtestResults?.equityCurve.map((_, i) => `M${i + 1}`) || [],
    datasets: [
      {
        data: backtestResults?.equityCurve || [],
        color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
        strokeWidth: 3,
      },
    ],
  };

  const monthlyReturnsData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
    datasets: [
      {
        data: backtestResults?.monthlyReturns || [],
      },
    ],
  };

  return (
    <ScrollView style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity onPress={() => navigation.goBack()}>
          <Icon name="arrow-back" size={24} color="#1f2937" />
        </TouchableOpacity>
        <Title style={styles.headerTitle}>Backtest Results</Title>
        <View style={{ width: 24 }} />
      </View>

      {/* Strategy Selection */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Strategy Configuration</Title>
          
          <Text style={styles.fieldLabel}>Select Strategy</Text>
          <View style={styles.strategyContainer}>
            {strategies.map((strategy) => (
              <TouchableOpacity
                key={strategy.id}
                style={[
                  styles.strategyOption,
                  selectedStrategy === strategy.id && styles.selectedStrategy
                ]}
                onPress={() => setSelectedStrategy(strategy.id)}
              >
                <Surface style={[
                  styles.strategyIcon,
                  { backgroundColor: strategy.color + '20' }
                ]}>
                  <Icon 
                    name={strategy.icon} 
                    size={24} 
                    color={strategy.color} 
                  />
                </Surface>
                <View style={styles.strategyInfo}>
                  <Text style={styles.strategyName}>{strategy.name}</Text>
                  <Text style={styles.strategyDescription}>{strategy.description}</Text>
                </View>
                {selectedStrategy === strategy.id && (
                  <Icon name="check-circle" size={20} color="#10b981" />
                )}
              </TouchableOpacity>
            ))}
          </View>

          <View style={styles.configRow}>
            <View style={styles.configField}>
              <Text style={styles.fieldLabel}>Initial Capital</Text>
              <TextInput
                style={styles.textInput}
                value={initialCapital}
                onChangeText={setInitialCapital}
                placeholder="100000"
                keyboardType="numeric"
              />
            </View>
            <View style={styles.configField}>
              <Text style={styles.fieldLabel}>Start Date</Text>
              <TextInput
                style={styles.textInput}
                value={startDate}
                onChangeText={setStartDate}
                placeholder="2023-01-01"
              />
            </View>
          </View>

          <View style={styles.configRow}>
            <View style={styles.configField}>
              <Text style={styles.fieldLabel}>End Date</Text>
              <TextInput
                style={styles.textInput}
                value={endDate}
                onChangeText={setEndDate}
                placeholder="2024-01-01"
              />
            </View>
            <View style={styles.configField}>
              <Text style={styles.fieldLabel}>Risk Free Rate</Text>
              <TextInput
                style={styles.textInput}
                value="6.5"
                placeholder="6.5"
                keyboardType="numeric"
              />
            </View>
          </View>

          <Button
            mode="contained"
            onPress={runBacktest}
            loading={isRunning}
            disabled={isRunning}
            style={styles.runButton}
            icon="play-arrow"
          >
            {isRunning ? 'Running Backtest...' : 'Run Backtest'}
          </Button>
        </Card.Content>
      </Card>

      {/* Selected Stocks */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Selected Stocks</Title>
          <View style={styles.stocksContainer}>
            {stocks.map((stock) => (
              <Chip
                key={stock.symbol}
                selected={selectedStocks.includes(stock.symbol)}
                onPress={() => {
                  if (selectedStocks.includes(stock.symbol)) {
                    setSelectedStocks(selectedStocks.filter(s => s !== stock.symbol));
                  } else {
                    setSelectedStocks([...selectedStocks, stock.symbol]);
                  }
                }}
                style={[
                  styles.stockChip,
                  selectedStocks.includes(stock.symbol) && styles.selectedStockChip
                ]}
                selectedColor="#fff"
              >
                {stock.symbol}
              </Chip>
            ))}
          </View>
        </Card.Content>
      </Card>

      {/* Results */}
      {backtestResults && (
        <View>
          {/* Summary Metrics */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.cardTitle}>Performance Summary</Title>
              <View style={styles.metricsGrid}>
                <View style={styles.metricCard}>
                  <Text style={styles.metricLabel}>Total Return</Text>
                  <Text style={[
                    styles.metricValue,
                    { color: getChangeColor(backtestResults.totalReturn) }
                  ]}>
                    {formatPercent(backtestResults.totalReturn)}
                  </Text>
                </View>
                
                <View style={styles.metricCard}>
                  <Text style={styles.metricLabel}>Annual Return</Text>
                  <Text style={[
                    styles.metricValue,
                    { color: getChangeColor(backtestResults.annualReturn) }
                  ]}>
                    {formatPercent(backtestResults.annualReturn)}
                  </Text>
                </View>
                
                <View style={styles.metricCard}>
                  <Text style={styles.metricLabel}>Sharpe Ratio</Text>
                  <Text style={styles.metricValue}>
                    {backtestResults.sharpeRatio}
                  </Text>
                </View>
                
                <View style={styles.metricCard}>
                  <Text style={styles.metricLabel}>Max Drawdown</Text>
                  <Text style={styles.metricValue}>
                    {formatPercent(backtestResults.maxDrawdown)}
                  </Text>
                </View>
                
                <View style={styles.metricCard}>
                  <Text style={styles.metricLabel}>Win Rate</Text>
                  <Text style={styles.metricValue}>
                    {backtestResults.winRate}%
                  </Text>
                </View>
                
                <View style={styles.metricCard}>
                  <Text style={styles.metricLabel}>Total Trades</Text>
                  <Text style={styles.metricValue}>
                    {backtestResults.totalTrades}
                  </Text>
                </View>
              </View>
            </Card.Content>
          </Card>

          {/* Advanced Metrics */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.cardTitle}>Risk Metrics</Title>
              <View style={styles.riskMetrics}>
                <View style={styles.riskRow}>
                  <Text style={styles.riskLabel}>Volatility</Text>
                  <Text style={styles.riskValue}>{formatPercent(backtestResults.volatility)}</Text>
                </View>
                <View style={styles.riskRow}>
                  <Text style={styles.riskLabel}>Beta</Text>
                  <Text style={styles.riskValue}>{backtestResults.beta}</Text>
                </View>
                <View style={styles.riskRow}>
                  <Text style={styles.riskLabel}>Alpha</Text>
                  <Text style={styles.riskValue}>{formatPercent(backtestResults.alpha)}</Text>
                </View>
                <View style={styles.riskRow}>
                  <Text style={styles.riskLabel}>VaR (95%)</Text>
                  <Text style={styles.riskValue}>{formatPercent(backtestResults.var95)}</Text>
                </View>
                <View style={styles.riskRow}>
                  <Text style={styles.riskLabel}>CVaR (95%)</Text>
                  <Text style={styles.riskValue}>{formatPercent(backtestResults.cvar95)}</Text>
                </View>
                <View style={styles.riskRow}>
                  <Text style={styles.riskLabel}>Calmar Ratio</Text>
                  <Text style={styles.riskValue}>{backtestResults.calmarRatio}</Text>
                </View>
                <View style={styles.riskRow}>
                  <Text style={styles.riskLabel}>Sortino Ratio</Text>
                  <Text style={styles.riskValue}>{backtestResults.sortinoRatio}</Text>
                </View>
              </View>
            </Card.Content>
          </Card>

          {/* Equity Curve */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.chartTitle}>Equity Curve</Title>
              <LineChart
                data={equityCurveData}
                width={screenWidth - 32}
                height={250}
                chartConfig={chartConfig}
                bezier
                style={styles.chart}
                withInnerLines={false}
                withDots={true}
                withOuterLines={false}
              />
              <View style={styles.chartInfo}>
                <Text style={styles.chartLabel}>Final Value: {formatCurrency(backtestResults.equityCurve[backtestResults.equityCurve.length - 1])}</Text>
                <Text style={styles.chartLabel}>Peak Value: {formatCurrency(Math.max(...backtestResults.equityCurve))}</Text>
              </View>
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

          {/* Trade Analysis */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.cardTitle}>Trade Analysis</Title>
              <View style={styles.tradeMetrics}>
                <View style={styles.tradeMetric}>
                  <Text style={styles.tradeLabel}>Profitable Trades</Text>
                  <Text style={styles.tradeValue}>{backtestResults.profitableTrades}</Text>
                </View>
                <View style={styles.tradeMetric}>
                  <Text style={styles.tradeLabel}>Losing Trades</Text>
                  <Text style={styles.tradeValue}>{backtestResults.totalTrades - backtestResults.profitableTrades}</Text>
                </View>
                <View style={styles.tradeMetric}>
                  <Text style={styles.tradeLabel}>Avg Win</Text>
                  <Text style={styles.tradeValue}>{formatPercent(backtestResults.avgWin)}</Text>
                </View>
                <View style={styles.tradeMetric}>
                  <Text style={styles.tradeLabel}>Avg Loss</Text>
                  <Text style={styles.tradeValue}>{formatPercent(backtestResults.avgLoss)}</Text>
                </View>
                <View style={styles.tradeMetric}>
                  <Text style={styles.tradeLabel}>Profit Factor</Text>
                  <Text style={styles.tradeValue}>{backtestResults.profitFactor}</Text>
                </View>
                <View style={styles.tradeMetric}>
                  <Text style={styles.tradeLabel}>Best Trade</Text>
                  <Text style={styles.tradeValue}>+5.8%</Text>
                </View>
                <View style={styles.tradeMetric}>
                  <Text style={styles.tradeLabel}>Worst Trade</Text>
                  <Text style={styles.tradeValue}>-3.2%</Text>
                </View>
                <View style={styles.tradeMetric}>
                  <Text style={styles.tradeLabel}>Avg Hold Time</Text>
                  <Text style={styles.tradeValue}>12 days</Text>
                </div>
              </View>
            </Card.Content>
          </Card>

          {/* Recent Trades */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.cardTitle}>Recent Trades</Title>
              {backtestResults.tradeHistory.map((trade, index) => (
                <View key={index} style={styles.tradeItem}>
                  <View style={styles.tradeInfo}>
                    <Text style={styles.tradeDate}>{trade.date}</Text>
                    <Text style={styles.tradeSymbol}>{trade.symbol}</Text>
                  </View>
                  <View style={styles.tradeDetails}>
                    <Text style={[
                      styles.tradeType,
                      { color: trade.type === 'BUY' ? '#10b981' : '#ef4444' }
                    ]}>
                      {trade.type}
                    </Text>
                    <Text style={styles.tradePrice}>{formatCurrency(trade.price)}</Text>
                    <Text style={styles.tradeQuantity}>{trade.quantity} shares</Text>
                  </View>
                </View>
              ))}
            </Card.Content>
          </Card>

          {/* Action Buttons */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.cardTitle}>Export & Analysis</Title>
              <View style={styles.actionButtons}>
                <Button
                  mode="outlined"
                  onPress={() => {}}
                  style={styles.actionButton}
                  icon="picture-as-pdf"
                >
                  PDF Report
                </Button>
                
                <Button
                  mode="outlined"
                  onPress={() => {}}
                  style={styles.actionButton}
                  icon="table-chart"
                >
                  Excel Export
                </Button>
                
                <Button
                  mode="contained"
                  onPress={() => {}}
                  style={styles.actionButton}
                  icon="play-arrow"
                >
                  Live Trade
                </Button>
              </View>
            </Card.Content>
          </Card>
        </View>
      )}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: 16,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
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
  fieldLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 8,
  },
  strategyContainer: {
    marginBottom: 16,
  },
  strategyOption: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 12,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#e5e7eb',
    backgroundColor: '#f9fafb',
    marginBottom: 8,
  },
  selectedStrategy: {
    borderColor: '#6366f1',
    backgroundColor: '#f3f4f6',
  },
  strategyIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  strategyInfo: {
    flex: 1,
  },
  strategyName: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
    marginBottom: 2,
  },
  strategyDescription: {
    fontSize: 12,
    color: '#6b7280',
  },
  configRow: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 16,
  },
  configField: {
    flex: 1,
  },
  textInput: {
    backgroundColor: '#fff',
  },
  runButton: {
    marginTop: 8,
  },
  stocksContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  stockChip: {
    margin: 4,
  },
  selectedStockChip: {
    backgroundColor: '#6366f1',
  },
  metricsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
  },
  metricCard: {
    flex: 1,
    minWidth: '30%',
    backgroundColor: '#f9fafb',
    padding: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  metricLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
    textAlign: 'center',
  },
  metricValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
    textAlign: 'center',
  },
  riskMetrics: {
    gap: 12,
  },
  riskRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 8,
    borderBottomWidth: 1,
    borderBottomColor: '#f3f4f6',
  },
  riskLabel: {
    fontSize: 14,
    color: '#374151',
  },
  riskValue: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  chart: {
    marginVertical: 8,
    borderRadius: 8,
  },
  chartInfo: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 8,
  },
  chartLabel: {
    fontSize: 12,
    color: '#6b7280',
  },
  tradeMetrics: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 16,
  },
  tradeMetric: {
    flex: 1,
    minWidth: '40%',
    backgroundColor: '#f9fafb',
    padding: 12,
    borderRadius: 8,
    alignItems: 'center',
  },
  tradeLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
    textAlign: 'center',
  },
  tradeValue: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#1f2937',
    textAlign: 'center',
  },
  tradeItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#f3f4f6',
  },
  tradeInfo: {
    flex: 1,
  },
  tradeDate: {
    fontSize: 12,
    color: '#6b7280',
  },
  tradeSymbol: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
    marginTop: 2,
  },
  tradeDetails: {
    alignItems: 'flex-end',
  },
  tradeType: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 2,
  },
  tradePrice: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
  },
  tradeQuantity: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 2,
  },
  actionButtons: {
    flexDirection: 'row',
    gap: 8,
  },
  actionButton: {
    flex: 1,
  },
});

export default BacktestScreen;
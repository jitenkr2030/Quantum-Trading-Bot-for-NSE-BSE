import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  TouchableOpacity,
  Dimensions,
} from 'react-native';
import { Card, Title, Button, Surface, Chip } from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import { LineChart, BarChart, CandlestickChart } from 'react-native-chart-kit';
import { Line } from 'react-native-svg';

const { width: screenWidth } = Dimensions.get('window');

const ChartsScreen = ({ navigation }) => {
  const [selectedStock, setSelectedStock] = useState('RELIANCE.NS');
  const [selectedTimeframe, setSelectedTimeframe] = useState('1D');
  const [selectedIndicators, setSelectedIndicators] = useState(['RSI', 'MACD']);
  const [chartData, setChartData] = useState({
    price: [],
    volume: [],
    rsi: [],
    macd: [],
  });

  const stocks = [
    { symbol: 'RELIANCE.NS', name: 'Reliance Industries' },
    { symbol: 'TCS.NS', name: 'Tata Consultancy' },
    { symbol: 'HDFCBANK.NS', name: 'HDFC Bank' },
    { symbol: 'INFY.NS', name: 'Infosys' },
    { symbol: 'ICICIBANK.NS', name: 'ICICI Bank' },
  ];

  const timeframes = ['1D', '1W', '1M', '3M', '6M', '1Y'];
  const indicators = [
    { name: 'RSI', label: 'RSI (14)', color: '#f59e0b' },
    { name: 'MACD', label: 'MACD', color: '#6366f1' },
    { name: 'BOLL', label: 'Bollinger Bands', color: '#10b981' },
    { name: 'SMA', label: 'SMA (20)', color: '#ef4444' },
    { name: 'EMA', label: 'EMA (12)', color: '#8b5cf6' },
    { name: 'ATR', label: 'ATR (14)', color: '#06b6d4' },
  ];

  useEffect(() => {
    // Simulate fetching chart data
    generateChartData();
  }, [selectedStock, selectedTimeframe]);

  const generateChartData = () => {
    const days = selectedTimeframe === '1D' ? 30 : 
                selectedTimeframe === '1W' ? 30 : 
                selectedTimeframe === '1M' ? 90 : 365;
    
    const priceData = [];
    const volumeData = [];
    const rsiData = [];
    const macdData = [];
    
    let basePrice = 2500;
    
    for (let i = 0; i < days; i++) {
      const change = (Math.random() - 0.5) * 50;
      basePrice += change;
      priceData.push(basePrice);
      volumeData.push(Math.floor(Math.random() * 1000000) + 500000);
      
      // RSI simulation (14-day period)
      if (i > 14) {
        const rsi = 30 + Math.random() * 40;
        rsiData.push(rsi);
      }
      
      // MACD simulation
      if (i > 26) {
        const macd = -2 + Math.random() * 4;
        macdData.push(macd);
      }
    }
    
    setChartData({
      price: priceData,
      volume: volumeData,
      rsi: rsiData,
      macd: macdData,
    });
  };

  const toggleIndicator = (indicator) => {
    if (selectedIndicators.includes(indicator)) {
      setSelectedIndicators(selectedIndicators.filter(i => i !== indicator));
    } else {
      setSelectedIndicators([...selectedIndicators, indicator]);
    }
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

  const candlestickData = chartData.price.slice(-30).map((price, index) => {
    const open = price + (Math.random() - 0.5) * 20;
    const close = price + (Math.random() - 0.5) * 20;
    const high = Math.max(open, close) + Math.random() * 10;
    const low = Math.min(open, close) - Math.random() * 10;
    return { open, high, low, close };
  });

  const currentPrice = chartData.price[chartData.price.length - 1] || 0;
  const priceChange = chartData.price.length > 1 ? 
    currentPrice - chartData.price[chartData.price.length - 2] : 0;
  const priceChangePercent = chartData.price.length > 1 ? 
    (priceChange / chartData.price[chartData.price.length - 2]) * 100 : 0;

  return (
    <ScrollView style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <Title style={styles.title}>Advanced Charts</Title>
        <TouchableOpacity 
          style={styles.fullscreenButton}
          onPress={() => navigation.navigate('StockDetail', { symbol: selectedStock })}
        >
          <Icon name="fullscreen" size={24} color="#6366f1" />
        </TouchableOpacity>
      </View>

      {/* Stock Selection */}
      <Card style={styles.card}>
        <Card.Content>
          <View style={styles.stockSelection}>
            <View style={styles.stockInfo}>
              <Text style={styles.stockSymbol}>{selectedStock}</Text>
              <Text style={styles.stockName}>
                {stocks.find(s => s.symbol === selectedStock)?.name}
              </Text>
            </View>
            <View style={styles.priceInfo}>
              <Text style={styles.currentPrice}>₹{currentPrice.toFixed(2)}</Text>
              <Text style={[
                styles.priceChange,
                priceChange >= 0 ? styles.positiveChange : styles.negativeChange
              ]}>
                {priceChange >= 0 ? '+' : ''}{priceChange.toFixed(2)} ({priceChangePercent.toFixed(2)}%)
              </Text>
            </View>
          </View>
        </Card.Content>
      </Card>

      {/* Timeframe Selection */}
      <Card style={styles.card}>
        <Card.Content>
          <Text style={styles.sectionTitle}>Timeframe</Text>
          <View style={styles.timeframeContainer}>
            {timeframes.map((timeframe) => (
              <TouchableOpacity
                key={timeframe}
                style={[
                  styles.timeframeButton,
                  selectedTimeframe === timeframe && styles.selectedTimeframe
                ]}
                onPress={() => setSelectedTimeframe(timeframe)}
              >
                <Text style={[
                  styles.timeframeText,
                  selectedTimeframe === timeframe && styles.selectedTimeframeText
                ]}>
                  {timeframe}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </Card.Content>
      </Card>

      {/* Price Chart */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Price Chart</Title>
          <LineChart
            data={{
              labels: chartData.price.slice(-30).map((_, i) => i.toString()),
              datasets: [
                {
                  data: chartData.price.slice(-30),
                  color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
                  strokeWidth: 2,
                },
              ],
            }}
            width={screenWidth - 32}
            height={300}
            chartConfig={chartConfig}
            bezier
            style={styles.chart}
            withInnerLines={false}
            withDots={false}
          />
          
          {/* Chart Controls */}
          <View style={styles.chartControls}>
            <TouchableOpacity style={styles.chartControlButton}>
              <Icon name="candlestick-chart" size={20} color="#6366f1" />
              <Text style={styles.chartControlText}>Candlestick</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.chartControlButton}>
              <Icon name="timeline" size={20} color="#6366f1" />
              <Text style={styles.chartControlText}>Line</Text>
            </TouchableOpacity>
            <TouchableOpacity style={styles.chartControlButton}>
              <Icon name="bar-chart" size={20} color="#6366f1" />
              <Text style={styles.chartControlText}>OHLC</Text>
            </TouchableOpacity>
          </View>
        </Card.Content>
      </Card>

      {/* Volume Chart */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Volume</Title>
          <BarChart
            data={{
              labels: chartData.volume.slice(-30).map((_, i) => i.toString()),
              datasets: [
                {
                  data: chartData.volume.slice(-30),
                },
              ],
            }}
            width={screenWidth - 32}
            height={150}
            chartConfig={{
              ...chartConfig,
              color: (opacity = 1) => `rgba(6, 182, 212, ${opacity})`,
            }}
            style={styles.chart}
          />
        </Card.Content>
      </Card>

      {/* Technical Indicators */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Technical Indicators</Title>
          <View style={styles.indicatorsContainer}>
            {indicators.map((indicator) => (
              <Chip
                key={indicator.name}
                selected={selectedIndicators.includes(indicator.name)}
                onPress={() => toggleIndicator(indicator.name)}
                style={[
                  styles.indicatorChip,
                  selectedIndicators.includes(indicator.name) && {
                    backgroundColor: indicator.color + '20',
                    borderColor: indicator.color,
                    borderWidth: 1,
                  }
                ]}
                selectedColor={indicator.color}
              >
                {indicator.label}
              </Chip>
            ))}
          </View>
        </Card.Content>
      </Card>

      {/* RSI Chart */}
      {selectedIndicators.includes('RSI') && chartData.rsi.length > 0 && (
        <Card style={styles.card}>
          <Card.Content>
            <Title style={styles.chartTitle}>RSI (14)</Title>
            <LineChart
              data={{
                labels: chartData.rsi.map((_, i) => i.toString()),
                datasets: [
                  {
                    data: chartData.rsi,
                    color: (opacity = 1) => `rgba(245, 158, 11, ${opacity})`,
                    strokeWidth: 2,
                  },
                ],
              }}
              width={screenWidth - 32}
              height={200}
              chartConfig={{
                ...chartConfig,
                color: (opacity = 1) => `rgba(245, 158, 11, ${opacity})`,
              }}
              style={styles.chart}
              withHorizontalLines={true}
              yAxisLabel=""
              yAxisSuffix=""
              yAxisInterval={1}
            />
            <View style={styles.rsiLevels}>
              <Text style={styles.rsiLevel}>Oversold (30)</Text>
              <Text style={styles.rsiLevel}>Neutral (50)</Text>
              <Text style={styles.rsiLevel}>Overbought (70)</Text>
            </View>
          </Card.Content>
        </Card>
      )}

      {/* MACD Chart */}
      {selectedIndicators.includes('MACD') && chartData.macd.length > 0 && (
        <Card style={styles.card}>
          <Card.Content>
            <Title style={styles.chartTitle}>MACD</Title>
            <LineChart
              data={{
                labels: chartData.macd.map((_, i) => i.toString()),
                datasets: [
                  {
                    data: chartData.macd,
                    color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
                    strokeWidth: 2,
                  },
                ],
              }}
              width={screenWidth - 32}
              height={200}
              chartConfig={{
                ...chartConfig,
                color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
              }}
              style={styles.chart}
              withHorizontalLines={true}
            />
            <View style={styles.macdSignals}>
              <View style={styles.macdSignal}>
                <View style={[styles.signalDot, { backgroundColor: '#10b981' }]} />
                <Text style={styles.signalText}>MACD Line</Text>
              </View>
              <View style={styles.macdSignal}>
                <View style={[styles.signalDot, { backgroundColor: '#f59e0b' }]} />
                <Text style={styles.signalText}>Signal Line</Text>
              </View>
            </View>
          </Card.Content>
        </Card>
      )}

      {/* Analysis Tools */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.chartTitle}>Analysis Tools</Title>
          <View style={styles.toolsGrid}>
            <TouchableOpacity style={styles.toolButton}>
              <Surface style={styles.toolSurface}>
                <Icon name="trending-up" size={24} color="#10b981" />
                <Text style={styles.toolText}>Trend Lines</Text>
              </Surface>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.toolButton}>
              <Surface style={styles.toolSurface}>
                <Icon name="show-chart" size={24} color="#6366f1" />
                <Text style={styles.toolText}>Fibonacci</Text>
              </Surface>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.toolButton}>
              <Surface style={styles.toolSurface}>
                <Icon name="timeline" size={24} color="#8b5cf6" />
                <Text style={styles.toolText}>Elliott Wave</Text>
              </Surface>
            </TouchableOpacity>
            
            <TouchableOpacity style={styles.toolButton}>
              <Surface style={styles.toolSurface}>
                <Icon name="psychology" size={24} color="#ef4444" />
                <Text style={styles.toolText}>Quantum</Text>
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
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  fullscreenButton: {
    padding: 8,
  },
  card: {
    margin: 16,
    elevation: 3,
    borderRadius: 12,
  },
  stockSelection: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  stockInfo: {
    flex: 1,
  },
  stockSymbol: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  stockName: {
    fontSize: 14,
    color: '#6b7280',
    marginTop: 4,
  },
  priceInfo: {
    alignItems: 'flex-end',
  },
  currentPrice: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  priceChange: {
    fontSize: 14,
    fontWeight: '600',
    marginTop: 4,
  },
  positiveChange: {
    color: '#10b981',
  },
  negativeChange: {
    color: '#ef4444',
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 12,
  },
  timeframeContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  timeframeButton: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    backgroundColor: '#f3f4f6',
  },
  selectedTimeframe: {
    backgroundColor: '#6366f1',
  },
  timeframeText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#374151',
  },
  selectedTimeframeText: {
    color: '#fff',
  },
  chartTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 16,
  },
  chart: {
    marginVertical: 8,
    borderRadius: 8,
  },
  chartControls: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginTop: 16,
    paddingTop: 16,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  chartControlButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    backgroundColor: '#f9fafb',
  },
  chartControlText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#374151',
    marginLeft: 8,
  },
  indicatorsContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  indicatorChip: {
    margin: 4,
  },
  rsiLevels: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: 8,
  },
  rsiLevel: {
    fontSize: 12,
    color: '#6b7280',
  },
  macdSignals: {
    flexDirection: 'row',
    justifyContent: 'center',
    marginTop: 16,
    gap: 24,
  },
  macdSignal: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  signalDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginRight: 8,
  },
  signalText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#374151',
  },
  toolsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    justifyContent: 'space-between',
  },
  toolButton: {
    width: '48%',
  },
  toolSurface: {
    padding: 16,
    borderRadius: 8,
    alignItems: 'center',
  },
  toolText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#374151',
    marginTop: 8,
    textAlign: 'center',
  },
});

export default ChartsScreen;
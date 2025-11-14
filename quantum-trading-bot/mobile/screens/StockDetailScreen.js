import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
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

const StockDetailScreen = ({ route, navigation }) => {
  const { symbol = 'RELIANCE.NS' } = route.params || {};
  const [selectedTab, setSelectedTab] = useState('overview');
  const [isFollowing, setIsFollowing] = useState(false);
  
  const stockData = {
    symbol: symbol,
    name: 'Reliance Industries Limited',
    currentPrice: 2750.00,
    previousClose: 2725.50,
    change: 24.50,
    changePercent: 0.90,
    dayHigh: 2765.00,
    dayLow: 2735.00,
    volume: 1250000,
    marketCap: 1850000000000,
    pe: 23.45,
    pb: 1.85,
    dividend: 8.00,
    beta: 1.25,
    rsi: 65.2,
    macd: 12.45,
    sma20: 2690.00,
    ema12: 2735.00,
    atr: 45.60,
    support: 2700.00,
    resistance: 2780.00,
  };

  const chartData = {
    labels: ['9:15', '10:00', '11:00', '12:00', '13:00', '14:00', '15:30'],
    datasets: [
      {
        data: [2725, 2735, 2750, 2740, 2760, 2745, 2750],
        color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
        strokeWidth: 2,
      },
    ],
  };

  const volumeData = {
    labels: ['9:15', '10:00', '11:00', '12:00', '13:00', '14:00', '15:30'],
    datasets: [
      {
        data: [150000, 180000, 220000, 195000, 165000, 175000, 125000],
      },
    ],
  };

  const newsData = [
    {
      id: 1,
      title: 'Reliance reports strong Q3 results',
      summary: 'Company beats earnings expectations with robust performance across all segments.',
      time: '2 hours ago',
      impact: 'positive',
    },
    {
      id: 2,
      title: 'Oil prices impact on Reliance',
      summary: 'Global crude prices show moderate impact on refining margins.',
      time: '4 hours ago',
      impact: 'neutral',
    },
    {
      id: 3,
      title: 'New partnership announced',
      summary: 'Strategic alliance with tech giant for digital initiatives.',
      time: '1 day ago',
      impact: 'positive',
    },
  ];

  const analysisData = {
    consensus: 'BUY',
    targetPrice: 2900.00,
    upside: 5.45,
    analysts: 12,
    strongBuy: 7,
    buy: 3,
    hold: 2,
    sell: 0,
    strongSell: 0,
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      minimumFractionDigits: 2,
    }).format(amount);
  };

  const formatLargeNumber = (num) => {
    if (num >= 1e12) return `${(num / 1e12).toFixed(2)}T`;
    if (num >= 1e9) return `${(num / 1e9).toFixed(2)}B`;
    if (num >= 1e7) return `${(num / 1e7).toFixed(2)}Cr`;
    if (num >= 1e5) return `${(num / 1e5).toFixed(2)}L`;
    return num.toString();
  };

  const getChangeColor = (change) => {
    return change >= 0 ? '#10b981' : '#ef4444';
  };

  const getConsensusColor = (consensus) => {
    switch (consensus.toLowerCase()) {
      case 'strong buy': return '#10b981';
      case 'buy': return '#34d399';
      case 'hold': return '#f59e0b';
      case 'sell': return '#f87171';
      case 'strong sell': return '#ef4444';
      default: return '#6b7280';
    }
  };

  const tabs = [
    { key: 'overview', label: 'Overview', icon: 'dashboard' },
    { key: 'charts', label: 'Charts', icon: 'show-chart' },
    { key: 'analysis', label: 'Analysis', icon: 'assessment' },
    { key: 'news', label: 'News', icon: 'article' },
  ];

  const chartConfig = {
    backgroundGradientFrom: '#fff',
    backgroundGradientTo: '#fff',
    color: (opacity = 1) => `rgba(99, 102, 241, ${opacity})`,
    strokeWidth: 2,
    barPercentage: 0.7,
    useShadowColorFromDataset: false,
    decimalPlaces: 0,
  };

  return (
    <ScrollView style={styles.container}>
      {/* Header */}
      <View style={styles.header}>
        <TouchableOpacity onPress={() => navigation.goBack()}>
          <Icon name="arrow-back" size={24} color="#1f2937" />
        </TouchableOpacity>
        <View style={styles.headerInfo}>
          <Text style={styles.stockSymbol}>{stockData.symbol}</Text>
          <Text style={styles.stockName}>{stockData.name}</Text>
        </View>
        <TouchableOpacity 
          onPress={() => setIsFollowing(!isFollowing)}
          style={styles.followButton}
        >
          <Icon 
            name={isFollowing ? 'favorite' : 'favorite-border'} 
            size={24} 
            color={isFollowing ? '#ef4444' : '#6b7280'} 
          />
        </TouchableOpacity>
      </View>

      {/* Price Card */}
      <Card style={styles.card}>
        <Card.Content>
          <View style={styles.priceHeader}>
            <View>
              <Text style={styles.currentPrice}>
                {formatCurrency(stockData.currentPrice)}
              </Text>
              <Text style={[
                styles.priceChange,
                { color: getChangeColor(stockData.change) }
              ]}>
                {stockData.change >= 0 ? '+' : ''}{stockData.change} 
                ({stockData.changePercent >= 0 ? '+' : ''}{stockData.changePercent}%)
              </Text>
            </View>
            <View style={styles.dayRange}>
              <View style={styles.rangeItem}>
                <Text style={styles.rangeLabel}>Day High</Text>
                <Text style={styles.rangeValue}>{formatCurrency(stockData.dayHigh)}</Text>
              </View>
              <View style={styles.rangeItem}>
                <Text style={styles.rangeLabel}>Day Low</Text>
                <Text style={styles.rangeValue}>{formatCurrency(stockData.dayLow)}</Text>
              </View>
            </View>
          </View>
          
          <View style={styles.volumeInfo}>
            <View style={styles.volumeItem}>
              <Text style={styles.volumeLabel}>Volume</Text>
              <Text style={styles.volumeValue}>{stockData.volume.toLocaleString()}</Text>
            </View>
            <View style={styles.volumeItem}>
              <Text style={styles.volumeLabel}>Market Cap</Text>
              <Text style={styles.volumeValue}>₹{formatLargeNumber(stockData.marketCap)}</Text>
            </View>
          </View>
        </Card.Content>
      </Card>

      {/* Tabs */}
      <View style={styles.tabsContainer}>
        {tabs.map((tab) => (
          <TouchableOpacity
            key={tab.key}
            style={[
              styles.tabButton,
              selectedTab === tab.key && styles.activeTabButton
            ]}
            onPress={() => setSelectedTab(tab.key)}
          >
            <Icon 
              name={tab.icon} 
              size={18} 
              color={selectedTab === tab.key ? '#6366f1' : '#6b7280'} 
            />
            <Text style={[
              styles.tabText,
              selectedTab === tab.key && styles.activeTabText
            ]}>
              {tab.label}
            </Text>
          </TouchableOpacity>
        ))}
      </View>

      {/* Tab Content */}
      {selectedTab === 'overview' && (
        <View>
          {/* Key Metrics */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.sectionTitle}>Key Metrics</Title>
              <View style={styles.metricsGrid}>
                <View style={styles.metricItem}>
                  <Text style={styles.metricLabel}>P/E Ratio</Text>
                  <Text style={styles.metricValue}>{stockData.pe}</Text>
                </View>
                <View style={styles.metricItem}>
                  <Text style={styles.metricLabel}>P/B Ratio</Text>
                  <Text style={styles.metricValue}>{stockData.pb}</Text>
                </View>
                <View style={styles.metricItem}>
                  <Text style={styles.metricLabel}>Dividend</Text>
                  <Text style={styles.metricValue}>{formatCurrency(stockData.dividend)}</Text>
                </View>
                <View style={styles.metricItem}>
                  <Text style={styles.metricLabel}>Beta</Text>
                  <Text style={styles.metricValue}>{stockData.beta}</Text>
                </View>
              </View>
            </Card.Content>
          </Card>

          {/* Technical Indicators */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.sectionTitle}>Technical Indicators</Title>
              <View style={styles.indicatorsGrid}>
                <View style={styles.indicatorItem}>
                  <Text style={styles.indicatorLabel}>RSI (14)</Text>
                  <Text style={[
                    styles.indicatorValue,
                    { color: stockData.rsi > 70 ? '#ef4444' : stockData.rsi < 30 ? '#10b981' : '#6b7280' }
                  ]}>
                    {stockData.rsi}
                  </Text>
                </View>
                <View style={styles.indicatorItem}>
                  <Text style={styles.indicatorLabel}>MACD</Text>
                  <Text style={styles.indicatorValue}>{stockData.macd}</Text>
                </View>
                <View style={styles.indicatorItem}>
                  <Text style={styles.indicatorLabel}>SMA (20)</Text>
                  <Text style={styles.indicatorValue}>{formatCurrency(stockData.sma20)}</Text>
                </View>
                <View style={styles.indicatorItem}>
                  <Text style={styles.indicatorLabel}>ATR (14)</Text>
                  <Text style={styles.indicatorValue}>{stockData.atr}</Text>
                </View>
              </View>
              
              <View style={styles.supportResistance}>
                <View style={styles.levelItem}>
                  <Text style={styles.levelLabel}>Support</Text>
                  <Text style={styles.levelValue}>{formatCurrency(stockData.support)}</Text>
                </View>
                <View style={styles.levelItem}>
                  <Text style={styles.levelLabel}>Resistance</Text>
                  <Text style={styles.levelValue}>{formatCurrency(stockData.resistance)}</Text>
                </View>
              </View>
            </Card.Content>
          </Card>
        </View>
      )}

      {selectedTab === 'charts' && (
        <View>
          {/* Price Chart */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.sectionTitle}>Intraday Price Chart</Title>
              <LineChart
                data={chartData}
                width={screenWidth - 32}
                height={250}
                chartConfig={chartConfig}
                bezier
                style={styles.chart}
                withInnerLines={false}
                withDots={true}
              />
            </Card.Content>
          </Card>

          {/* Volume Chart */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.sectionTitle}>Volume</Title>
              <BarChart
                data={volumeData}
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
        </View>
      )}

      {selectedTab === 'analysis' && (
        <View>
          {/* Consensus */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.sectionTitle}>Analyst Consensus</Title>
              <View style={styles.consensusHeader}>
                <Surface style={[
                  styles.consensusBadge,
                  { backgroundColor: getConsensusColor(analysisData.consensus) }
                ]}>
                  <Text style={styles.consensusText}>{analysisData.consensus}</Text>
                </Surface>
                <View style={styles.targetPrice}>
                  <Text style={styles.targetLabel}>Target Price</Text>
                  <Text style={styles.targetValue}>{formatCurrency(analysisData.targetPrice)}</Text>
                  <Text style={styles.upsideValue}>+{analysisData.upside}%</Text>
                </View>
              </View>
              
              <View style={styles.analystBreakdown}>
                <Text style={styles.breakdownLabel}>Analyst Breakdown ({analysisData.analysts} analysts)</Text>
                <View style={styles.breakdownBars}>
                  <View style={styles.breakdownItem}>
                    <Text style={styles.breakdownText}>Strong Buy</Text>
                    <Text style={styles.breakdownValue}>{analysisData.strongBuy}</Text>
                  </View>
                  <View style={styles.breakdownItem}>
                    <Text style={styles.breakdownText}>Buy</Text>
                    <Text style={styles.breakdownValue}>{analysisData.buy}</Text>
                  </View>
                  <View style={styles.breakdownItem}>
                    <Text style={styles.breakdownText}>Hold</Text>
                    <Text style={styles.breakdownValue}>{analysisData.hold}</Text>
                  </View>
                  <View style={styles.breakdownItem}>
                    <Text style={styles.breakdownText}>Sell</Text>
                    <Text style={styles.breakdownValue}>{analysisData.sell}</Text>
                  </View>
                </View>
              </View>
            </Card.Content>
          </Card>
        </View>
      )}

      {selectedTab === 'news' && (
        <View>
          {/* News Feed */}
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.sectionTitle}>Latest News</Title>
              {newsData.map((news) => (
                <View key={news.id} style={styles.newsItem}>
                  <View style={styles.newsHeader}>
                    <Text style={styles.newsTitle}>{news.title}</Text>
                    <Chip
                      mode="outlined"
                      style={[
                        styles.newsChip,
                        { 
                          borderColor: news.impact === 'positive' ? '#10b981' : 
                                      news.impact === 'negative' ? '#ef4444' : '#6b7280',
                          backgroundColor: 'transparent'
                        }
                      ]}
                    >
                      {news.impact}
                    </Chip>
                  </View>
                  <Text style={styles.newsSummary}>{news.summary}</Text>
                  <Text style={styles.newsTime}>{news.time}</Text>
                </View>
              ))}
            </Card.Content>
          </Card>
        </View>
      )}

      {/* Action Buttons */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.sectionTitle}>Quick Actions</Title>
          <View style={styles.actionButtons}>
            <Button
              mode="contained"
              onPress={() => {}}
              style={styles.actionButton}
              icon="add-circle"
            >
              Add to Portfolio
            </Button>
            
            <Button
              mode="outlined"
              onPress={() => {}}
              style={styles.actionButton}
              icon="notifications"
            >
              Set Alert
            </Button>
            
            <Button
              mode="outlined"
              onPress={() => {}}
              style={styles.actionButton}
              icon="assessment"
            >
              Backtest Strategy
            </Button>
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
    alignItems: 'center',
    padding: 16,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
  },
  headerInfo: {
    flex: 1,
    marginLeft: 16,
  },
  stockSymbol: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  stockName: {
    fontSize: 14,
    color: '#6b7280',
    marginTop: 2,
  },
  followButton: {
    padding: 8,
  },
  card: {
    margin: 16,
    elevation: 3,
    borderRadius: 12,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 16,
  },
  priceHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 16,
  },
  currentPrice: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  priceChange: {
    fontSize: 16,
    fontWeight: '600',
    marginTop: 4,
  },
  dayRange: {
    flexDirection: 'row',
    gap: 16,
  },
  rangeItem: {
    alignItems: 'center',
  },
  rangeLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  rangeValue: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
  },
  volumeInfo: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    paddingTop: 16,
    borderTopWidth: 1,
    borderTopColor: '#f3f4f6',
  },
  volumeItem: {
    alignItems: 'center',
  },
  volumeLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  volumeValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  tabsContainer: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    marginHorizontal: 16,
    borderRadius: 12,
    marginBottom: 16,
    elevation: 2,
  },
  tabButton: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 12,
    gap: 4,
  },
  activeTabButton: {
    backgroundColor: '#f3f4f6',
  },
  tabText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#6b7280',
  },
  activeTabText: {
    color: '#6366f1',
  },
  metricsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 16,
  },
  metricItem: {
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
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  indicatorsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 16,
    marginBottom: 16,
  },
  indicatorItem: {
    flex: 1,
    minWidth: '40%',
    backgroundColor: '#f9fafb',
    padding: 12,
    borderRadius: 8,
  },
  indicatorLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  indicatorValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  supportResistance: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    paddingTop: 16,
    borderTopWidth: 1,
    borderTopColor: '#f3f4f6',
  },
  levelItem: {
    alignItems: 'center',
  },
  levelLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginBottom: 4,
  },
  levelValue: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  chart: {
    marginVertical: 8,
    borderRadius: 8,
  },
  consensusHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  consensusBadge: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
  },
  consensusText: {
    color: '#fff',
    fontWeight: 'bold',
    fontSize: 16,
  },
  targetPrice: {
    alignItems: 'flex-end',
  },
  targetLabel: {
    fontSize: 12,
    color: '#6b7280',
  },
  targetValue: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  upsideValue: {
    fontSize: 12,
    color: '#10b981',
    fontWeight: '600',
  },
  analystBreakdown: {
    marginTop: 16,
    paddingTop: 16,
    borderTopWidth: 1,
    borderTopColor: '#f3f4f6',
  },
  breakdownLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 12,
  },
  breakdownBars: {
    gap: 8,
  },
  breakdownItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  breakdownText: {
    fontSize: 12,
    color: '#6b7280',
  },
  breakdownValue: {
    fontSize: 12,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  newsItem: {
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#f3f4f6',
  },
  newsHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 8,
  },
  newsTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1f2937',
    flex: 1,
    marginRight: 8,
  },
  newsChip: {
    height: 24,
  },
  newsSummary: {
    fontSize: 12,
    color: '#6b7280',
    lineHeight: 16,
    marginBottom: 8,
  },
  newsTime: {
    fontSize: 10,
    color: '#9ca3af',
  },
  actionButtons: {
    flexDirection: 'row',
    gap: 8,
  },
  actionButton: {
    flex: 1,
  },
});

export default StockDetailScreen;
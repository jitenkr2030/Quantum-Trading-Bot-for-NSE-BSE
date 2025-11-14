import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  Alert,
  Switch,
  TextInput,
} from 'react-native';
import { 
  Card, 
  Title, 
  Button, 
  Surface, 
  Chip, 
  FAB, 
  List,
  Divider 
} from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import Modal from 'react-native-modal';
import DateTimePicker from '@react-native-community/datetimepicker';

const AlertsScreen = ({ navigation }) => {
  const [alerts, setAlerts] = useState([
    {
      id: '1',
      symbol: 'RELIANCE.NS',
      type: 'price',
      condition: 'above',
      value: 2800,
      current: 2750,
      isActive: true,
      triggered: false,
      createdAt: '2024-01-15T10:30:00Z',
      message: 'RELIANCE above ₹2,800'
    },
    {
      id: '2',
      symbol: 'TCS.NS',
      type: 'rsi',
      condition: 'below',
      value: 30,
      current: 45,
      isActive: true,
      triggered: false,
      createdAt: '2024-01-15T09:15:00Z',
      message: 'TCS RSI below 30'
    },
    {
      id: '3',
      symbol: 'HDFCBANK.NS',
      type: 'volume',
      condition: 'above',
      value: 2000000,
      current: 1800000,
      isActive: false,
      triggered: false,
      createdAt: '2024-01-14T14:20:00Z',
      message: 'HDFC Bank volume above 2M'
    },
    {
      id: '4',
      symbol: 'INFY.NS',
      type: 'price',
      condition: 'below',
      value: 1400,
      current: 1425,
      isActive: true,
      triggered: true,
      triggeredAt: '2024-01-15T11:45:00Z',
      createdAt: '2024-01-15T08:00:00Z',
      message: 'INFY below ₹1,400'
    }
  ]);

  const [isModalVisible, setIsModalVisible] = useState(false);
  const [selectedAlertType, setSelectedAlertType] = useState('price');
  const [alertSymbol, setAlertSymbol] = useState('');
  const [alertCondition, setAlertCondition] = useState('above');
  const [alertValue, setAlertValue] = useState('');
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [expiryDate, setExpiryDate] = useState(new Date(Date.now() + 7 * 24 * 60 * 60 * 1000));

  const alertTypes = [
    { value: 'price', label: 'Price Alert', icon: 'attach-money' },
    { value: 'rsi', label: 'RSI Alert', icon: 'timeline' },
    { value: 'volume', label: 'Volume Alert', icon: 'bar-chart' },
    { value: 'macd', label: 'MACD Alert', icon: 'trending-up' },
    { value: 'quantum', label: 'Quantum Signal', icon: 'psychology' },
  ];

  const conditions = [
    { value: 'above', label: 'Above', symbol: '>' },
    { value: 'below', label: 'Below', symbol: '<' },
    { value: 'equal', label: 'Equal', symbol: '=' },
  ];

  const stocks = [
    'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 
    'ICICIBANK.NS', 'ITC.NS', 'SBIN.NS', 'BHARTIARTL.NS'
  ];

  const toggleAlert = (alertId) => {
    setAlerts(alerts.map(alert => 
      alert.id === alertId 
        ? { ...alert, isActive: !alert.isActive }
        : alert
    ));
  };

  const deleteAlert = (alertId) => {
    Alert.alert(
      'Delete Alert',
      'Are you sure you want to delete this alert?',
      [
        { text: 'Cancel', style: 'cancel' },
        { 
          text: 'Delete', 
          style: 'destructive',
          onPress: () => setAlerts(alerts.filter(alert => alert.id !== alertId))
        }
      ]
    );
  };

  const createAlert = () => {
    if (!alertSymbol || !alertValue) {
      Alert.alert('Error', 'Please fill all fields');
      return;
    }

    const newAlert = {
      id: Date.now().toString(),
      symbol: alertSymbol,
      type: selectedAlertType,
      condition: alertCondition,
      value: parseFloat(alertValue),
      current: 0,
      isActive: true,
      triggered: false,
      createdAt: new Date().toISOString(),
      message: `${alertSymbol} ${alertCondition} ${alertValue}`
    };

    setAlerts([...alerts, newAlert]);
    setIsModalVisible(false);
    resetForm();
    Alert.alert('Success', 'Alert created successfully');
  };

  const resetForm = () => {
    setAlertSymbol('');
    setAlertValue('');
    setSelectedAlertType('price');
    setAlertCondition('above');
  };

  const getAlertIcon = (type) => {
    const alertType = alertTypes.find(t => t.value === type);
    return alertType?.icon || 'notifications';
  };

  const getAlertColor = (alert) => {
    if (alert.triggered) return '#10b981';
    if (!alert.isActive) return '#9ca3af';
    return '#6366f1';
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-IN', {
      day: 'numeric',
      month: 'short',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const activeAlerts = alerts.filter(alert => alert.isActive);
  const triggeredAlerts = alerts.filter(alert => alert.triggered);

  return (
    <View style={styles.container}>
      <ScrollView style={styles.scrollContainer}>
        {/* Alert Summary */}
        <Card style={styles.card}>
          <Card.Content>
            <View style={styles.summaryContainer}>
              <View style={styles.summaryItem}>
                <Text style={styles.summaryValue}>{activeAlerts.length}</Text>
                <Text style={styles.summaryLabel}>Active Alerts</Text>
              </View>
              <View style={styles.summaryItem}>
                <Text style={styles.summaryValue}>{triggeredAlerts.length}</Text>
                <Text style={styles.summaryLabel}>Triggered</Text>
              </View>
              <View style={styles.summaryItem}>
                <Text style={styles.summaryValue}>{alerts.length}</Text>
                <Text style={styles.summaryLabel}>Total</Text>
              </View>
            </View>
          </Card.Content>
        </Card>

        {/* Quick Actions */}
        <Card style={styles.card}>
          <Card.Content>
            <Title style={styles.cardTitle}>Quick Setup</Title>
            <View style={styles.quickActions}>
              <Chip
                mode="outlined"
                onPress={() => {
                  setSelectedAlertType('price');
                  setIsModalVisible(true);
                }}
                style={styles.quickChip}
              >
                <Icon name="attach-money" size={16} />
                <Text style={styles.quickChipText}>Price Alert</Text>
              </Chip>
              
              <Chip
                mode="outlined"
                onPress={() => {
                  setSelectedAlertType('rsi');
                  setIsModalVisible(true);
                }}
                style={styles.quickChip}
              >
                <Icon name="timeline" size={16} />
                <Text style={styles.quickChipText}>RSI Alert</Text>
              </Chip>
              
              <Chip
                mode="outlined"
                onPress={() => {
                  setSelectedAlertType('quantum');
                  setIsModalVisible(true);
                }}
                style={styles.quickChip}
              >
                <Icon name="psychology" size={16} />
                <Text style={styles.quickChipText}>Quantum Signal</Text>
              </Chip>
            </View>
          </Card.Content>
        </Card>

        {/* Active Alerts */}
        {activeAlerts.length > 0 && (
          <Card style={styles.card}>
            <Card.Content>
              <Title style={styles.cardTitle}>Active Alerts</Title>
              {activeAlerts.map((alert) => (
                <View key={alert.id}>
                  <List.Item
                    title={alert.message}
                    description={`Created: ${formatDate(alert.createdAt)}`}
                    left={() => (
                      <List.Icon 
                        icon={getAlertIcon(alert.type)} 
                        color={getAlertColor(alert)}
                      />
                    )}
                    right={() => (
                      <View style={styles.alertActions}>
                        <Switch
                          value={alert.isActive}
                          onValueChange={() => toggleAlert(alert.id)}
                          trackColor={{ false: '#d1d5db', true: '#c7d2fe' }}
                          thumbColor={alert.isActive ? '#6366f1' : '#f9fafb'}
                        />
                        <TouchableOpacity
                          onPress={() => deleteAlert(alert.id)}
                          style={styles.deleteButton}
                        >
                          <Icon name="delete" size={20} color="#ef4444" />
                        </TouchableOpacity>
                      </View>
                    )}
                    titleStyle={[styles.alertTitle, { color: getAlertColor(alert) }]}
                  />
                  <Divider />
                </View>
              ))}
            </Card.Content>
          </Card>
        )}

        {/* Triggered Alerts */}
        {triggeredAlerts.length > 0 && (
          <Card style={styles.card}>
            <Card.Content>
              <Title style={[styles.cardTitle, { color: '#10b981' }]}>
                Recently Triggered
              </Title>
              {triggeredAlerts.slice(0, 3).map((alert) => (
                <View key={alert.id}>
                  <List.Item
                    title={alert.message}
                    description={`Triggered: ${formatDate(alert.triggeredAt)}`}
                    left={() => (
                      <List.Icon 
                        icon="check-circle" 
                        color="#10b981"
                      />
                    )}
                    right={() => (
                      <TouchableOpacity
                        onPress={() => deleteAlert(alert.id)}
                        style={styles.deleteButton}
                      >
                        <Icon name="delete" size={20} color="#ef4444" />
                      </TouchableOpacity>
                    )}
                    titleStyle={[styles.alertTitle, { color: '#10b981' }]}
                  />
                  <Divider />
                </View>
              ))}
            </Card.Content>
          </Card>
        )}

        {/* All Alerts */}
        <Card style={styles.card}>
          <Card.Content>
            <Title style={styles.cardTitle}>All Alerts</Title>
            {alerts.map((alert) => (
              <View key={alert.id}>
                <List.Item
                  title={alert.message}
                  description={`${alert.symbol} • ${alert.type.toUpperCase()}`}
                  left={() => (
                    <List.Icon 
                      icon={getAlertIcon(alert.type)} 
                      color={getAlertColor(alert)}
                    />
                  )}
                  right={() => (
                    <View style={styles.alertActions}>
                      <Switch
                        value={alert.isActive}
                        onValueChange={() => toggleAlert(alert.id)}
                        trackColor={{ false: '#d1d5db', true: '#c7d2fe' }}
                        thumbColor={alert.isActive ? '#6366f1' : '#f9fafb'}
                      />
                      <TouchableOpacity
                        onPress={() => deleteAlert(alert.id)}
                        style={styles.deleteButton}
                      >
                        <Icon name="delete" size={20} color="#ef4444" />
                      </TouchableOpacity>
                    </View>
                  )}
                  titleStyle={[styles.alertTitle, { color: getAlertColor(alert) }]}
                />
                <Divider />
              </View>
            ))}
          </Card.Content>
        </Card>
      </ScrollView>

      {/* Floating Action Button */}
      <FAB
        icon="add"
        style={styles.fab}
        onPress={() => setIsModalVisible(true)}
      />

      {/* Create Alert Modal */}
      <Modal
        isVisible={isModalVisible}
        onBackdropPress={() => {
          setIsModalVisible(false);
          resetForm();
        }}
        style={styles.modal}
      >
        <View style={styles.modalContent}>
          <Title style={styles.modalTitle}>Create New Alert</Title>
          
          {/* Alert Type */}
          <Text style={styles.fieldLabel}>Alert Type</Text>
          <View style={styles.typeContainer}>
            {alertTypes.map((type) => (
              <Chip
                key={type.value}
                selected={selectedAlertType === type.value}
                onPress={() => setSelectedAlertType(type.value)}
                style={[
                  styles.typeChip,
                  selectedAlertType === type.value && styles.selectedTypeChip
                ]}
                selectedColor="#fff"
              >
                <Icon name={type.icon} size={16} />
                <Text style={styles.typeChipText}>{type.label}</Text>
              </Chip>
            ))}
          </View>

          {/* Stock Symbol */}
          <Text style={styles.fieldLabel}>Stock Symbol</Text>
          <View style={styles.symbolContainer}>
            {stocks.slice(0, 4).map((stock) => (
              <Chip
                key={stock}
                selected={alertSymbol === stock}
                onPress={() => setAlertSymbol(stock)}
                style={[
                  styles.symbolChip,
                  alertSymbol === stock && styles.selectedSymbolChip
                ]}
                selectedColor="#fff"
              >
                {stock.split('.')[0]}
              </Chip>
            ))}
          </View>
          <TextInput
            style={styles.textInput}
            placeholder="Or enter custom symbol..."
            value={alertSymbol}
            onChangeText={setAlertSymbol}
          />

          {/* Condition */}
          <Text style={styles.fieldLabel}>Condition</Text>
          <View style={styles.conditionContainer}>
            {conditions.map((condition) => (
              <Chip
                key={condition.value}
                selected={alertCondition === condition.value}
                onPress={() => setAlertCondition(condition.value)}
                style={[
                  styles.conditionChip,
                  alertCondition === condition.value && styles.selectedConditionChip
                ]}
                selectedColor="#fff"
              >
                {condition.symbol} {condition.label}
              </Chip>
            ))}
          </View>

          {/* Value */}
          <Text style={styles.fieldLabel}>Value</Text>
          <TextInput
            style={styles.textInput}
            placeholder="Enter threshold value..."
            value={alertValue}
            onChangeText={setAlertValue}
            keyboardType="numeric"
          />

          {/* Buttons */}
          <View style={styles.modalButtons}>
            <Button
              mode="outlined"
              onPress={() => {
                setIsModalVisible(false);
                resetForm();
              }}
              style={styles.modalButton}
            >
              Cancel
            </Button>
            <Button
              mode="contained"
              onPress={createAlert}
              style={styles.modalButton}
            >
              Create Alert
            </Button>
          </View>
        </View>
      </Modal>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  scrollContainer: {
    flex: 1,
    paddingBottom: 80, // Space for FAB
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
  summaryContainer: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  summaryItem: {
    alignItems: 'center',
  },
  summaryValue: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  summaryLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 4,
  },
  quickActions: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  quickChip: {
    margin: 4,
  },
  quickChipText: {
    marginLeft: 8,
  },
  alertActions: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  deleteButton: {
    padding: 8,
  },
  alertTitle: {
    fontSize: 16,
    fontWeight: '600',
  },
  fab: {
    position: 'absolute',
    margin: 16,
    right: 0,
    bottom: 0,
    backgroundColor: '#6366f1',
  },
  modal: {
    margin: 0,
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: '#fff',
    padding: 24,
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    maxHeight: '90%',
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 20,
    textAlign: 'center',
  },
  fieldLabel: {
    fontSize: 16,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 8,
    marginTop: 16,
  },
  typeContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  typeChip: {
    margin: 4,
  },
  selectedTypeChip: {
    backgroundColor: '#6366f1',
  },
  typeChipText: {
    marginLeft: 8,
  },
  symbolContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginBottom: 8,
  },
  symbolChip: {
    margin: 4,
  },
  selectedSymbolChip: {
    backgroundColor: '#10b981',
  },
  textInput: {
    borderWidth: 1,
    borderColor: '#d1d5db',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    marginBottom: 8,
  },
  conditionContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  conditionChip: {
    margin: 4,
  },
  selectedConditionChip: {
    backgroundColor: '#f59e0b',
  },
  modalButtons: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginTop: 24,
  },
  modalButton: {
    flex: 1,
    marginHorizontal: 8,
  },
});

export default AlertsScreen;
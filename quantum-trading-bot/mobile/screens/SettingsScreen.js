import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  TouchableOpacity,
} from 'react-native';
import { 
  Card, 
  Title, 
  Button, 
  Surface, 
  List,
  Switch,
  Slider,
} from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';

const SettingsScreen = ({ navigation }) => {
  const [settings, setSettings] = useState({
    notifications: {
      priceAlerts: true,
      portfolioUpdates: true,
      marketNews: false,
      quantumSignals: true,
      soundEnabled: true,
      vibrationEnabled: true,
    },
    trading: {
      autoTrading: false,
      riskLevel: 0.5,
      maxPositionSize: 100000,
      stopLossPercent: 5.0,
      takeProfitPercent: 10.0,
    },
    display: {
      theme: 'light',
      currency: 'INR',
      decimalPlaces: 2,
      showAdvancedCharts: true,
      compactView: false,
    },
    data: {
      refreshInterval: 30,
      cacheData: true,
      offlineMode: false,
      exportData: false,
    },
    security: {
      biometricLogin: true,
      sessionTimeout: 30,
      encryptedStorage: true,
      twoFactorAuth: false,
    },
  });

  const updateSettings = (category, key, value) => {
    setSettings(prev => ({
      ...prev,
      [category]: {
        ...prev[category],
        [key]: value,
      }
    }));
  };

  const resetToDefaults = () => {
    Alert.alert(
      'Reset Settings',
      'Are you sure you want to reset all settings to defaults?',
      [
        { text: 'Cancel', style: 'cancel' },
        { 
          text: 'Reset', 
          style: 'destructive',
          onPress: () => {
            // Reset logic here
          }
        }
      ]
    );
  };

  const exportSettings = () => {
    // Export settings logic
    Alert.alert('Success', 'Settings exported successfully');
  };

  const themeOptions = [
    { value: 'light', label: 'Light Theme', icon: 'light-mode' },
    { value: 'dark', label: 'Dark Theme', icon: 'dark-mode' },
    { value: 'auto', label: 'System Default', icon: 'phone-android' },
  ];

  const currencyOptions = [
    { value: 'INR', label: 'Indian Rupee (₹)', icon: 'attach-money' },
    { value: 'USD', label: 'US Dollar ($)', icon: 'attach-money' },
    { value: 'EUR', label: 'Euro (€)', icon: 'attach-money' },
  ];

  return (
    <ScrollView style={styles.container}>
      {/* Profile Section */}
      <Card style={styles.card}>
        <Card.Content>
          <View style={styles.profileHeader}>
            <Surface style={styles.avatar}>
              <Icon name="person" size={40} color="#6366f1" />
            </Surface>
            <View style={styles.profileInfo}>
              <Text style={styles.profileName}>Trading Bot User</Text>
              <Text style={styles.profileEmail}>user@quantumtrading.com</Text>
              <Text style={styles.profilePlan}>Pro Plan</Text>
            </View>
            <Icon name="edit" size={20} color="#6b7280" />
          </View>
        </Card.Content>
      </Card>

      {/* Notification Settings */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Notifications</Title>
          
          <List.Item
            title="Price Alerts"
            description="Get notified when stock prices hit your targets"
            left={() => <List.Icon icon="notifications" color="#6366f1" />}
            right={() => (
              <Switch
                value={settings.notifications.priceAlerts}
                onValueChange={(value) => updateSettings('notifications', 'priceAlerts', value)}
              />
            )}
          />
          
          <List.Item
            title="Portfolio Updates"
            description="Daily portfolio performance updates"
            left={() => <List.Icon icon="account-balance-wallet" color="#10b981" />}
            right={() => (
              <Switch
                value={settings.notifications.portfolioUpdates}
                onValueChange={(value) => updateSettings('notifications', 'portfolioUpdates', value)}
              />
            )}
          />
          
          <List.Item
            title="Market News"
            description="Important market news and updates"
            left={() => <List.Icon icon="article" color="#f59e0b" />}
            right={() => (
              <Switch
                value={settings.notifications.marketNews}
                onValueChange={(value) => updateSettings('notifications', 'marketNews', value)}
              />
            )}
          />
          
          <List.Item
            title="Quantum Signals"
            description="AI-powered trading signals"
            left={() => <List.Icon icon="psychology" color="#8b5cf6" />}
            right={() => (
              <Switch
                value={settings.notifications.quantumSignals}
                onValueChange={(value) => updateSettings('notifications', 'quantumSignals', value)}
              />
            )}
          />

          <List.Item
            title="Sound Notifications"
            description="Play sound with notifications"
            left={() => <List.Icon icon="volume-up" color="#ef4444" />}
            right={() => (
              <Switch
                value={settings.notifications.soundEnabled}
                onValueChange={(value) => updateSettings('notifications', 'soundEnabled', value)}
              />
            )}
          />

          <List.Item
            title="Vibration"
            description="Vibrate device for notifications"
            left={() => <List.Icon icon="vibration" color="#06b6d4" />}
            right={() => (
              <Switch
                value={settings.notifications.vibrationEnabled}
                onValueChange={(value) => updateSettings('notifications', 'vibrationEnabled', value)}
              />
            )}
          />
        </Card.Content>
      </Card>

      {/* Trading Settings */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Trading Settings</Title>
          
          <List.Item
            title="Auto Trading"
            description="Enable automated trading based on signals"
            left={() => <List.Icon icon="auto-awesome" color="#10b981" />}
            right={() => (
              <Switch
                value={settings.trading.autoTrading}
                onValueChange={(value) => updateSettings('trading', 'autoTrading', value)}
              />
            )}
          />

          <View style={styles.sliderContainer}>
            <Text style={styles.sliderLabel}>Risk Level</Text>
            <Slider
              value={settings.trading.riskLevel}
              onValueChange={(value) => updateSettings('trading', 'riskLevel', value)}
              minimumValue={0}
              maximumValue={1}
              step={0.1}
              style={styles.slider}
            />
            <Text style={styles.sliderValue}>
              {settings.trading.riskLevel < 0.3 ? 'Low' : 
               settings.trading.riskLevel < 0.7 ? 'Medium' : 'High'} Risk
            </Text>
          </View>

          <View style={styles.sliderContainer}>
            <Text style={styles.sliderLabel}>Stop Loss (%)</Text>
            <Slider
              value={settings.trading.stopLossPercent}
              onValueChange={(value) => updateSettings('trading', 'stopLossPercent', value)}
              minimumValue={1}
              maximumValue={15}
              step={0.5}
              style={styles.slider}
            />
            <Text style={styles.sliderValue}>{settings.trading.stopLossPercent}%</Text>
          </View>

          <View style={styles.sliderContainer}>
            <Text style={styles.sliderLabel}>Take Profit (%)</Text>
            <Slider
              value={settings.trading.takeProfitPercent}
              onValueChange={(value) => updateSettings('trading', 'takeProfitPercent', value)}
              minimumValue={2}
              maximumValue={25}
              step={0.5}
              style={styles.slider}
            />
            <Text style={styles.sliderValue}>{settings.trading.takeProfitPercent}%</Text>
          </View>
        </Card.Content>
      </Card>

      {/* Display Settings */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Display Settings</Title>
          
          <View style={styles.themeContainer}>
            <Text style={styles.sectionLabel}>Theme</Text>
            <View style={styles.themeOptions}>
              {themeOptions.map((option) => (
                <TouchableOpacity
                  key={option.value}
                  style={[
                    styles.themeOption,
                    settings.display.theme === option.value && styles.selectedThemeOption
                  ]}
                  onPress={() => updateSettings('display', 'theme', option.value)}
                >
                  <Icon 
                    name={option.icon} 
                    size={20} 
                    color={settings.display.theme === option.value ? '#fff' : '#6b7280'} 
                  />
                  <Text style={[
                    styles.themeOptionText,
                    settings.display.theme === option.value && styles.selectedThemeOptionText
                  ]}>
                    {option.label}
                  </Text>
                </TouchableOpacity>
              ))}
            </View>
          </View>

          <List.Item
            title="Advanced Charts"
            description="Show advanced charting tools"
            left={() => <List.Icon icon="show-chart" color="#6366f1" />}
            right={() => (
              <Switch
                value={settings.display.showAdvancedCharts}
                onValueChange={(value) => updateSettings('display', 'showAdvancedCharts', value)}
              />
            )}
          />

          <List.Item
            title="Compact View"
            description="Show more data in less space"
            left={() => <List.Icon icon="view-agenda" color="#f59e0b" />}
            right={() => (
              <Switch
                value={settings.display.compactView}
                onValueChange={(value) => updateSettings('display', 'compactView', value)}
              />
            )}
          />
        </Card.Content>
      </Card>

      {/* Data & Sync */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Data & Sync</Title>
          
          <View style={styles.sliderContainer}>
            <Text style={styles.sliderLabel}>Refresh Interval (seconds)</Text>
            <Slider
              value={settings.data.refreshInterval}
              onValueChange={(value) => updateSettings('data', 'refreshInterval', Math.round(value))}
              minimumValue={5}
              maximumValue={300}
              step={5}
              style={styles.slider}
            />
            <Text style={styles.sliderValue}>{settings.data.refreshInterval}s</Text>
          </View>

          <List.Item
            title="Cache Data"
            description="Store data locally for offline access"
            left={() => <List.Icon icon="storage" color="#06b6d4" />}
            right={() => (
              <Switch
                value={settings.data.cacheData}
                onValueChange={(value) => updateSettings('data', 'cacheData', value)}
              />
            )}
          />

          <List.Item
            title="Offline Mode"
            description="Work without internet connection"
            left={() => <List.Icon icon="wifi-off" color="#ef4444" />}
            right={() => (
              <Switch
                value={settings.data.offlineMode}
                onValueChange={(value) => updateSettings('data', 'offlineMode', value)}
              />
            )}
          />
        </Card.Content>
      </Card>

      {/* Security Settings */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Security Settings</Title>
          
          <List.Item
            title="Biometric Login"
            description="Use fingerprint or face ID"
            left={() => <List.Icon icon="fingerprint" color="#10b981" />}
            right={() => (
              <Switch
                value={settings.security.biometricLogin}
                onValueChange={(value) => updateSettings('security', 'biometricLogin', value)}
              />
            )}
          />

          <List.Item
            title="Encrypted Storage"
            description="Encrypt sensitive data on device"
            left={() => <List.Icon icon="security" color="#6366f1" />}
            right={() => (
              <Switch
                value={settings.security.encryptedStorage}
                onValueChange={(value) => updateSettings('security', 'encryptedStorage', value)}
              />
            )}
          />

          <List.Item
            title="Two-Factor Authentication"
            description="Add extra layer of security"
            left={() => <List.Icon icon="verified-user" color="#f59e0b" />}
            right={() => (
              <Switch
                value={settings.security.twoFactorAuth}
                onValueChange={(value) => updateSettings('security', 'twoFactorAuth', value)}
              />
            )}
          />

          <View style={styles.sliderContainer}>
            <Text style={styles.sliderLabel}>Session Timeout (minutes)</Text>
            <Slider
              value={settings.security.sessionTimeout}
              onValueChange={(value) => updateSettings('security', 'sessionTimeout', Math.round(value))}
              minimumValue={5}
              maximumValue={120}
              step={5}
              style={styles.slider}
            />
            <Text style={styles.sliderValue}>{settings.security.sessionTimeout} minutes</Text>
          </View>
        </Card.Content>
      </Card>

      {/* Account Actions */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>Account</Title>
          
          <Button
            mode="outlined"
            onPress={() => {}}
            style={styles.actionButton}
            icon="backup"
          >
            Backup Settings
          </Button>
          
          <Button
            mode="outlined"
            onPress={exportSettings}
            style={styles.actionButton}
            icon="download"
          >
            Export Data
          </Button>
          
          <Button
            mode="outlined"
            onPress={() => navigation.navigate('Support')}
            style={styles.actionButton}
            icon="help"
          >
            Help & Support
          </Button>
          
          <Button
            mode="outlined"
            onPress={resetToDefaults}
            style={[styles.actionButton, styles.dangerButton]}
            icon="restore"
          >
            Reset to Defaults
          </Button>
          
          <Button
            mode="contained"
            onPress={() => {}}
            style={[styles.actionButton, styles.logoutButton]}
            icon="logout"
          >
            Log Out
          </Button>
        </Card.Content>
      </Card>

      {/* App Info */}
      <Card style={styles.card}>
        <Card.Content>
          <Title style={styles.cardTitle}>About</Title>
          <View style={styles.appInfo}>
            <Text style={styles.appName}>Quantum Trading Bot Mobile</Text>
            <Text style={styles.appVersion}>Version 1.0.0</Text>
            <Text style={styles.appDescription}>
              Professional AI-powered trading platform for NSE/BSE markets with quantum computing capabilities.
            </Text>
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
  profileHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 16,
  },
  avatar: {
    width: 60,
    height: 60,
    borderRadius: 30,
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 2,
  },
  profileInfo: {
    flex: 1,
  },
  profileName: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  profileEmail: {
    fontSize: 14,
    color: '#6b7280',
    marginTop: 2,
  },
  profilePlan: {
    fontSize: 12,
    color: '#10b981',
    fontWeight: '600',
    marginTop: 2,
  },
  sectionLabel: {
    fontSize: 16,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 12,
  },
  themeContainer: {
    marginBottom: 16,
  },
  themeOptions: {
    flexDirection: 'row',
    gap: 8,
  },
  themeOption: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    padding: 12,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#e5e7eb',
    backgroundColor: '#f9fafb',
  },
  selectedThemeOption: {
    backgroundColor: '#6366f1',
    borderColor: '#6366f1',
  },
  themeOptionText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#374151',
    marginLeft: 8,
  },
  selectedThemeOptionText: {
    color: '#fff',
  },
  sliderContainer: {
    marginBottom: 24,
  },
  sliderLabel: {
    fontSize: 14,
    fontWeight: '600',
    color: '#374151',
    marginBottom: 8,
  },
  slider: {
    marginBottom: 8,
  },
  sliderValue: {
    fontSize: 12,
    color: '#6b7280',
    textAlign: 'center',
  },
  actionButton: {
    marginTop: 8,
  },
  dangerButton: {
    borderColor: '#ef4444',
    color: '#ef4444',
  },
  logoutButton: {
    backgroundColor: '#ef4444',
    marginTop: 16,
  },
  appInfo: {
    alignItems: 'center',
  },
  appName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1f2937',
    marginBottom: 4,
  },
  appVersion: {
    fontSize: 14,
    color: '#6b7280',
    marginBottom: 12,
  },
  appDescription: {
    fontSize: 12,
    color: '#9ca3af',
    textAlign: 'center',
    lineHeight: 16,
  },
});

export default SettingsScreen;
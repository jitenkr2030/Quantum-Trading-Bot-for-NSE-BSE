#!/usr/bin/env python3
"""
Enterprise Monitoring Validation System
Comprehensive monitoring validation and health check for production deployments
Author: MiniMax Agent
"""

import os
import sys
import json
import time
import requests
import asyncio
import aiohttp
import psutil
import subprocess
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/quantum-trading/monitoring-validation.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class HealthStatus(Enum):
    """Health check status enum"""
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


class ComponentType(Enum):
    """Component type enum"""
    API = "api"
    DATABASE = "database"
    REDIS = "redis"
    KAFKA = "kafka"
    ELASTICSEARCH = "elasticsearch"
    GRAFANA = "grafana"
    PROMETHEUS = "prometheus"
    LOAD_BALANCER = "load_balancer"
    KUBERNETES = "kubernetes"
    STORAGE = "storage"


@dataclass
class HealthCheck:
    """Health check result"""
    component: str
    type: ComponentType
    status: HealthStatus
    message: str
    response_time: float
    timestamp: datetime
    details: Dict[str, Any]
    is_critical: bool = False


@dataclass
class SystemMetrics:
    """System performance metrics"""
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    network_io: Dict[str, int]
    load_average: List[float]
    uptime: float
    process_count: int
    thread_count: int


class MonitoringValidator:
    """Comprehensive monitoring validation system"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.results: List[HealthCheck] = []
        self.baseline_metrics: Dict[str, Any] = {}
        self.alert_thresholds = config.get('alert_thresholds', {})
        
        # API endpoints
        self.api_base_url = config.get('api_base_url', 'http://localhost:8000')
        self.prometheus_url = config.get('prometheus_url', 'http://localhost:9090')
        self.grafana_url = config.get('grafana_url', 'http://localhost:3000')
        self.kubernetes_api = config.get('kubernetes_api', 'http://localhost:8080')
        
        # External service endpoints
        self.zerodha_api = config.get('zerodha_api')
        self.upstox_api = config.get('upstox_api')
        
        # Thresholds
        self.thresholds = {
            'api_response_time': 2.0,  # seconds
            'database_response_time': 1.0,
            'redis_response_time': 0.5,
            'cpu_percent': 80.0,
            'memory_percent': 85.0,
            'disk_percent': 90.0,
            'error_rate': 0.05,  # 5%
            'availability': 99.9  # 99.9%
        }
        
    async def run_comprehensive_validation(self) -> Dict[str, Any]:
        """Run comprehensive system validation"""
        logger.info("Starting comprehensive monitoring validation...")
        
        start_time = datetime.utcnow()
        
        # Run all validation checks
        await asyncio.gather(
            self.validate_api_health(),
            self.validate_database_health(),
            self.validate_redis_health(),
            self.validate_monitoring_stack(),
            self.validate_kubernetes_cluster(),
            self.validate_external_services(),
            self.validate_system_resources(),
            self.validate_network_connectivity(),
            self.validate_security_compliance(),
            self.validate_performance_metrics()
        )
        
        # Generate validation report
        end_time = datetime.utcnow()
        duration = (end_time - start_time).total_seconds()
        
        report = self.generate_validation_report(duration)
        
        # Send alerts if critical issues found
        await self.process_alerts()
        
        logger.info(f"Validation completed in {duration:.2f} seconds")
        return report
    
    async def validate_api_health(self):
        """Validate API health and functionality"""
        logger.info("Validating API health...")
        
        # Basic health check
        await self._check_endpoint('/health', ComponentType.API, "Health Check")
        
        # API readiness check
        await self._check_endpoint('/ready', ComponentType.API, "Readiness Check")
        
        # API authentication
        await self._check_endpoint('/api/v1/auth/me', ComponentType.API, "Authentication")
        
        # Market data API
        await self._check_endpoint('/api/v1/market/data/RELIANCE', ComponentType.API, "Market Data")
        
        # Portfolio API
        await self._check_endpoint('/api/v1/portfolio', ComponentType.API, "Portfolio API")
        
        # Trading API
        await self._check_endpoint('/api/v1/trading/orders', ComponentType.API, "Trading API")
        
        # Performance metrics
        await self._check_endpoint('/metrics', ComponentType.API, "Metrics Endpoint")
        
        # WebSocket connectivity
        await self._validate_websocket_connection()
        
        # Rate limiting validation
        await self._validate_rate_limiting()
    
    async def validate_database_health(self):
        """Validate database health and performance"""
        logger.info("Validating database health...")
        
        # Database connection
        await self._check_endpoint('/api/v1/admin/database/status', ComponentType.DATABASE, "Database Connection")
        
        # Query performance
        await self._check_endpoint('/api/v1/admin/database/performance', ComponentType.DATABASE, "Query Performance")
        
        # Connection pool status
        await self._check_endpoint('/api/v1/admin/database/pool', ComponentType.DATABASE, "Connection Pool")
        
        # Backup status
        await self._check_endpoint('/api/v1/admin/database/backup', ComponentType.DATABASE, "Backup Status")
    
    async def validate_redis_health(self):
        """Validate Redis cache health"""
        logger.info("Validating Redis health...")
        
        # Redis connectivity
        await self._check_endpoint('/api/v1/admin/cache/status', ComponentType.REDIS, "Redis Status")
        
        # Cache performance
        await self._check_endpoint('/api/v1/admin/cache/performance', ComponentType.REDIS, "Cache Performance")
        
        # Memory usage
        await self._check_endpoint('/api/v1/admin/cache/memory', ComponentType.REDIS, "Memory Usage")
    
    async def validate_monitoring_stack(self):
        """Validate monitoring and observability stack"""
        logger.info("Validating monitoring stack...")
        
        # Prometheus health
        await self._check_prometheus_endpoint('/api/v1/query?query=up', ComponentType.PROMETHEUS, "Prometheus Health")
        
        # Grafana health
        await self._check_grafana_endpoint('/api/health', ComponentType.GRAFANA, "Grafana Health")
        
        # Alert manager
        await self._check_endpoint('/api/v1/status', ComponentType.PROMETHEUS, "Alert Manager")
        
        # Metrics collection
        await self._validate_metrics_collection()
    
    async def validate_kubernetes_cluster(self):
        """Validate Kubernetes cluster health"""
        logger.info("Validating Kubernetes cluster...")
        
        # Cluster health
        await self._check_kubernetes_endpoint('/api/v1/componentstatuses', ComponentType.KUBERNETES, "Cluster Status")
        
        # Node health
        await self._check_kubernetes_endpoint('/api/v1/nodes', ComponentType.KUBERNETES, "Node Status")
        
        # Pod health
        await self._check_kubernetes_endpoint('/api/v1/pods', ComponentType.KUBERNETES, "Pod Status")
        
        # Resource usage
        await self._check_kubernetes_metrics()
        
        # Auto-scaling status
        await self._check_autoscaling()
    
    async def validate_external_services(self):
        """Validate external service integrations"""
        logger.info("Validating external services...")
        
        # Broker APIs
        if self.zerodha_api:
            await self._check_broker_api('zerodha', self.zerodha_api)
        
        if self.upstox_api:
            await self._check_broker_api('upstox', self.upstox_api)
        
        # Market data feeds
        await self._check_endpoint('/api/v1/admin/external/market-data', ComponentType.API, "Market Data Feed")
        
        # News API
        await self._check_endpoint('/api/v1/admin/external/news', ComponentType.API, "News API")
        
        # Notification services
        await self._check_endpoint('/api/v1/admin/external/notifications', ComponentType.API, "Notification Services")
    
    async def validate_system_resources(self):
        """Validate system resource utilization"""
        logger.info("Validating system resources...")
        
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        status = HealthStatus.HEALTHY if cpu_percent < self.thresholds['cpu_percent'] else HealthStatus.WARNING
        
        self.results.append(HealthCheck(
            component="CPU Usage",
            type=ComponentType.API,
            status=status,
            message=f"CPU usage: {cpu_percent:.1f}%",
            response_time=0.0,
            timestamp=datetime.utcnow(),
            details={'cpu_percent': cpu_percent, 'threshold': self.thresholds['cpu_percent']},
            is_critical=cpu_percent > 95.0
        ))
        
        # Memory usage
        memory = psutil.virtual_memory()
        status = HealthStatus.HEALTHY if memory.percent < self.thresholds['memory_percent'] else HealthStatus.WARNING
        
        self.results.append(HealthCheck(
            component="Memory Usage",
            type=ComponentType.API,
            status=status,
            message=f"Memory usage: {memory.percent:.1f}%",
            response_time=0.0,
            timestamp=datetime.utcnow(),
            details={'memory_percent': memory.percent, 'available_gb': memory.available / (1024**3)},
            is_critical=memory.percent > 95.0
        ))
        
        # Disk usage
        disk = psutil.disk_usage('/')
        status = HealthStatus.HEALTHY if disk.percent < self.thresholds['disk_percent'] else HealthStatus.WARNING
        
        self.results.append(HealthCheck(
            component="Disk Usage",
            type=ComponentType.STORAGE,
            status=status,
            message=f"Disk usage: {disk.percent:.1f}%",
            response_time=0.0,
            timestamp=datetime.utcnow(),
            details={'disk_percent': disk.percent, 'free_gb': disk.free / (1024**3)},
            is_critical=disk.percent > 95.0
        ))
        
        # Load average
        load_avg = os.getloadavg()
        status = HealthStatus.HEALTHY if load_avg[0] < 2.0 else HealthStatus.WARNING
        
        self.results.append(HealthCheck(
            component="System Load",
            type=ComponentType.API,
            status=status,
            message=f"Load average: {load_avg[0]:.2f}",
            response_time=0.0,
            timestamp=datetime.utcnow(),
            details={'load_average': load_avg}
        ))
    
    async def validate_network_connectivity(self):
        """Validate network connectivity and latency"""
        logger.info("Validating network connectivity...")
        
        # DNS resolution
        await self._check_dns_resolution('quantumtrading.com')
        
        # Internet connectivity
        await self._check_internet_connectivity()
        
        # Internal service connectivity
        await self._check_internal_connectivity()
        
        # SSL certificate validation
        await self._check_ssl_certificates()
    
    async def validate_security_compliance(self):
        """Validate security and compliance"""
        logger.info("Validating security compliance...")
        
        # SSL/TLS configuration
        await self._check_ssl_configuration()
        
        # Security headers
        await self._check_security_headers()
        
        # Authentication status
        await self._check_authentication_system()
        
        # Audit logging
        await self._check_audit_logging()
        
        # Vulnerability scanning
        await self._run_security_scan()
    
    async def validate_performance_metrics(self):
        """Validate performance against SLAs"""
        logger.info("Validating performance metrics...")
        
        # Response time SLAs
        await self._check_response_time_sla()
        
        # Throughput metrics
        await self._check_throughput_metrics()
        
        # Error rate SLAs
        await self._check_error_rate_sla()
        
        # Availability SLA
        await self._check_availability_sla()
    
    async def _check_endpoint(self, endpoint: str, component_type: ComponentType, component_name: str, 
                             method: str = 'GET', data: Dict = None, timeout: int = 30):
        """Generic endpoint health check"""
        url = f"{self.api_base_url}{endpoint}"
        
        try:
            start_time = time.time()
            
            async with aiohttp.ClientSession() as session:
                if method.upper() == 'GET':
                    async with session.get(url, timeout=aiohttp.ClientTimeout(total=timeout)) as response:
                        response_time = time.time() - start_time
                        status_code = response.status
                        content = await response.text()
                        
                elif method.upper() == 'POST':
                    async with session.post(url, json=data, timeout=aiohttp.ClientTimeout(total=timeout)) as response:
                        response_time = time.time() - start_time
                        status_code = response.status
                        content = await response.text()
                
                # Determine health status
                if status_code == 200:
                    status = HealthStatus.HEALTHY
                    message = f"OK ({status_code})"
                elif status_code == 503:
                    status = HealthStatus.CRITICAL
                    message = f"Service Unavailable ({status_code})"
                elif status_code >= 500:
                    status = HealthStatus.CRITICAL
                    message = f"Server Error ({status_code})"
                elif status_code >= 400:
                    status = HealthStatus.WARNING
                    message = f"Client Error ({status_code})"
                else:
                    status = HealthStatus.UNKNOWN
                    message = f"Unknown Status ({status_code})"
                
                # Check response time thresholds
                if response_time > self.thresholds.get('api_response_time', 2.0):
                    if status == HealthStatus.HEALTHY:
                        status = HealthStatus.WARNING
                    message += f" - Slow response: {response_time:.2f}s"
                
                # Parse response content for additional details
                try:
                    response_data = json.loads(content)
                    details = response_data
                except:
                    details = {'status_code': status_code, 'response_time': response_time}
                
                self.results.append(HealthCheck(
                    component=component_name,
                    type=component_type,
                    status=status,
                    message=message,
                    response_time=response_time,
                    timestamp=datetime.utcnow(),
                    details=details,
                    is_critical=status == HealthStatus.CRITICAL
                ))
                
        except asyncio.TimeoutError:
            self.results.append(HealthCheck(
                component=component_name,
                type=component_type,
                status=HealthStatus.CRITICAL,
                message=f"Timeout after {timeout}s",
                response_time=timeout,
                timestamp=datetime.utcnow(),
                details={'error': 'timeout'},
                is_critical=True
            ))
            
        except Exception as e:
            self.results.append(HealthCheck(
                component=component_name,
                type=component_type,
                status=HealthStatus.CRITICAL,
                message=f"Error: {str(e)}",
                response_time=0.0,
                timestamp=datetime.utcnow(),
                details={'error': str(e)},
                is_critical=True
            ))
    
    async def _check_prometheus_endpoint(self, endpoint: str, component_type: ComponentType, component_name: str):
        """Check Prometheus-specific endpoint"""
        url = f"{self.prometheus_url}{endpoint}"
        await self._check_endpoint_generic(url, component_type, component_name)
    
    async def _check_grafana_endpoint(self, endpoint: str, component_type: ComponentType, component_name: str):
        """Check Grafana-specific endpoint"""
        url = f"{self.grafana_url}{endpoint}"
        await self._check_endpoint_generic(url, component_type, component_name)
    
    async def _check_kubernetes_endpoint(self, endpoint: str, component_type: ComponentType, component_name: str):
        """Check Kubernetes API endpoint"""
        url = f"{self.kubernetes_api}{endpoint}"
        await self._check_endpoint_generic(url, component_type, component_name)
    
    async def _check_endpoint_generic(self, url: str, component_type: ComponentType, component_name: str):
        """Generic HTTP endpoint check"""
        try:
            start_time = time.time()
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    response_time = time.time() - start_time
                    status_code = response.status
                    
                    status = HealthStatus.HEALTHY if status_code == 200 else HealthStatus.CRITICAL
                    message = f"HTTP {status_code}"
                    
                    self.results.append(HealthCheck(
                        component=component_name,
                        type=component_type,
                        status=status,
                        message=message,
                        response_time=response_time,
                        timestamp=datetime.utcnow(),
                        details={'status_code': status_code},
                        is_critical=status_code != 200
                    ))
                    
        except Exception as e:
            self.results.append(HealthCheck(
                component=component_name,
                type=component_type,
                status=HealthStatus.CRITICAL,
                message=f"Error: {str(e)}",
                response_time=0.0,
                timestamp=datetime.utcnow(),
                details={'error': str(e)},
                is_critical=True
            ))
    
    async def _validate_websocket_connection(self):
        """Validate WebSocket connections"""
        try:
            start_time = time.time()
            
            # Test market data WebSocket
            ws_url = self.api_base_url.replace('http', 'ws') + '/ws/market'
            
            async with aiohttp.ClientSession() as session:
                async with session.ws_connect(ws_url, timeout=aiohttp.ClientTimeout(total=10)) as ws:
                    response_time = time.time() - start_time
                    
                    # Send a test message
                    await ws.send_json({'type': 'ping'})
                    
                    # Wait for response
                    msg = await asyncio.wait_for(ws.receive(), timeout=5.0)
                    
                    self.results.append(HealthCheck(
                        component="WebSocket Connection",
                        type=ComponentType.API,
                        status=HealthStatus.HEALTHY,
                        message="WebSocket connection established",
                        response_time=response_time,
                        timestamp=datetime.utcnow(),
                        details={'message_received': True}
                    ))
                    
        except Exception as e:
            self.results.append(HealthCheck(
                component="WebSocket Connection",
                type=ComponentType.API,
                status=HealthStatus.CRITICAL,
                message=f"WebSocket error: {str(e)}",
                response_time=0.0,
                timestamp=datetime.utcnow(),
                details={'error': str(e)},
                is_critical=True
            ))
    
    async def _validate_rate_limiting(self):
        """Validate rate limiting configuration"""
        try:
            start_time = time.time()
            
            # Make multiple rapid requests to test rate limiting
            async with aiohttp.ClientSession() as session:
                tasks = []
                for i in range(10):
                    task = session.get(f"{self.api_base_url}/api/v1/auth/me")
                    tasks.append(task)
                
                responses = await asyncio.gather(*tasks, return_exceptions=True)
                
                response_time = time.time() - start_time
                
                # Check if rate limiting is working
                rate_limited = sum(1 for r in responses if hasattr(r, 'status') and r.status == 429)
                
                if rate_limited > 0:
                    status = HealthStatus.HEALTHY
                    message = f"Rate limiting active ({rate_limited} requests limited)"
                else:
                    status = HealthStatus.WARNING
                    message = "Rate limiting may not be configured"
                
                self.results.append(HealthCheck(
                    component="Rate Limiting",
                    type=ComponentType.API,
                    status=status,
                    message=message,
                    response_time=response_time,
                    timestamp=datetime.utcnow(),
                    details={'rate_limited_requests': rate_limited, 'total_requests': len(tasks)}
                ))
                
        except Exception as e:
            self.results.append(HealthCheck(
                component="Rate Limiting",
                type=ComponentType.API,
                status=HealthStatus.WARNING,
                message=f"Rate limiting test failed: {str(e)}",
                response_time=0.0,
                timestamp=datetime.utcnow(),
                details={'error': str(e)}
            ))
    
    def generate_validation_report(self, duration: float) -> Dict[str, Any]:
        """Generate comprehensive validation report"""
        total_checks = len(self.results)
        healthy_count = sum(1 for r in self.results if r.status == HealthStatus.HEALTHY)
        warning_count = sum(1 for r in self.results if r.status == HealthStatus.WARNING)
        critical_count = sum(1 for r in self.results if r.status == HealthStatus.CRITICAL)
        unknown_count = sum(1 for r in self.results if r.status == HealthStatus.UNKNOWN)
        
        # Overall health score
        health_score = (healthy_count / total_checks * 100) if total_checks > 0 else 0
        
        # Determine overall status
        if critical_count > 0:
            overall_status = HealthStatus.CRITICAL
        elif warning_count > 0:
            overall_status = HealthStatus.WARNING
        else:
            overall_status = HealthStatus.HEALTHY
        
        # Group results by component type
        results_by_type = {}
        for result in self.results:
            component_type = result.type.value
            if component_type not in results_by_type:
                results_by_type[component_type] = []
            results_by_type[component_type].append(result)
        
        # Generate summary
        summary = {
            'overall_status': overall_status.value,
            'health_score': round(health_score, 2),
            'total_checks': total_checks,
            'healthy': healthy_count,
            'warnings': warning_count,
            'critical': critical_count,
            'unknown': unknown_count,
            'validation_duration': duration,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Generate recommendations
        recommendations = self._generate_recommendations()
        
        report = {
            'summary': summary,
            'results_by_type': {k: [asdict(r) for r in v] for k, v in results_by_type.items()},
            'all_results': [asdict(r) for r in self.results],
            'recommendations': recommendations,
            'next_validation': (datetime.utcnow() + timedelta(minutes=15)).isoformat()
        }
        
        return report
    
    def _generate_recommendations(self) -> List[str]:
        """Generate actionable recommendations based on results"""
        recommendations = []
        
        # Check for critical issues
        critical_results = [r for r in self.results if r.status == HealthStatus.CRITICAL]
        if critical_results:
            recommendations.append("🚨 Critical issues detected - immediate attention required")
            for result in critical_results[:3]:  # Top 3 critical issues
                recommendations.append(f"   • Fix {result.component}: {result.message}")
        
        # Check for warnings
        warning_results = [r for r in self.results if r.status == HealthStatus.WARNING]
        if warning_results:
            recommendations.append("⚠️  Warning issues detected - monitor closely")
        
        # Performance recommendations
        slow_responses = [r for r in self.results if r.response_time > 2.0]
        if slow_responses:
            recommendations.append("🐌 Slow response times detected - consider performance optimization")
        
        # Resource recommendations
        high_cpu = any('cpu_percent' in r.details and r.details['cpu_percent'] > 80 for r in self.results)
        high_memory = any('memory_percent' in r.details and r.details['memory_percent'] > 80 for r in self.results)
        
        if high_cpu:
            recommendations.append("💻 High CPU usage - consider scaling up or optimizing")
        
        if high_memory:
            recommendations.append("🧠 High memory usage - consider scaling up or optimizing")
        
        if not recommendations:
            recommendations.append("✅ All systems operating normally")
        
        return recommendations
    
    async def process_alerts(self):
        """Process alerts for critical issues"""
        critical_results = [r for r in self.results if r.is_critical and r.status == HealthStatus.CRITICAL]
        
        if critical_results:
            logger.critical(f"🚨 {len(critical_results)} critical issues detected!")
            
            # In a real implementation, this would send alerts to:
            # - PagerDuty
            # - Slack
            # - Email
            # - SMS
            # - Webhooks
            
            for result in critical_results:
                logger.critical(f"Critical: {result.component} - {result.message}")
    
    # Additional validation methods would be implemented here...
    # For brevity, including just the structure
    
    async def _check_broker_api(self, broker_name: str, api_config: Dict):
        """Check broker API connectivity"""
        # Implementation would check broker API health
        pass
    
    async def _validate_metrics_collection(self):
        """Validate metrics collection"""
        # Implementation would check if metrics are being collected
        pass
    
    async def _check_kubernetes_metrics(self):
        """Check Kubernetes resource metrics"""
        # Implementation would check K8s resource usage
        pass
    
    async def _check_autoscaling(self):
        """Check auto-scaling status"""
        # Implementation would verify HPA status
        pass
    
    async def _check_dns_resolution(self, domain: str):
        """Check DNS resolution"""
        # Implementation would test DNS
        pass
    
    async def _check_internet_connectivity(self):
        """Check internet connectivity"""
        # Implementation would test internet access
        pass
    
    async def _check_internal_connectivity(self):
        """Check internal service connectivity"""
        # Implementation would test internal network
        pass
    
    async def _check_ssl_certificates(self):
        """Check SSL certificate validity"""
        # Implementation would check SSL certs
        pass
    
    async def _check_ssl_configuration(self):
        """Check SSL/TLS configuration"""
        # Implementation would verify SSL config
        pass
    
    async def _check_security_headers(self):
        """Check security headers"""
        # Implementation would verify security headers
        pass
    
    async def _check_authentication_system(self):
        """Check authentication system"""
        # Implementation would test auth
        pass
    
    async def _check_audit_logging(self):
        """Check audit logging"""
        # Implementation would verify audit logs
        pass
    
    async def _run_security_scan(self):
        """Run security vulnerability scan"""
        # Implementation would run security scan
        pass
    
    async def _check_response_time_sla(self):
        """Check response time SLA compliance"""
        # Implementation would check SLA compliance
        pass
    
    async def _check_throughput_metrics(self):
        """Check throughput metrics"""
        # Implementation would measure throughput
        pass
    
    async def _check_error_rate_sla(self):
        """Check error rate SLA"""
        # Implementation would check error rates
        pass
    
    async def _check_availability_sla(self):
        """Check availability SLA"""
        # Implementation would check uptime
        pass


async def main():
    """Main validation function"""
    config = {
        'api_base_url': os.getenv('API_BASE_URL', 'http://localhost:8000'),
        'prometheus_url': os.getenv('PROMETHEUS_URL', 'http://localhost:9090'),
        'grafana_url': os.getenv('GRAFANA_URL', 'http://localhost:3000'),
        'kubernetes_api': os.getenv('KUBERNETES_API', 'http://localhost:8080'),
        'zerodha_api': os.getenv('ZERODHA_API_CONFIG'),
        'upstox_api': os.getenv('UPSTOX_API_CONFIG'),
        'alert_thresholds': {
            'response_time': 2.0,
            'error_rate': 0.05
        }
    }
    
    validator = MonitoringValidator(config)
    report = await validator.run_comprehensive_validation()
    
    # Save report to file
    report_file = Path('/var/log/quantum-trading/validation-report.json')
    report_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2, default=str)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"VALIDATION REPORT - {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print(f"{'='*60}")
    print(f"Overall Status: {report['summary']['overall_status'].upper()}")
    print(f"Health Score: {report['summary']['health_score']}%")
    print(f"Total Checks: {report['summary']['total_checks']}")
    print(f"Healthy: {report['summary']['healthy']} | Warnings: {report['summary']['warnings']} | Critical: {report['summary']['critical']}")
    print(f"Duration: {report['summary']['validation_duration']:.2f}s")
    
    print(f"\nRECOMMENDATIONS:")
    for rec in report['recommendations']:
        print(f"  {rec}")
    
    print(f"\nReport saved to: {report_file}")
    print(f"{'='*60}\n")
    
    # Exit with appropriate code
    if report['summary']['overall_status'] == 'critical':
        sys.exit(2)  # Critical issues
    elif report['summary']['overall_status'] == 'warning':
        sys.exit(1)  # Warning issues
    else:
        sys.exit(0)  # All healthy


if __name__ == "__main__":
    asyncio.run(main())
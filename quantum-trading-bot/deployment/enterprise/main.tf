# Enterprise Multi-Cloud Infrastructure as Code
# Production-grade Terraform configuration for quantum trading bot
# Author: MiniMax Agent

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.20"
    }
    helm = {
      source  = "hashicorp/helm"
      version = "~> 2.10"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.4"
    }
    tls = {
      source  = "hashicorp/tls"
      version = "~> 4.0"
    }
  }
  
  backend "s3" {
    bucket = "quantum-trading-terraform-state"
    key    = "production/terraform.tfstate"
    region = "us-east-1"
  }
}

# Provider configurations
provider "aws" {
  region = var.aws_region
  
  default_tags {
    tags = {
      Environment = var.environment
      Project     = "quantum-trading-bot"
      ManagedBy   = "terraform"
      Owner       = var.owner
    }
  }
}

provider "kubernetes" {
  host                   = module.eks.cluster_endpoint
  token                  = data.aws_eks_cluster_auth.this.token
  cluster_ca_certificate = base64decode(module.eks.cluster_certificate_authority_data)
}

provider "helm" {
  kubernetes {
    host                   = module.eks.cluster_endpoint
    token                  = data.aws_eks_cluster_auth.this.token
    cluster_ca_certificate = base64decode(module.eks.cluster_certificate_authority_data)
  }
}

# Data sources
data "aws_eks_cluster_auth" "this" {
  name = module.eks.cluster_name
}

# Random ID for unique naming
resource "random_pet" "this" {
  length = 2
}

# Variables
variable "environment" {
  description = "Environment name"
  type        = string
  default     = "production"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "owner" {
  description = "Resource owner"
  type        = string
  default     = "quantum-trading-team"
}

variable "cluster_version" {
  description = "EKS cluster version"
  type        = string
  default     = "1.28"
}

variable "node_groups" {
  description = "EKS node groups configuration"
  type = map(object({
    instance_types = list(string)
    min_size       = number
    max_size       = number
    desired_size   = number
    capacity_type  = string
  }))
  default = {
    main = {
      instance_types = ["m5.xlarge"]
      min_size       = 3
      max_size       = 20
      desired_size   = 5
      capacity_type  = "ON_DEMAND"
    }
    compute = {
      instance_types = ["c5.xlarge"]
      min_size       = 2
      max_size       = 10
      desired_size   = 2
      capacity_type  = "SPOT"
    }
    memory = {
      instance_types = ["r5.xlarge"]
      min_size       = 2
      max_size       = 8
      desired_size   = 2
      capacity_type  = "ON_DEMAND"
    }
  }
}

variable "vpc_cidr" {
  description = "VPC CIDR block"
  type        = string
  default     = "10.0.0.0/16"
}

variable "private_subnets" {
  description = "Private subnet CIDR blocks"
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
}

variable "public_subnets" {
  description = "Public subnet CIDR blocks"
  type        = list(string)
  default     = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]
}

variable "database_instance_class" {
  description = "RDS instance class"
  type        = string
  default     = "db.r5.xlarge"
}

variable "database_allocated_storage" {
  description = "RDS allocated storage in GB"
  type        = number
  default     = 500
}

variable "database_backup_retention_period" {
  description = "RDS backup retention period in days"
  type        = number
  default     = 30
}

variable "enable_secrets_encryption" {
  description = "Enable secrets encryption"
  type        = bool
  default     = true
}

variable "enable_cluster_autoscaler" {
  description = "Enable cluster autoscaler"
  type        = bool
  default     = true
}

variable "enable_aws_load_balancer_controller" {
  description = "Enable AWS Load Balancer Controller"
  type        = bool
  default     = true
}

variable "enable_aws_ebs_csi_driver" {
  description = "Enable AWS EBS CSI Driver"
  type        = bool
  default     = true
}

variable "enable_aws_efs_csi_driver" {
  description = "Enable AWS EFS CSI Driver"
  type        = bool
  default     = true
}

# VPC and Networking
module "vpc" {
  source = "./modules/vpc"
  
  name = "quantum-trading-${var.environment}"
  
  cidr            = var.vpc_cidr
  azs             = ["us-east-1a", "us-east-1b", "us-east-1c"]
  private_subnets = var.private_subnets
  public_subnets  = var.public_subnets
  
  enable_nat_gateway = true
  enable_vpn_gateway = false
  enable_dns_hostnames = true
  enable_dns_support = true
  
  tags = {
    Name = "quantum-trading-vpc"
  }
}

# EKS Cluster
module "eks" {
  source = "./modules/eks"
  
  cluster_name    = "quantum-trading-${var.environment}"
  cluster_version = var.cluster_version
  
  vpc_id                         = module.vpc.vpc_id
  subnet_ids                     = module.vpc.private_subnets
  cluster_endpoint_private_access = true
  cluster_endpoint_public_access  = true
  cluster_endpoint_public_access_cidrs = ["0.0.0.0/0"]
  
  # Cluster access entry
  enable_cluster_creator_admin_permissions = true
  
  # EKS addons
  cluster_addons = {
    coredns = {
      most_recent = true
    }
    kube-proxy = {
      most_recent = true
    }
    vpc-cni = {
      most_recent = true
    }
  }
  
  # Node groups
  node_groups = var.node_groups
  
  # Fargate profiles
  fargate_profiles = {
    default = {
      name = "default"
      selectors = [{
        namespace = "default"
        labels = {
          Environment = var.environment
        }
      }]
    }
  }
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# RDS Database
module "rds" {
  source = "./modules/rds"
  
  identifier = "quantum-trading-${var.environment}"
  
  engine         = "postgres"
  engine_version = "15.4"
  instance_class = var.database_instance_class
  
  allocated_storage     = var.database_allocated_storage
  max_allocated_storage = var.database_allocated_storage * 2
  
  db_name  = "quantum_trading"
  username = "quantum_admin"
  
  # Use AWS Secrets Manager for password
  manage_master_user_password = true
  
  vpc_security_group_ids = [module.security_groups.rds_sg_id]
  db_subnet_group_name   = module.database_subnet_group.db_subnet_group_name
  
  # Backup configuration
  backup_retention_period = var.database_backup_retention_period
  backup_window          = "02:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"
  
  # Performance Insights
  enable_performance_insights = true
  performance_insights_retention_period = 7
  
  # Encryption
  storage_encrypted = true
  kms_key_id        = aws_kms_key.rds.arn
  
  # Multi-AZ
  multi_az = true
  
  # Monitoring
  monitoring_interval = 60
  monitoring_role_arn = aws_iam_role.rds_enhanced_monitoring.arn
  
  # Deletion protection
  deletion_protection = true
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# ElastiCache Redis Cluster
module "elasticache" {
  source = "./modules/elasticache"
  
  replication_group_id       = "quantum-trading-${var.environment}"
  description                = "Redis cluster for quantum trading bot"
  
  node_type                  = "cache.r6g.xlarge"
  port                       = 6379
  parameter_group_name       = "default.redis7"
  
  num_cache_clusters         = 3
  
  subnet_group_name = module.database_subnet_group.elasticache_subnet_group_name
  
  security_group_ids = [module.security_groups.redis_sg_id]
  
  # Backup and maintenance
  snapshot_retention_limit = 7
  snapshot_window         = "02:00-06:00"
  
  # Encryption
  at_rest_encryption_enabled = true
  transit_encryption_enabled = true
  auth_token                 = random_password.redis_auth.result
  
  # Logging
  log_delivery_configuration = [
    {
      destination = aws_sns_topic.redis_slow_log.arn
      destination_type = "sns"
      log_format       = "text"
      log_type         = "slow-log"
    }
  ]
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# Application Load Balancer
module "alb" {
  source = "./modules/alb"
  
  name = "quantum-trading-${var.environment}"
  
  load_balancer_type = "application"
  vpc_id            = module.vpc.vpc_id
  subnets          = module.vpc.public_subnets
  
  enable_deletion_protection = true
  
  # Security group
  security_groups = [module.security_groups.alb_sg_id]
  
  # SSL/TLS
  ssl_policy = "ELBSecurityPolicy-TLS-1-2-2017-01"
  certificate_arn = aws_acm_certificate.cert.arn
  
  # Health check
  health_check {
    enabled = true
    healthy_threshold = 2
    interval = 30
    matcher = "200"
    path = "/health"
    port = "traffic-port"
    protocol = "HTTP"
    timeout = 5
    unhealthy_threshold = 2
  }
  
  # Access logs
  enable_cross_zone_load_balancing = true
  enable_http2 = true
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# Auto Scaling Group for K8s worker nodes
module "eks_addons" {
  source = "./modules/eks-addons"
  
  eks_cluster_id    = module.eks.cluster_name
  eks_cluster_endpoint = module.eks.cluster_endpoint
  
  # Enable addons
  enable_aws_load_balancer_controller = var.enable_aws_load_balancer_controller
  enable_aws_ebs_csi_driver          = var.enable_aws_ebs_csi_driver
  enable_aws_efs_csi_driver          = var.enable_aws_efs_csi_driver
  enable_cluster_autoscaler          = var.enable_cluster_autoscaler
  
  # Metrics Server
  enable_metrics_server = true
  
  # Cert Manager
  enable_cert_manager = true
  
  # External Secrets
  enable_external_secrets = true
  
  # Velero (backup)
  enable_velero = true
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# Security Groups
module "security_groups" {
  source = "./modules/security-groups"
  
  vpc_id = module.vpc.vpc_id
  
  # EKS cluster security group
  eks_cluster_sg_name = "quantum-trading-eks-cluster"
  eks_cluster_sg_description = "Security group for EKS cluster"
  
  # EKS node security group
  eks_node_sg_name = "quantum-trading-eks-nodes"
  eks_node_sg_description = "Security group for EKS nodes"
  
  # RDS security group
  rds_sg_name = "quantum-trading-rds"
  rds_sg_description = "Security group for RDS database"
  
  # Redis security group
  redis_sg_name = "quantum-trading-redis"
  redis_sg_description = "Security group for ElastiCache Redis"
  
  # ALB security group
  alb_sg_name = "quantum-trading-alb"
  alb_sg_description = "Security group for Application Load Balancer"
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# Database Subnet Group
module "database_subnet_group" {
  source = "./modules/database-subnet-group"
  
  name = "quantum-trading-${var.environment}"
  
  subnet_ids = module.vpc.private_subnets
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# Secrets Manager for sensitive data
resource "aws_secretsmanager_secret" "database" {
  name                    = "quantum-trading/${var.environment}/database"
  description             = "Database connection details"
  recovery_window_in_days = 7
  kms_key_id             = aws_kms_key.secrets.arn
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

resource "aws_secretsmanager_secret_version" "database" {
  secret_id = aws_secretsmanager_secret.database.id
  secret_string = jsonencode({
    host     = module.rds.db_instance_endpoint
    port     = 5432
    database = "quantum_trading"
    username = module.rds.master_username
  })
}

# KMS Keys for encryption
resource "aws_kms_key" "rds" {
  description             = "KMS key for RDS encryption"
  deletion_window_in_days = 7
  enable_key_rotation     = true
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

resource "aws_kms_key" "secrets" {
  description             = "KMS key for Secrets Manager encryption"
  deletion_window_in_days = 7
  enable_key_rotation     = true
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# Random password for Redis auth
resource "random_password" "redis_auth" {
  length  = 32
  special = true
}

# SSL Certificate
resource "aws_acm_certificate" "cert" {
  domain_name       = "api.quantumtrading.com"
  validation_method = "DNS"
  
  lifecycle {
    create_before_destroy = true
  }
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

resource "aws_acm_certificate" "cert_wildcard" {
  domain_name       = "*.quantumtrading.com"
  validation_method = "DNS"
  
  lifecycle {
    create_before_destroy = true
  }
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# SNS Topics for monitoring and alerts
resource "aws_sns_topic" "alerts" {
  name = "quantum-trading-${var.environment}-alerts"
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

resource "aws_sns_topic" "redis_slow_log" {
  name = "quantum-trading-${var.environment}-redis-slowlog"
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# CloudWatch Log Groups
resource "aws_cloudwatch_log_group" "application" {
  name              = "/aws/quantum-trading/${var.environment}/application"
  retention_in_days = 30
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

resource "aws_cloudwatch_log_group" "database" {
  name              = "/aws/quantum-trading/${var.environment}/database"
  retention_in_days = 30
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# IAM Roles
resource "aws_iam_role" "rds_enhanced_monitoring" {
  name = "quantum-trading-rds-enhanced-monitoring-${var.environment}"
  
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "monitoring.rds.amazonaws.com"
        }
      }
    ]
  })
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

resource "aws_iam_role_policy_attachment" "rds_enhanced_monitoring" {
  role       = aws_iam_role.rds_enhanced_monitoring.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonRDSEnhancedMonitoringRole"
}

# S3 Bucket for backups and logs
resource "aws_s3_bucket" "backups" {
  bucket = "quantum-trading-backups-${random_pet.this.id}"
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

resource "aws_s3_bucket_versioning" "backups" {
  bucket = aws_s3_bucket.backups.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "backups" {
  bucket = aws_s3_bucket.backups.id
  
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "backups" {
  bucket = aws_s3_bucket.backups.id
  
  rule {
    id     = "delete_old_backups"
    status = "Enabled"
    
    expiration {
      days = 90
    }
    
    filter {
      prefix = "backups/"
    }
  }
}

# CloudWatch Alarms
resource "aws_cloudwatch_metric_alarm" "rds_cpu" {
  alarm_name          = "quantum-trading-rds-cpu-${var.environment}"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "This metric monitors RDS CPU utilization"
  alarm_actions       = [aws_sns_topic.alerts.arn]
  
  dimensions = {
    DBInstanceIdentifier = module.rds.db_instance_id
  }
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# CloudWatch Composite Alarm for critical issues
resource "aws_cloudwatch_composite_alarm" "critical" {
  alarm_name          = "quantum-trading-critical-${var.environment}"
  alarm_rule          = "ALARM(quantum-trading-rds-cpu-${var.environment}) OR ALARM(quantum-trading-rds-connections-${var.environment})"
  alarm_description   = "Critical alarm for quantum trading system"
  actions_enabled     = true
  alarm_actions       = [aws_sns_topic.alerts.arn]
  
  tags = {
    Environment = var.environment
    Project     = "quantum-trading-bot"
  }
}

# Outputs
output "cluster_endpoint" {
  description = "Endpoint for EKS control plane"
  value       = module.eks.cluster_endpoint
}

output "cluster_security_group_id" {
  description = "Security group ids attached to the cluster control plane"
  value       = module.eks.cluster_security_group_id
}

output "cluster_iam_role_name" {
  description = "IAM role name associated with EKS cluster"
  value       = module.eks.cluster_iam_role_name
}

output "database_endpoint" {
  description = "RDS instance endpoint"
  value       = module.rds.db_instance_endpoint
}

output "redis_endpoint" {
  description = "ElastiCache Redis endpoint"
  value       = module.elasticache.primary_endpoint
}

output "load_balancer_dns" {
  description = "DNS name of the load balancer"
  value       = module.alb.lb_dns_name
}

output "s3_backup_bucket" {
  description = "S3 bucket for backups"
  value       = aws_s3_bucket.backups.bucket
}

output "secrets_manager_secret" {
  description = "Secrets Manager secret ARN"
  value       = aws_secretsmanager_secret.database.arn
}

output "kms_key_arn" {
  description = "KMS key ARN for encryption"
  value       = aws_kms_key.secrets.arn
}
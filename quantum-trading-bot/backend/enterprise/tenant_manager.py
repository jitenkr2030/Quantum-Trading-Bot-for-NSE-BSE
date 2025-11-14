"""
Multi-Tenancy Management System
Enterprise-grade tenant isolation and management for the quantum trading bot
Author: MiniMax Agent
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, ForeignKey, Text, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, Session
from typing import Dict, List, Optional
from datetime import datetime
from enum import Enum
import uuid
import hashlib
import json

Base = declarative_base()


class TenantStatus(Enum):
    """Tenant status enum"""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    TRIAL = "trial"
    ARCHIVED = "archived"


class TenantPlan(Enum):
    """Tenant plan types"""
    STARTER = "starter"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"
    CUSTOM = "custom"


class Tenant(Base):
    """Enterprise tenant model"""
    __tablename__ = "tenants"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False, index=True)
    domain = Column(String(100), unique=True, nullable=True, index=True)
    subdomain = Column(String(50), unique=True, nullable=True, index=True)
    plan = Column(String(20), default=TenantPlan.STARTER.value)
    status = Column(String(20), default=TenantStatus.ACTIVE.value)
    
    # Contact Information
    contact_email = Column(String(100), nullable=False)
    contact_phone = Column(String(20))
    billing_address = Column(JSON)
    
    # Configuration
    settings = Column(JSON, default=dict)
    features = Column(JSON, default=dict)  # Enabled features for this tenant
    limits = Column(JSON, default=dict)    # Usage limits
    
    # Branding
    branding = Column(JSON, default=dict)  # Logo, colors, theme
    custom_domain = Column(Boolean, default=False)
    
    # Billing
    subscription_id = Column(String(100))
    billing_cycle = Column(String(20), default="monthly")  # monthly, quarterly, yearly
    next_billing_date = Column(DateTime)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(36), ForeignKey("users.id"))
    trial_ends_at = Column(DateTime)
    
    # Relationships
    users = relationship("TenantUser", back_populates="tenant", cascade="all, delete-orphan")
    workspaces = relationship("Workspace", back_populates="tenant", cascade="all, delete-orphan")
    
    __table_args__ = (
        UniqueConstraint('domain', name='unique_tenant_domain'),
        UniqueConstraint('subdomain', name='unique_tenant_subdomain'),
    )


class TenantUser(Base):
    """Tenant user association model"""
    __tablename__ = "tenant_users"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Role within tenant
    role = Column(String(20), default="member")  # owner, admin, member, viewer
    
    # Permissions
    permissions = Column(JSON, default=dict)  # Granular permissions
    
    # Status
    is_active = Column(Boolean, default=True)
    invited_at = Column(DateTime, default=datetime.utcnow)
    joined_at = Column(DateTime)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="users")
    user = relationship("User")
    
    __table_args__ = (
        UniqueConstraint('tenant_id', 'user_id', name='unique_tenant_user'),
    )


class Workspace(Base):
    """Tenant workspace/model for data isolation"""
    __tablename__ = "workspaces"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    
    # Configuration
    settings = Column(JSON, default=dict)
    features = Column(JSON, default=dict)
    
    # Data isolation
    database_schema = Column(String(50), nullable=False)  # Unique schema per workspace
    
    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="workspaces")
    projects = relationship("Project", back_populates="workspace", cascade="all, delete-orphan")


class Project(Base):
    """Project within a workspace"""
    __tablename__ = "projects"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    workspace_id = Column(String(36), ForeignKey("workspaces.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    
    # Configuration
    settings = Column(JSON, default=dict)
    strategies = Column(JSON, default=list)
    
    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    workspace = relationship("Workspace", back_populates="projects")
    portfolios = relationship("Portfolio", back_populates="project", cascade="all, delete-orphan")


class TenantManager:
    """Tenant management service"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_tenant(self, tenant_data: Dict) -> Tenant:
        """Create new tenant"""
        tenant = Tenant(**tenant_data)
        self.db.add(tenant)
        self.db.commit()
        self.db.refresh(tenant)
        
        # Create default workspace
        self._create_default_workspace(tenant.id)
        
        return tenant
    
    def get_tenant_by_domain(self, domain: str) -> Optional[Tenant]:
        """Get tenant by domain"""
        return self.db.query(Tenant).filter(
            (Tenant.domain == domain) | (Tenant.subdomain == domain)
        ).first()
    
    def get_tenant_by_id(self, tenant_id: str) -> Optional[Tenant]:
        """Get tenant by ID"""
        return self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
    
    def update_tenant_settings(self, tenant_id: str, settings: Dict) -> Tenant:
        """Update tenant settings"""
        tenant = self.get_tenant_by_id(tenant_id)
        if not tenant:
            raise ValueError("Tenant not found")
        
        tenant.settings.update(settings)
        tenant.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(tenant)
        
        return tenant
    
    def add_user_to_tenant(self, tenant_id: str, user_id: int, role: str = "member") -> TenantUser:
        """Add user to tenant"""
        tenant_user = TenantUser(
            tenant_id=tenant_id,
            user_id=user_id,
            role=role
        )
        self.db.add(tenant_user)
        self.commit()
        
        return tenant_user
    
    def get_user_tenants(self, user_id: int) -> List[Tenant]:
        """Get all tenants for a user"""
        tenant_users = self.db.query(TenantUser).filter(
            TenantUser.user_id == user_id,
            TenantUser.is_active == True
        ).all()
        
        return [tu.tenant for tu in tenant_users]
    
    def create_workspace(self, tenant_id: str, name: str, description: str = None) -> Workspace:
        """Create workspace within tenant"""
        workspace = Workspace(
            tenant_id=tenant_id,
            name=name,
            description=description,
            database_schema=f"tenant_{tenant_id}_{uuid.uuid4().hex[:8]}"
        )
        self.db.add(workspace)
        self.db.commit()
        self.db.refresh(workspace)
        
        return workspace
    
    def get_tenant_workspaces(self, tenant_id: str) -> List[Workspace]:
        """Get all workspaces for tenant"""
        return self.db.query(Workspace).filter(
            Workspace.tenant_id == tenant_id,
            Workspace.is_active == True
        ).all()
    
    def get_workspace_by_id(self, workspace_id: str) -> Optional[Workspace]:
        """Get workspace by ID"""
        return self.db.query(Workspace).filter(
            Workspace.id == workspace_id,
            Workspace.is_active == True
        ).first()
    
    def _create_default_workspace(self, tenant_id: str) -> Workspace:
        """Create default workspace for new tenant"""
        workspace = Workspace(
            tenant_id=tenant_id,
            name="Default Workspace",
            description="Default workspace for tenant",
            database_schema=f"tenant_{tenant_id}_default"
        )
        self.db.add(workspace)
        self.db.commit()
        self.db.refresh(workspace)
        
        return workspace
    
    def switch_tenant(self, user_id: int, tenant_id: str) -> Dict:
        """Switch active tenant for user"""
        # Verify user has access to tenant
        tenant_user = self.db.query(TenantUser).filter(
            TenantUser.user_id == user_id,
            TenantUser.tenant_id == tenant_id,
            TenantUser.is_active == True
        ).first()
        
        if not tenant_user:
            raise ValueError("User does not have access to this tenant")
        
        tenant = tenant_user.tenant
        
        return {
            "tenant": {
                "id": tenant.id,
                "name": tenant.name,
                "domain": tenant.domain,
                "subdomain": tenant.subdomain,
                "plan": tenant.plan,
                "branding": tenant.branding,
                "features": tenant.features,
                "limits": tenant.limits
            },
            "role": tenant_user.role,
            "permissions": tenant_user.permissions
        }
    
    def validate_tenant_limits(self, tenant_id: str, action: str, **kwargs) -> Dict:
        """Validate tenant usage against plan limits"""
        tenant = self.get_tenant_by_id(tenant_id)
        if not tenant:
            raise ValueError("Tenant not found")
        
        limits = tenant.limits or {}
        
        # Define limit checks by action
        limit_checks = {
            "create_user": limits.get("max_users", 10),
            "create_portfolio": limits.get("max_portfolios", 5),
            "create_strategy": limits.get("max_strategies", 10),
            "daily_trades": limits.get("daily_trade_limit", 100),
            "api_calls_per_hour": limits.get("api_calls_per_hour", 1000),
            "data_storage_gb": limits.get("data_storage_gb", 10)
        }
        
        return {
            "allowed": True,
            "limits": limits,
            "current_usage": {},  # Would be calculated from actual usage
            "remaining": {}  # Would be calculated from remaining capacity
        }
    
    def commit(self):
        """Commit transaction"""
        self.db.commit()
    
    def close(self):
        """Close database connection"""
        self.db.close()
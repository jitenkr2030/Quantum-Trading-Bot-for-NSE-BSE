"""
White-Labeling System
Enterprise-grade customization and branding system for multi-tenant deployments
Author: MiniMax Agent
"""

from typing import Dict, List, Optional, Tuple
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, ForeignKey, Text, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, Session
from datetime import datetime
import json
import os
from pathlib import Path

Base = declarative_base()


class BrandTemplate(Base):
    """Brand template for white-labeling"""
    __tablename__ = "brand_templates"
    
    id = Column(String(36), primary_key=True, default=lambda: str(hash(datetime.utcnow().isoformat())))
    name = Column(String(100), nullable=False)
    description = Column(Text)
    
    # Template configuration
    config = Column(JSON, default=dict)  # Complete template configuration
    
    # Pricing and licensing
    license_type = Column(String(20), default="standard")  # standard, premium, enterprise
    monthly_fee = Column(Float, default=0.0)
    setup_fee = Column(Float, default=0.0)
    
    # Template features
    features = Column(JSON, default=dict)  # Available features in this template
    limitations = Column(JSON, default=dict)  # Feature limitations
    
    # Status
    is_active = Column(Boolean, default=True)
    is_public = Column(Boolean, default=True)  # Available for other tenants
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(36), ForeignKey("tenants.id"))
    
    # Relationships
    tenant = relationship("Tenant")


class CustomDomain(Base):
    """Custom domain management"""
    __tablename__ = "custom_domains"
    
    id = Column(String(36), primary_key=True, default=lambda: str(hash(datetime.utcnow().isoformat())))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    
    # Domain details
    domain = Column(String(255), nullable=False, unique=True)
    subdomain = Column(String(100))
    ssl_certificate = Column(Text)  # SSL certificate data
    ssl_private_key = Column(Text)  # SSL private key
    
    # DNS configuration
    dns_records = Column(JSON, default=dict)
    
    # Status
    is_verified = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    verified_at = Column(DateTime, nullable=True)
    
    # Relationships
    tenant = relationship("Tenant")
    
    __table_args__ = (
        UniqueConstraint('domain', name='unique_domain'),
    )


class WhiteLabelConfig(Base):
    """White-label configuration for tenants"""
    __tablename__ = "white_label_configs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(hash(datetime.utcnow().isoformat())))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False, unique=True)
    
    # Branding configuration
    branding = Column(JSON, default=dict)  # Complete branding setup
    
    # UI Customization
    theme = Column(JSON, default=dict)  # Colors, fonts, layout
    custom_css = Column(Text)  # Additional CSS
    custom_js = Column(Text)  # Additional JavaScript
    
    # Content customization
    custom_text = Column(JSON, default=dict)  # Custom copy and messaging
    custom_pages = Column(JSON, default=dict)  # Custom pages and content
    
    # Feature toggles
    enabled_features = Column(JSON, default=dict)  # Features to show/hide
    disabled_features = Column(JSON, default=list)  # Features to disable completely
    
    # API customization
    api_config = Column(JSON, default=dict)  # API endpoints, branding
    
    # Mobile app customization
    mobile_config = Column(JSON, default=dict)  # Mobile-specific customization
    
    # Email templates
    email_templates = Column(JSON, default=dict)  # Custom email templates
    
    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    tenant = relationship("Tenant")


class WhiteLabelingService:
    """White-labeling service for tenant customization"""
    
    def __init__(self, db: Session):
        self.db = db
        self.asset_base_path = Path("static/branding")
    
    def create_brand_template(self, template_data: Dict) -> BrandTemplate:
        """Create brand template"""
        template = BrandTemplate(**template_data)
        self.db.add(template)
        self.db.commit()
        self.db.refresh(template)
        
        return template
    
    def get_brand_template(self, template_id: str) -> Optional[BrandTemplate]:
        """Get brand template by ID"""
        return self.db.query(BrandTemplate).filter(
            BrandTemplate.id == template_id,
            BrandTemplate.is_active == True
        ).first()
    
    def get_public_templates(self) -> List[BrandTemplate]:
        """Get all public brand templates"""
        return self.db.query(BrandTemplate).filter(
            BrandTemplate.is_public == True,
            BrandTemplate.is_active == True
        ).all()
    
    def apply_template_to_tenant(self, tenant_id: str, template_id: str) -> WhiteLabelConfig:
        """Apply brand template to tenant"""
        template = self.get_brand_template(template_id)
        if not template:
            raise ValueError("Template not found")
        
        # Create or update white label config
        config = self.db.query(WhiteLabelConfig).filter(
            WhiteLabelConfig.tenant_id == tenant_id
        ).first()
        
        if not config:
            config = WhiteLabelConfig(tenant_id=tenant_id)
            self.db.add(config)
        
        # Apply template configuration
        config.branding = template.config.get("branding", {})
        config.theme = template.config.get("theme", {})
        config.enabled_features = template.features
        config.disabled_features = template.limitations
        config.custom_text = template.config.get("custom_text", {})
        
        self.db.commit()
        self.db.refresh(config)
        
        return config
    
    def customize_tenant_branding(self, tenant_id: str, branding_config: Dict) -> WhiteLabelConfig:
        """Customize tenant branding"""
        config = self.db.query(WhiteLabelConfig).filter(
            WhiteLabelConfig.tenant_id == tenant_id
        ).first()
        
        if not config:
            config = WhiteLabelConfig(tenant_id=tenant_id)
            self.db.add(config)
        
        # Merge with existing configuration
        if not config.branding:
            config.branding = {}
        
        config.branding.update(branding_config)
        config.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(config)
        
        return config
    
    def update_tenant_theme(self, tenant_id: str, theme_config: Dict) -> WhiteLabelConfig:
        """Update tenant theme"""
        config = self.get_tenant_config(tenant_id)
        if not config:
            raise ValueError("White label config not found")
        
        if not config.theme:
            config.theme = {}
        
        config.theme.update(theme_config)
        config.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(config)
        
        return config
    
    def add_custom_domain(self, tenant_id: str, domain: str, ssl_cert: str = None, ssl_key: str = None) -> CustomDomain:
        """Add custom domain for tenant"""
        custom_domain = CustomDomain(
            tenant_id=tenant_id,
            domain=domain,
            ssl_certificate=ssl_cert,
            ssl_private_key=ssl_key
        )
        
        self.db.add(custom_domain)
        self.db.commit()
        self.db.refresh(custom_domain)
        
        return custom_domain
    
    def verify_custom_domain(self, domain_id: str) -> bool:
        """Verify custom domain (DNS verification)"""
        custom_domain = self.db.query(CustomDomain).filter(
            CustomDomain.id == domain_id
        ).first()
        
        if custom_domain:
            # In production, this would check DNS records
            custom_domain.is_verified = True
            custom_domain.verified_at = datetime.utcnow()
            self.db.commit()
            return True
        
        return False
    
    def get_tenant_by_domain(self, domain: str) -> Optional[Tuple]:
        """Get tenant by custom domain"""
        # Check custom domains first
        custom_domain = self.db.query(CustomDomain).filter(
            CustomDomain.domain == domain,
            CustomDomain.is_verified == True,
            CustomDomain.is_active == True
        ).first()
        
        if custom_domain:
            return custom_domain.tenant, custom_domain
        
        # Check tenant domains
        from .tenant_manager import Tenant
        tenant = self.db.query(Tenant).filter(
            (Tenant.domain == domain) | (Tenant.subdomain == domain),
            Tenant.status == "active"
        ).first()
        
        if tenant:
            return tenant, None
        
        return None, None
    
    def get_tenant_config(self, tenant_id: str) -> Optional[WhiteLabelConfig]:
        """Get tenant white label configuration"""
        return self.db.query(WhiteLabelConfig).filter(
            WhiteLabelConfig.tenant_id == tenant_id,
            WhiteLabelConfig.is_active == True
        ).first()
    
    def generate_custom_css(self, tenant_id: str) -> str:
        """Generate custom CSS for tenant"""
        config = self.get_tenant_config(tenant_id)
        if not config or not config.theme:
            return ""
        
        css = []
        theme = config.theme
        
        # Primary colors
        if "primary_color" in theme:
            css.append(f":root {{ --primary-color: {theme['primary_color']}; }}")
        
        if "secondary_color" in theme:
            css.append(f":root {{ --secondary-color: {theme['secondary_color']}; }}")
        
        # Background colors
        if "background_color" in theme:
            css.append(f"body {{ background-color: {theme['background_color']}; }}")
        
        if "card_background" in theme:
            css.append(f".card {{ background-color: {theme['card_background']}; }}")
        
        # Text colors
        if "text_color" in theme:
            css.append(f"body {{ color: {theme['text_color']}; }}")
        
        if "heading_color" in theme:
            css.append(f"h1, h2, h3, h4, h5, h6 {{ color: {theme['heading_color']}; }}")
        
        # Custom fonts
        if "font_family" in theme:
            css.append(f"body {{ font-family: '{theme['font_family']}', sans-serif; }}")
        
        # Border radius
        if "border_radius" in theme:
            css.append(f"* {{ border-radius: {theme['border_radius']}px; }}")
        
        # Button styles
        css.append("""
.btn-primary {
    background-color: var(--primary-color);
    border-color: var(--primary-color);
}

.btn-primary:hover {
    background-color: var(--secondary-color);
    border-color: var(--secondary-color);
}
        """)
        
        # Add custom CSS if provided
        if config.custom_css:
            css.append(config.custom_css)
        
        return "\n".join(css)
    
    def generate_custom_js(self, tenant_id: str) -> str:
        """Generate custom JavaScript for tenant"""
        config = self.get_tenant_config(tenant_id)
        if not config:
            return ""
        
        js = []
        
        # Add custom JS if provided
        if config.custom_js:
            js.append(config.custom_js)
        
        # Add theme-specific JavaScript
        if config.theme:
            js.append("""
// Theme-specific JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Apply theme colors
    const root = document.documentElement;
    
    // Custom branding functions
    window.updateBranding = function(elementId, content) {
        const element = document.getElementById(elementId);
        if (element) {
            element.innerHTML = content;
        }
    };
    
    // Apply custom colors if theme data exists
    if (window.themeData) {
        Object.keys(window.themeData).forEach(key => {
            root.style.setProperty(`--${key}`, window.themeData[key]);
        });
    }
});
            """)
        
        return "\n".join(js)
    
    def get_tenant_branding_data(self, tenant_id: str) -> Dict:
        """Get complete branding data for tenant"""
        config = self.get_tenant_config(tenant_id)
        if not config:
            return self._get_default_branding()
        
        return {
            "branding": config.branding,
            "theme": config.theme,
            "custom_text": config.custom_text,
            "enabled_features": config.enabled_features,
            "disabled_features": config.disabled_features,
            "mobile_config": config.mobile_config,
            "email_templates": config.email_templates,
            "custom_css": self.generate_custom_css(tenant_id),
            "custom_js": self.generate_custom_js(tenant_id)
        }
    
    def export_tenant_branding(self, tenant_id: str) -> Dict:
        """Export tenant branding configuration"""
        config = self.get_tenant_config(tenant_id)
        if not config:
            raise ValueError("White label config not found")
        
        return {
            "tenant_id": tenant_id,
            "branding": config.branding,
            "theme": config.theme,
            "custom_css": config.custom_css,
            "custom_js": config.custom_js,
            "custom_text": config.custom_text,
            "enabled_features": config.enabled_features,
            "disabled_features": config.disabled_features,
            "api_config": config.api_config,
            "mobile_config": config.mobile_config,
            "email_templates": config.email_templates,
            "exported_at": datetime.utcnow().isoformat()
        }
    
    def import_tenant_branding(self, tenant_id: str, branding_data: Dict) -> WhiteLabelConfig:
        """Import branding configuration"""
        config = self.get_tenant_config(tenant_id)
        if not config:
            config = WhiteLabelConfig(tenant_id=tenant_id)
            self.db.add(config)
        
        # Apply imported data
        config.branding = branding_data.get("branding", {})
        config.theme = branding_data.get("theme", {})
        config.custom_css = branding_data.get("custom_css", "")
        config.custom_js = branding_data.get("custom_js", "")
        config.custom_text = branding_data.get("custom_text", {})
        config.enabled_features = branding_data.get("enabled_features", {})
        config.disabled_features = branding_data.get("disabled_features", [])
        config.api_config = branding_data.get("api_config", {})
        config.mobile_config = branding_data.get("mobile_config", {})
        config.email_templates = branding_data.get("email_templates", {})
        
        config.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(config)
        
        return config
    
    def _get_default_branding(self) -> Dict:
        """Get default branding configuration"""
        return {
            "company_name": "Quantum Trading Bot",
            "logo_url": "/static/logo.png",
            "favicon_url": "/static/favicon.ico",
            "primary_color": "#007bff",
            "secondary_color": "#6c757d",
            "accent_color": "#28a745",
            "font_family": "Inter, sans-serif",
            "custom_css": "",
            "custom_js": "",
            "footer_text": "Powered by Quantum Trading Bot",
            "support_email": "support@example.com",
            "custom_text": {
                "welcome_message": "Welcome to Quantum Trading Bot",
                "login_title": "Sign In",
                "register_title": "Create Account",
                "dashboard_title": "Trading Dashboard"
            }
        }
    
    def create_predefined_templates(self):
        """Create predefined brand templates"""
        templates = [
            {
                "name": "Professional Blue",
                "description": "Clean, professional blue theme",
                "config": {
                    "branding": {
                        "primary_color": "#007bff",
                        "secondary_color": "#6c757d",
                        "accent_color": "#28a745"
                    },
                    "theme": {
                        "font_family": "Inter, sans-serif",
                        "border_radius": "8"
                    },
                    "custom_text": {
                        "welcome_message": "Welcome to Your Trading Platform"
                    }
                },
                "features": {
                    "advanced_charts": True,
                    "portfolio_analytics": True,
                    "risk_management": True,
                    "mobile_app": True
                },
                "limitations": {
                    "api_calls_per_hour": 1000,
                    "max_users": 50
                }
            },
            {
                "name": "Corporate Dark",
                "description": "Dark theme for corporate environments",
                "config": {
                    "branding": {
                        "primary_color": "#17a2b8",
                        "secondary_color": "#6c757d",
                        "accent_color": "#ffc107",
                        "background_color": "#1a1a1a",
                        "text_color": "#ffffff"
                    },
                    "theme": {
                        "font_family": "Roboto, sans-serif",
                        "border_radius": "4"
                    }
                },
                "features": {
                    "advanced_charts": True,
                    "portfolio_analytics": True,
                    "risk_management": True,
                    "white_labeling": True
                },
                "limitations": {
                    "api_calls_per_hour": 2000,
                    "max_users": 100
                }
            }
        ]
        
        for template_data in templates:
            template = BrandTemplate(**template_data)
            self.db.add(template)
        
        self.db.commit()
    
    def delete_tenant_branding(self, tenant_id: str) -> bool:
        """Delete tenant white label configuration"""
        config = self.get_tenant_config(tenant_id)
        if config:
            config.is_active = False
            self.db.commit()
            return True
        return False
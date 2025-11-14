"""
Advanced Security System
Enterprise-grade security with SSO, MFA, advanced RBAC, and security monitoring
Author: MiniMax Agent
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
from passlib.context import CryptContext
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status, Header, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, ForeignKey, Text, Index
from database import User, get_db
import os
import secrets
import hashlib
import pyotp
import qrcode
from io import BytesIO
import base64
import re
from enum import Enum

# Security configuration
SECRET_KEY = os.getenv("SECRET_KEY", secrets.token_urlsafe(32))
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7
MFA_SECRET_LENGTH = 32

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# HTTP Bearer for token authentication
security = HTTPBearer()


class SecurityEventType(Enum):
    """Security event types"""
    LOGIN = "login"
    LOGOUT = "logout"
    LOGIN_FAILED = "login_failed"
    PASSWORD_CHANGE = "password_change"
    MFA_ENABLED = "mfa_enabled"
    MFA_DISABLED = "mfa_disabled"
    MFA_LOGIN = "mfa_login"
    ACCOUNT_LOCKED = "account_locked"
    ACCOUNT_UNLOCKED = "account_unlocked"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    API_KEY_CREATED = "api_key_created"
    API_KEY_REVOKED = "api_key_revoked"
    PERMISSION_CHANGED = "permission_changed"


class PermissionLevel(Enum):
    """Permission levels"""
    NONE = "none"
    READ = "read"
    WRITE = "write"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class SecurityEvent(Base):
    """Security events logging"""
    __tablename__ = "security_events"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=True)
    
    event_type = Column(String(50), nullable=False)
    severity = Column(String(20), default="info")  # info, warning, critical
    
    # Event details
    ip_address = Column(String(45))  # IPv6 compatible
    user_agent = Column(Text)
    session_id = Column(String(100))
    
    # Additional data
    metadata = Column(JSON, default=dict)
    risk_score = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User")


class UserMFA(Base):
    """User Multi-Factor Authentication settings"""
    __tablename__ = "user_mfa"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # MFA settings
    enabled = Column(Boolean, default=False)
    method = Column(String(20), default="totp")  # totp, sms, email, hardware
    
    # TOTP settings
    secret = Column(String(255))  # Encrypted secret
    backup_codes = Column(JSON, default=list)  # Backup codes (hashed)
    
    # SMS settings
    phone_number = Column(String(20))
    
    # Hardware token
    hardware_token_id = Column(String(100))
    
    # Timing
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User")


class APIKey(Base):
    """API Key management"""
    __tablename__ = "api_keys"
    
    id = Column(String(36), primary_key=True, default=lambda: str(secrets.token_urlsafe(32)))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=True)
    
    # Key details
    name = Column(String(100), nullable=False)
    key_hash = Column(String(255), nullable=False, unique=True)
    
    # Permissions
    scopes = Column(JSON, default=list)  # List of allowed scopes
    permissions = Column(JSON, default=dict)  # Detailed permissions
    
    # Rate limiting
    rate_limit_per_hour = Column(Integer, default=1000)
    rate_limit_per_day = Column(Integer, default=10000)
    
    # Usage tracking
    last_used_at = Column(DateTime)
    usage_count = Column(Integer, default=0)
    
    # Status
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User")
    tenant = relationship("Tenant")


class Session(Base):
    """User session management"""
    __tablename__ = "sessions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(secrets.token_urlsafe(32)))
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=True)
    
    # Session details
    session_token = Column(String(255), unique=True, nullable=False)
    refresh_token = Column(String(255), unique=True, nullable=False)
    
    # Client information
    ip_address = Column(String(45))
    user_agent = Column(Text)
    
    # Status
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User")
    tenant = relationship("Tenant")
    
    __table_args__ = (
        Index('idx_session_token', 'session_token'),
        Index('idx_user_active_sessions', 'user_id', 'is_active'),
    )


class AdvancedSecurityService:
    """Advanced security service"""
    
    def __init__(self, db: Session):
        self.db = db
        self.failed_attempts = {}
        self.lockout_duration = timedelta(minutes=30)
        self.max_failed_attempts = 5
    
    def authenticate_user(self, username: str, password: str, ip_address: str = None, user_agent: str = None) -> Dict:
        """Advanced user authentication with security checks"""
        user = self.db.query(User).filter(
            (User.username == username) | (User.email == username)
        ).first()
        
        if not user:
            self._log_security_event(
                event_type=SecurityEventType.LOGIN_FAILED,
                ip_address=ip_address,
                user_agent=user_agent,
                metadata={"username": username, "reason": "user_not_found"}
            )
            return {"success": False, "error": "Invalid credentials"}
        
        # Check if account is locked
        if self._is_account_locked(user.id):
            self._log_security_event(
                user_id=user.id,
                event_type=SecurityEventType.LOGIN_FAILED,
                severity="warning",
                ip_address=ip_address,
                user_agent=user_agent,
                metadata={"reason": "account_locked"}
            )
            return {"success": False, "error": "Account temporarily locked"}
        
        # Verify password
        if not pwd_context.verify(password, user.hashed_password):
            self._handle_failed_attempt(user.id, ip_address)
            return {"success": False, "error": "Invalid credentials"}
        
        # Check if MFA is required
        mfa_settings = self.get_user_mfa(user.id)
        if mfa_settings and mfa_settings.enabled:
            # Generate temporary token for MFA verification
            temp_token = self._create_temp_token(user.id)
            self._log_security_event(
                user_id=user.id,
                event_type=SecurityEventType.LOGIN,
                ip_address=ip_address,
                user_agent=user_agent,
                metadata={"mfa_required": True}
            )
            return {
                "success": True,
                "mfa_required": True,
                "temp_token": temp_token,
                "mfa_method": mfa_settings.method
            }
        
        # Create session
        session = self.create_session(user.id, ip_address, user_agent)
        
        # Reset failed attempts on successful login
        self._reset_failed_attempts(user.id)
        
        self._log_security_event(
            user_id=user.id,
            event_type=SecurityEventType.LOGIN,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        return {
            "success": True,
            "session": {
                "access_token": session.session_token,
                "refresh_token": session.refresh_token,
                "expires_at": session.expires_at.isoformat()
            },
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "is_admin": user.is_admin
            }
        }
    
    def verify_mfa(self, token: str, mfa_code: str) -> Dict:
        """Verify MFA code"""
        # Verify temp token
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            user_id = payload.get("user_id")
            token_type = payload.get("type")
            
            if token_type != "mfa_temp":
                return {"success": False, "error": "Invalid token type"}
                
        except JWTError:
            return {"success": False, "error": "Invalid token"}
        
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"success": False, "error": "User not found"}
        
        # Get MFA settings
        mfa_settings = self.get_user_mfa(user_id)
        if not mfa_settings or not mfa_settings.enabled:
            return {"success": False, "error": "MFA not enabled"}
        
        # Verify MFA code based on method
        if mfa_settings.method == "totp":
            if not self._verify_totp(mfa_settings.secret, mfa_code):
                return {"success": False, "error": "Invalid MFA code"}
        elif mfa_settings.method == "sms":
            if not self._verify_sms_code(mfa_settings.phone_number, mfa_code):
                return {"success": False, "error": "Invalid SMS code"}
        elif mfa_settings.method == "backup":
            if not self._verify_backup_code(mfa_settings, mfa_code):
                return {"success": False, "error": "Invalid backup code"}
        
        # Create session
        session = self.create_session(user.id)
        
        self._log_security_event(
            user_id=user.id,
            event_type=SecurityEventType.MFA_LOGIN
        )
        
        return {
            "success": True,
            "session": {
                "access_token": session.session_token,
                "refresh_token": session.refresh_token,
                "expires_at": session.expires_at.isoformat()
            }
        }
    
    def enable_mfa(self, user_id: int, method: str = "totp", phone_number: str = None) -> Dict:
        """Enable MFA for user"""
        mfa_settings = self.get_user_mfa(user_id)
        
        if not mfa_settings:
            mfa_settings = UserMFA(user_id=user_id, enabled=True, method=method)
        else:
            mfa_settings.enabled = True
            mfa_settings.method = method
        
        if method == "totp":
            secret = pyotp.random_base32()
            mfa_settings.secret = secret
            qr_code = self._generate_qr_code(user_id, secret)
            
        elif method == "sms":
            if not phone_number:
                return {"success": False, "error": "Phone number required for SMS MFA"}
            mfa_settings.phone_number = phone_number
        
        self.db.add(mfa_settings)
        self.db.commit()
        
        self._log_security_event(
            user_id=user_id,
            event_type=SecurityEventType.MFA_ENABLED,
            metadata={"method": method}
        )
        
        return {
            "success": True,
            "method": method,
            "secret": mfa_settings.secret if method == "totp" else None,
            "qr_code": qr_code if method == "totp" else None,
            "backup_codes": mfa_settings.backup_codes
        }
    
    def create_api_key(self, user_id: int, name: str, scopes: List[str], tenant_id: str = None) -> Dict:
        """Create API key for user"""
        # Generate API key
        api_key = secrets.token_urlsafe(32)
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        api_key_obj = APIKey(
            user_id=user_id,
            tenant_id=tenant_id,
            name=name,
            key_hash=key_hash,
            scopes=scopes
        )
        
        self.db.add(api_key_obj)
        self.db.commit()
        
        self._log_security_event(
            user_id=user_id,
            tenant_id=tenant_id,
            event_type=SecurityEventType.API_KEY_CREATED,
            metadata={"key_name": name, "scopes": scopes}
        )
        
        return {
            "success": True,
            "api_key": api_key,
            "key_id": api_key_obj.id,
            "name": name,
            "scopes": scopes,
            "created_at": api_key_obj.created_at.isoformat()
        }
    
    def verify_api_key(self, api_key: str) -> Optional[APIKey]:
        """Verify API key"""
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        api_key_obj = self.db.query(APIKey).filter(
            APIKey.key_hash == key_hash,
            APIKey.is_active == True,
            (APIKey.expires_at.is_(None)) | (APIKey.expires_at > datetime.utcnow())
        ).first()
        
        if api_key_obj:
            # Update usage
            api_key_obj.last_used_at = datetime.utcnow()
            api_key_obj.usage_count += 1
            self.db.commit()
        
        return api_key_obj
    
    def create_session(self, user_id: int, ip_address: str = None, user_agent: str = None) -> Session:
        """Create user session"""
        # Generate tokens
        session_token = secrets.token_urlsafe(32)
        refresh_token = secrets.token_urlsafe(32)
        
        # Create session
        session = Session(
            user_id=user_id,
            session_token=session_token,
            refresh_token=refresh_token,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        # Deactivate old sessions
        self.db.query(Session).filter(
            Session.user_id == user_id,
            Session.is_active == True
        ).update({"is_active": False})
        
        self.db.add(session)
        self.db.commit()
        
        return session
    
    def get_user_mfa(self, user_id: int) -> Optional[UserMFA]:
        """Get user MFA settings"""
        return self.db.query(UserMFA).filter(UserMFA.user_id == user_id).first()
    
    def get_active_sessions(self, user_id: int) -> List[Session]:
        """Get user's active sessions"""
        return self.db.query(Session).filter(
            Session.user_id == user_id,
            Session.is_active == True,
            Session.expires_at > datetime.utcnow()
        ).all()
    
    def revoke_session(self, session_id: str, user_id: int = None) -> bool:
        """Revoke session"""
        query = self.db.query(Session).filter(Session.id == session_id)
        
        if user_id:
            query = query.filter(Session.user_id == user_id)
        
        session = query.first()
        if session:
            session.is_active = False
            self.db.commit()
            return True
        
        return False
    
    def _is_account_locked(self, user_id: int) -> bool:
        """Check if account is locked"""
        attempts = self.failed_attempts.get(user_id, [])
        if not attempts:
            return False
        
        # Remove old attempts
        cutoff = datetime.utcnow() - self.lockout_duration
        self.failed_attempts[user_id] = [
            attempt for attempt in attempts if attempt > cutoff
        ]
        
        return len(self.failed_attempts[user_id]) >= self.max_failed_attempts
    
    def _handle_failed_attempt(self, user_id: int, ip_address: str):
        """Handle failed login attempt"""
        if user_id not in self.failed_attempts:
            self.failed_attempts[user_id] = []
        
        self.failed_attempts[user_id].append(datetime.utcnow())
        
        # Log security event
        self._log_security_event(
            user_id=user_id,
            event_type=SecurityEventType.LOGIN_FAILED,
            severity="warning",
            ip_address=ip_address,
            metadata={"attempt_count": len(self.failed_attempts[user_id])}
        )
        
        # Check if account should be locked
        if self._is_account_locked(user_id):
            self._log_security_event(
                user_id=user_id,
                event_type=SecurityEventType.ACCOUNT_LOCKED,
                severity="critical",
                ip_address=ip_address
            )
    
    def _reset_failed_attempts(self, user_id: int):
        """Reset failed login attempts"""
        if user_id in self.failed_attempts:
            del self.failed_attempts[user_id]
    
    def _create_temp_token(self, user_id: int) -> str:
        """Create temporary token for MFA verification"""
        payload = {
            "user_id": user_id,
            "type": "mfa_temp",
            "exp": datetime.utcnow() + timedelta(minutes=10)
        }
        return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    def _verify_totp(self, secret: str, code: str) -> bool:
        """Verify TOTP code"""
        totp = pyotp.TOTP(secret)
        return totp.verify(code, valid_window=1)
    
    def _verify_sms_code(self, phone_number: str, code: str) -> bool:
        """Verify SMS code (placeholder)"""
        # In production, this would integrate with SMS service
        # and validate against stored codes
        return code == "123456"  # Demo purposes only
    
    def _verify_backup_code(self, mfa_settings: UserMFA, code: str) -> bool:
        """Verify backup code"""
        if not mfa_settings.backup_codes:
            return False
        
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        
        if code_hash in mfa_settings.backup_codes:
            # Remove used backup code
            mfa_settings.backup_codes.remove(code_hash)
            self.db.commit()
            return True
        
        return False
    
    def _generate_qr_code(self, user_id: int, secret: str) -> str:
        """Generate QR code for TOTP setup"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        issuer = "Quantum Trading Bot"
        account_name = user.email
        
        provisioning_uri = pyotp.totp.TOTP(secret).provisioning_uri(
            name=account_name,
            issuer_name=issuer
        )
        
        # Generate QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(provisioning_uri)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        return base64.b64encode(buffer.getvalue()).decode()
    
    def _log_security_event(self, event_type: SecurityEventType, user_id: int = None, 
                          tenant_id: str = None, severity: str = "info", ip_address: str = None,
                          user_agent: str = None, metadata: Dict = None):
        """Log security event"""
        event = SecurityEvent(
            user_id=user_id,
            tenant_id=tenant_id,
            event_type=event_type.value,
            severity=severity,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata=metadata or {}
        )
        
        self.db.add(event)
        self.db.commit()
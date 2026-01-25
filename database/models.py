from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Float, Numeric
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Session(Base):
    """Session model for storing browser sessions"""
    __tablename__ = 'sessions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(255), unique=True, nullable=False, index=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=True, index=True)
    device_id = Column(String(255), nullable=True)
    session_data = Column(Text, nullable=True)  # JSON string of session data
    cookies = Column(Text, nullable=True)  # JSON string of cookies
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    
    # Relationships
    team = relationship("Team", back_populates="sessions")


class LoginAttempt(Base):
    """Login attempt tracking"""
    __tablename__ = 'login_attempts'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False, index=True)
    session_id = Column(String(255), nullable=True)
    status = Column(String(50), nullable=False)  # success, failed, otp_required
    otp_required = Column(Boolean, default=False)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="login_attempts")


class Team(Base):
    """Team model for managing bot teams"""
    __tablename__ = 'teams'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    management_credential = relationship("ManagementCredential", back_populates="team", uselist=False)
    reddy_credential = relationship("ReddyCredential", back_populates="team", uselist=False)
    devices = relationship("Device", back_populates="team")
    wallets = relationship("Wallet", back_populates="team")
    team_status = relationship("TeamStatus", back_populates="team", uselist=False)
    team_rules = relationship("TeamRules", back_populates="team", uselist=False)
    transactions = relationship("Transaction", back_populates="team")
    sessions = relationship("Session", back_populates="team")
    login_attempts = relationship("LoginAttempt", back_populates="team")


class ManagementCredential(Base):
    """Management.io credentials - one per team"""
    __tablename__ = 'management_credentials'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False, unique=True, index=True)
    username = Column(String(255), nullable=False)
    password = Column(String(255), nullable=False)  # Should be encrypted in production
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="management_credential")


class ReddyCredential(Base):
    """Reddy OTP service credentials - one per team"""
    __tablename__ = 'reddy_credentials'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False, unique=True, index=True)
    api_key = Column(String(255), nullable=False)  # Reddy API key
    api_secret = Column(String(255), nullable=True)  # Reddy API secret if needed
    phone_number = Column(String(50), nullable=True)  # Phone number for OTP
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="reddy_credential")


class Device(Base):
    """Device model - each team can have multiple devices, but only one active at a time"""
    __tablename__ = 'devices'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False, index=True)
    device_id = Column(String(255), nullable=False, unique=True, index=True)  # ADB device ID
    name = Column(String(255), nullable=True)  # Friendly name
    model = Column(String(255), nullable=True)  # Device model
    is_active = Column(Boolean, default=True, index=True)
    is_available = Column(Boolean, default=True, index=True)  # Available for assignment
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="devices")
    wallets = relationship("Wallet", back_populates="device")


class Wallet(Base):
    """Wallet/SIM model - each device can have multiple wallets (typically 2 SIMs)"""
    __tablename__ = 'wallets'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False, index=True)
    device_id = Column(Integer, ForeignKey('devices.id'), nullable=True, index=True)
    wallet_type = Column(String(50), nullable=False)  # bkash, rocket, nagad, upay, etc.
    phone_number = Column(String(50), nullable=False, unique=True, index=True)
    pin = Column(String(50), nullable=True)  # Wallet PIN (should be encrypted)
    balance = Column(Numeric(10, 2), default=0.00)  # Current balance
    last_balance_check = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="wallets")
    device = relationship("Device", back_populates="wallets")
    transactions = relationship("Transaction", back_populates="wallet")


class TeamStatus(Base):
    """Team status tracking - ensures one active device/wallet per team"""
    __tablename__ = 'team_status'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False, unique=True, index=True)
    active_device_id = Column(Integer, ForeignKey('devices.id'), nullable=True, index=True)
    active_wallet_id = Column(Integer, ForeignKey('wallets.id'), nullable=True, index=True)
    is_processing = Column(Boolean, default=False, index=True)  # Currently processing deposit/withdrawal
    last_action_at = Column(DateTime, nullable=True)
    last_action_type = Column(String(50), nullable=True)  # deposit, withdrawal, login, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="team_status")
    active_device = relationship("Device", foreign_keys=[active_device_id])
    active_wallet = relationship("Wallet", foreign_keys=[active_wallet_id])


class Transaction(Base):
    """Transaction history for deposits and withdrawals"""
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False, index=True)
    wallet_id = Column(Integer, ForeignKey('wallets.id'), nullable=False, index=True)
    device_id = Column(Integer, ForeignKey('devices.id'), nullable=True, index=True)
    transaction_id = Column(String(255), nullable=True, index=True)  # Management.io transaction ID
    amount = Column(Numeric(10, 2), nullable=False)
    transaction_type = Column(String(50), nullable=False, index=True)  # deposit, withdrawal
    status = Column(String(50), nullable=False, index=True)  # pending, approved, failed, completed
    balance_before = Column(Numeric(10, 2), nullable=True)
    balance_after = Column(Numeric(10, 2), nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="transactions")
    wallet = relationship("Wallet", back_populates="transactions")
    device = relationship("Device")


class TeamRules(Base):
    """Team rules and configuration for Safe/Unsafe mode"""
    __tablename__ = 'team_rules'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    team_id = Column(Integer, ForeignKey('teams.id'), nullable=False, unique=True, index=True)
    mode = Column(String(50), default='safe', nullable=False, index=True)  # safe, unsafe
    max_daily_limit = Column(Numeric(10, 2), nullable=True)  # Maximum daily transaction limit
    allow_duplicates = Column(Boolean, default=False)  # Allow duplicate transactions
    time_gap_seconds = Column(Integer, default=60)  # Minimum time gap between transactions
    max_amount_per_transaction = Column(Numeric(10, 2), nullable=True)  # Max amount per transaction
    require_balance_check = Column(Boolean, default=True)  # Require balance check before transaction
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="team_rules")


class Admin(Base):
    """Admin/User model for web panel authentication"""
    __tablename__ = 'admins'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)  # Hashed password
    email = Column(String(255), nullable=True)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    is_super_admin = Column(Boolean, default=False)  # Super admin has all permissions
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

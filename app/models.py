from typing import Optional, List
from datetime import datetime
from sqlmodel import Field, SQLModel, Relationship

class UserBase(SQLModel):
    email: str = Field(unique=True, index=True)
    fullName: str
    subscriptionStatus: str = Field(default="inactive")
    plan: Optional[str] = None
    stripeSessionId: Optional[str] = Field(default=None) # Start of unique constraint logic if needed

class User(UserBase, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    passwordHash: Optional[str] = None
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    updatedAt: datetime = Field(default_factory=datetime.utcnow)

    assessments: List["Assessment"] = Relationship(back_populates="user")
    payments: List["Payment"] = Relationship(back_populates="user")
    monitoringArea: Optional["MonitoringArea"] = Relationship(back_populates="user")

class MonitoringAreaBase(SQLModel):
    startArea: str
    startLat: Optional[float] = None
    startLon: Optional[float] = None
    endArea: str
    endLat: Optional[float] = None
    endLon: Optional[float] = None
    
    # Aggregated Metrics
    averageTemperature: Optional[str] = None
    averageWindSpeed: Optional[str] = None
    averagePressure: Optional[str] = None
    
    # AI Analysis
    riskLevel: Optional[str] = Field(default="Unknown") # Low, Medium, High
    areaAiSummary: Optional[str] = Field(default="AI analysis pending")
    
    cachedWeatherData: Optional[str] = None

class MonitoringArea(MonitoringAreaBase, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    userId: str = Field(foreign_key="user.id", unique=True)
    createdAt: datetime = Field(default_factory=datetime.utcnow)
    updatedAt: datetime = Field(default_factory=datetime.utcnow)

    user: User = Relationship(back_populates="monitoringArea")

class AssessmentBase(SQLModel):
    location: str
    propertyValue: float
    riskScore: float
    hazardScore: float
    exposureScore: float
    aiAnalysis: str

class Assessment(AssessmentBase, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    userId: str = Field(foreign_key="user.id")
    createdAt: datetime = Field(default_factory=datetime.utcnow)

    user: User = Relationship(back_populates="assessments")

class PaymentBase(SQLModel):
    amount: float
    currency: str
    status: str
    reference: str = Field(unique=True)

class Payment(PaymentBase, table=True):
    id: Optional[str] = Field(default=None, primary_key=True)
    userId: str = Field(foreign_key="user.id")
    createdAt: datetime = Field(default_factory=datetime.utcnow)

    user: User = Relationship(back_populates="payments")

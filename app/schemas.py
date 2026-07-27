from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field

Role = Literal["student", "corporate", "enterprise", "university", "trainer", "admin"]


class RegisterIn(BaseModel):
    role: Role
    name: str = Field(min_length=2, max_length=200)
    company: str = ""
    university: str = ""
    email: EmailStr
    mobile: str
    country: str = "India"
    password: str
    confirm_password: str
    captcha_token: str
    terms_accepted: bool
    privacy_accepted: bool


class VerifyEmailIn(BaseModel):
    email: EmailStr
    token: str = ""
    otp: str = ""


class ResendIn(BaseModel):
    email: EmailStr


class LoginIn(BaseModel):
    username_or_email: str
    password: str
    captcha_token: str = "local"
    otp: str = ""


class ForgotIn(BaseModel):
    email: EmailStr


class ResetIn(BaseModel):
    email: EmailStr
    token: str
    new_password: str
    confirm_password: str


class CartAddIn(BaseModel):
    product_id: str
    quantity: int = 1


class CouponIn(BaseModel):
    code: str


class CheckoutIn(BaseModel):
    coupon_code: str = ""
    provider: Literal["razorpay", "stripe", "paypal", "upi", "netbanking", "card", "demo"] = "demo"


class LicenseActivateIn(BaseModel):
    license_key: str
    activation_code: str
    hwid: str
    fingerprint: str = ""
    offline: bool = False


class LabBookIn(BaseModel):
    product_id: str
    starts_at: datetime
    ends_at: datetime


class AssignmentSubmitIn(BaseModel):
    assignment_id: str
    content: str = ""


class JobApplyIn(BaseModel):
    job_id: str
    resume_text: str = ""

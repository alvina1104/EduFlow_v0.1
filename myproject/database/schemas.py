from datetime import date, datetime, time
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from .models import (UserRole, PaymentStatus, ContractStatus,
                     StudentGroupHistoryKind, PersonalInfoStatus, ContractType)
from pydantic import UUID4


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class NotificationResponseSchema(BaseSchema):
    id: int
    type: str
    title: str
    message: str
    is_read: bool
    created_at: datetime


class UserCreateSchema(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)
    role: UserRole = UserRole.STUDENT


class UserLoginSchema(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=128)


class UserUpdateSchema(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    password: str | None = Field(default=None, min_length=8, max_length=128)
    is_active: bool | None = None


class UserResponseSchema(BaseSchema):
    id: int
    username: str
    role: UserRole
    is_active: bool


class UserMeResponseSchema(UserResponseSchema):
    student_id: int | None = None


class TokenResponseSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequestSchema(BaseModel):
    refresh_token: str


class PersonalInfoCreateSchema(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    middle_name: str | None = Field(default=None, max_length=100)
    phone: str = Field(min_length=5, max_length=20)
    birth_date: date
    birth_place: str | None = Field(default=None, max_length=150)
    address: str | None = Field(default=None, max_length=255)
    registration_address: str | None = Field(default=None, max_length=255)


class PersonalInfoResponseSchema(BaseSchema):
    id: int
    student_id: int
    first_name: str
    last_name: str
    middle_name: str | None
    phone: str
    birth_date: date
    birth_place: str | None
    address: str | None
    registration_address: str | None
    status: PersonalInfoStatus
    review_comment: str | None
    reviewed_by_admin_id: int | None
    reviewed_at: datetime | None


class PersonalInfoReviewSchema(BaseModel):
    status: Literal[PersonalInfoStatus.APPROVED, PersonalInfoStatus.REVISION]
    comment: str | None = Field(default=None, max_length=500)


class StudentCreateSchema(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)
    student_number: str = Field(min_length=1, max_length=30)
    group_id: int | None = None
    personal_info: PersonalInfoCreateSchema | None = None


class StudentUpdateSchema(BaseModel):
    group_id: int | None = None
    student_number: str | None = Field(default=None, min_length=1, max_length=30)


class StudentGroupHistoryResponseSchema(BaseSchema):
    id: int
    group_id: int
    kind: StudentGroupHistoryKind
    from_date: date | None
    to_date: date | None
    reason: str | None


class StudentResponseSchema(BaseSchema):
    id: int
    user_id: int
    group_id: int | None
    student_number: str
    mentor_name: str | None = None
    personal_info: PersonalInfoResponseSchema | None
    group_history: list[StudentGroupHistoryResponseSchema]


class GroupCreateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    course_name: str = Field(min_length=1, max_length=150)
    mentor_name: str | None = Field(default=None, max_length=150)
    start_date: date
    end_date: date | None = None


class ScheduleResponseSchema(BaseSchema):
    id: int
    group_id: int
    title: str
    weekday: str
    start_time: time
    end_time: time


class GroupResponseSchema(BaseSchema):
    id: int
    name: str
    course_name: str
    mentor_name: str | None = None
    start_date: date
    end_date: date | None
    schedules: list[ScheduleResponseSchema]


class ContractCreateSchema(BaseModel):
    student_id: int = Field(gt=0)
    total_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    monthly_payment: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    duration_months: int = Field(gt=0)
    start_date: date
    payment_day: int | None = Field(default=None, ge=1, le=28)
    type: ContractType = ContractType.ACADEMY
    installment_count: int | None = Field(default=None, ge=2, le=3)

    @model_validator(mode="after")
    def validate_installments(self):
        if self.type == ContractType.COLLEGE and self.installment_count is None:
            self.installment_count = 2
        if self.type == ContractType.ACADEMY and self.installment_count is not None:
            raise ValueError("Для академии количество взносов не указывается")
        return self



class AcademicLeaveCreateSchema(BaseModel):
    start_date: date
    end_date: date
    reason: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("Дата окончания раньше даты начала")
        return self


class AcademicLeaveResponseSchema(BaseSchema):
    id: int
    contract_id: int
    start_date: date
    end_date: date
    reason: str | None
    created_by_admin_id: int
    created_at: datetime
    cancelled_at: datetime | None



class ContractResponseSchema(BaseSchema):
    id: int
    student_id: int
    total_amount: Decimal
    monthly_payment: Decimal
    duration_months: int
    start_date: date
    status: ContractStatus
    created_at: datetime
    payment_day: int | None
    installment_count: int | None = None
    academic_leaves: list[AcademicLeaveResponseSchema]
    type: ContractType




class PaymentCreateSchema(BaseModel):
    request_id: UUID4
    contract_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    payment_method: Literal["finik", "cash"] | None = None
    payment_month: str | None = Field(
        default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"
    )



class PaymentStatusUpdateSchema(BaseModel):
    status: PaymentStatus



class PaymentAllocationResponseSchema(BaseSchema):
    id: int
    period_index: int
    payment_month: str | None
    amount: Decimal


class PaymentResponseSchema(BaseSchema):
    id: int
    contract_id: int
    request_id: str | None
    created_by_user_id: int | None
    amount: Decimal
    status: PaymentStatus
    payment_method: str | None
    created_at: datetime
    paid_at: datetime | None
    confirmed_by_admin_id: int | None
    payment_month: str
    allocations: list[PaymentAllocationResponseSchema] = Field(default_factory=list)


class StudentContractDetailResponseSchema(ContractResponseSchema):
    payments: list[PaymentResponseSchema] = Field(default_factory=list)


class StudentDetailResponseSchema(StudentResponseSchema):
    group: GroupResponseSchema | None = None
    contracts: list[StudentContractDetailResponseSchema] = Field(default_factory=list)


class ScheduleCreateSchema(BaseModel):
    group_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=150)
    weekday: Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    start_time: time
    end_time: time

    @model_validator(mode="after")
    def check_time(self):
        if self.start_time >= self.end_time:
            raise ValueError("Время начала должно быть раньше времени окончания")
        return self


class FinikPaymentCreateSchema(BaseModel):
    request_id: UUID4
    contract_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    payment_month: str | None = Field(
        default=None, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"
    )


class FinikResolveSchema(BaseModel):
    action: Literal["confirm", "reject"]
    provider_transaction_id: str | None = Field(default=None, max_length=150)
    comment: str | None = Field(default=None, max_length=300)
    evidence_reference: str | None = Field(default=None, max_length=150)

    @model_validator(mode="after")
    def require_resolution_audit(self):
        if not self.comment or not self.comment.strip():
            raise ValueError("Укажите комментарий к ручной сверке")
        if self.action == "confirm" and (
            not self.evidence_reference or not self.evidence_reference.strip()
        ):
            raise ValueError("Для подтверждения укажите ссылку на доказательство сверки")
        return self


class FinikTransactionResponseSchema(BaseSchema):
    id: int
    payment_id: int
    provider_payment_id: str
    provider_transaction_id: str | None
    provider_operation_id: str | None
    status: str
    payment_url: str | None
    review_reason: str | None
    resolved_by_admin_id: int | None
    resolved_at: datetime | None
    admin_comment: str | None
    created_at: datetime
    confirmed_at: datetime | None


class FinikReceiptResponseSchema(BaseSchema):
    """Internal EduFlow payment confirmation; NOT Finik's original receipt."""
    receipt_number: str
    payment_id: int
    amount: Decimal
    currency: str
    provider_transaction_id: str
    provider_operation_id: str | None
    provider_paid_at: datetime | None
    confirmed_at: datetime
    verification_source: str
    allocation_snapshot: list[dict]
    created_at: datetime


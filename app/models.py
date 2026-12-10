import uuid

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from .extensions import db


class Tenant(db.Model):
    __tablename__ = "tenants"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_type = db.Column(db.String(32), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(32), nullable=False, default="active")
    __table_args__ = (UniqueConstraint("id", name="uq_tenants_id"),)


class Organization(db.Model):
    __tablename__ = "organizations"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = db.Column(UUID(as_uuid=True), nullable=False)
    parent_organization_id = db.Column(UUID(as_uuid=True), nullable=True)
    name = db.Column(db.String(200), nullable=False)
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_organizations_tenant_id_id"),
        ForeignKeyConstraint(["tenant_id", "parent_organization_id"], ["organizations.tenant_id", "organizations.id"], name="fk_organizations_parent_same_tenant"),
        ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_organizations_tenant"),
    )


class Facility(db.Model):
    __tablename__ = "facilities"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = db.Column(UUID(as_uuid=True), nullable=False)
    organization_id = db.Column(UUID(as_uuid=True), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(32), nullable=False, default="active")
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_facilities_tenant_id_id"),
        UniqueConstraint("tenant_id", "id", "organization_id", name="uq_facilities_scope"),
        UniqueConstraint("tenant_id", "organization_id", "name", name="uq_facilities_org_name"),
        ForeignKeyConstraint(["tenant_id", "organization_id"], ["organizations.tenant_id", "organizations.id"], name="fk_facilities_organization_same_tenant"),
    )


class UserAccount(db.Model):
    __tablename__ = "user_accounts"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = db.Column(db.String(320), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(32), nullable=False, default="active")


class Membership(db.Model):
    __tablename__ = "memberships"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = db.Column(UUID(as_uuid=True), nullable=False)
    user_id = db.Column(UUID(as_uuid=True), nullable=False)
    status = db.Column(db.String(32), nullable=False, default="active")
    active_from = db.Column(db.DateTime(timezone=True), nullable=False)
    active_until = db.Column(db.DateTime(timezone=True), nullable=True)
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_memberships_tenant_id_id"),
        UniqueConstraint("tenant_id", "id", "user_id", name="uq_memberships_scope"),
        ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_memberships_tenant"),
        ForeignKeyConstraint(["user_id"], ["user_accounts.id"], name="fk_memberships_user"),
        Index("uq_memberships_active_user_tenant", "tenant_id", "user_id", unique=True, postgresql_where=db.text("status = 'active'")),
    )


class OrganizationalAssignment(db.Model):
    __tablename__ = "organizational_assignments"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = db.Column(UUID(as_uuid=True), nullable=False)
    membership_id = db.Column(UUID(as_uuid=True), nullable=False)
    organization_id = db.Column(UUID(as_uuid=True), nullable=False)
    facility_id = db.Column(UUID(as_uuid=True), nullable=True)
    status = db.Column(db.String(32), nullable=False, default="active")
    active_from = db.Column(db.DateTime(timezone=True), nullable=False)
    active_until = db.Column(db.DateTime(timezone=True), nullable=True)
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_assignments_tenant_id_id"),
        UniqueConstraint("tenant_id", "id", "membership_id", name="uq_assignments_membership_scope"),
        ForeignKeyConstraint(["tenant_id", "membership_id"], ["memberships.tenant_id", "memberships.id"], name="fk_assignments_membership_same_tenant"),
        ForeignKeyConstraint(["tenant_id", "organization_id"], ["organizations.tenant_id", "organizations.id"], name="fk_assignments_organization_same_tenant"),
        ForeignKeyConstraint(["tenant_id", "facility_id", "organization_id"], ["facilities.tenant_id", "facilities.id", "facilities.organization_id"], name="fk_assignments_facility_organization_same_tenant"),
        Index("uq_assignments_active_org_scope", "membership_id", "organization_id", unique=True, postgresql_where=db.text("status = 'active' AND facility_id IS NULL")),
        Index("uq_assignments_active_facility_scope", "membership_id", "organization_id", "facility_id", unique=True, postgresql_where=db.text("status = 'active' AND facility_id IS NOT NULL")),
    )


class Role(db.Model):
    __tablename__ = "roles"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(80), nullable=False, unique=True)


class Permission(db.Model):
    __tablename__ = "permissions"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    identifier = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(500), nullable=False)


class RolePermission(db.Model):
    __tablename__ = "role_permissions"
    role_id = db.Column(UUID(as_uuid=True), primary_key=True)
    permission_id = db.Column(UUID(as_uuid=True), primary_key=True)
    __table_args__ = (
        ForeignKeyConstraint(["role_id"], ["roles.id"], name="fk_role_permissions_role"),
        ForeignKeyConstraint(["permission_id"], ["permissions.id"], name="fk_role_permissions_permission"),
    )


class MembershipRole(db.Model):
    __tablename__ = "membership_roles"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = db.Column(UUID(as_uuid=True), nullable=False)
    organizational_assignment_id = db.Column(UUID(as_uuid=True), nullable=False)
    role_id = db.Column(UUID(as_uuid=True), nullable=False)
    __table_args__ = (
        UniqueConstraint("organizational_assignment_id", "role_id", name="uq_membership_roles_assignment_role"),
        ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_membership_roles_tenant"),
        ForeignKeyConstraint(["tenant_id", "organizational_assignment_id"], ["organizational_assignments.tenant_id", "organizational_assignments.id"], name="fk_membership_roles_assignment_same_tenant"),
        ForeignKeyConstraint(["role_id"], ["roles.id"], name="fk_membership_roles_role"),
    )


class Patient(db.Model):
    __tablename__ = "patients"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = db.Column(UUID(as_uuid=True), nullable=False)
    facility_id = db.Column(UUID(as_uuid=True), nullable=False)
    synthetic_reference = db.Column(db.String(100), nullable=False)
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_patients_tenant_id_id"),
        UniqueConstraint("tenant_id", "id", "facility_id", name="uq_patients_scope"),
        UniqueConstraint("tenant_id", "synthetic_reference", name="uq_patients_reference"),
        ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_patients_tenant"),
        ForeignKeyConstraint(["tenant_id", "facility_id"], ["facilities.tenant_id", "facilities.id"], name="fk_patients_facility_same_tenant"),
    )


class HealthcareRecord(db.Model):
    __tablename__ = "healthcare_records"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = db.Column(UUID(as_uuid=True), nullable=False)
    patient_id = db.Column(UUID(as_uuid=True), nullable=False)
    facility_id = db.Column(UUID(as_uuid=True), nullable=False)
    synthetic_data = db.Column(db.JSON, nullable=False)
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_records_tenant_id_id"),
        ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_records_tenant"),
        ForeignKeyConstraint(["tenant_id", "patient_id", "facility_id"], ["patients.tenant_id", "patients.id", "patients.facility_id"], name="fk_records_patient_facility_same_tenant"),
    )


class PatientCareAssignment(db.Model):
    __tablename__ = "patient_care_assignments"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = db.Column(UUID(as_uuid=True), nullable=False)
    patient_id = db.Column(UUID(as_uuid=True), nullable=False)
    membership_id = db.Column(UUID(as_uuid=True), nullable=False)
    organizational_assignment_id = db.Column(UUID(as_uuid=True), nullable=False)
    facility_id = db.Column(UUID(as_uuid=True), nullable=False)
    status = db.Column(db.String(32), nullable=False, default="active")
    active_from = db.Column(db.DateTime(timezone=True), nullable=False)
    active_until = db.Column(db.DateTime(timezone=True), nullable=True)
    __table_args__ = (
        UniqueConstraint("tenant_id", "id", name="uq_care_assignments_tenant_id_id"),
        UniqueConstraint("membership_id", "patient_id", "organizational_assignment_id", name="uq_care_assignments_scope"),
        ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_care_assignments_tenant"),
        ForeignKeyConstraint(["tenant_id", "patient_id", "facility_id"], ["patients.tenant_id", "patients.id", "patients.facility_id"], name="fk_care_assignments_patient_facility_same_tenant"),
        ForeignKeyConstraint(["tenant_id", "organizational_assignment_id", "membership_id"], ["organizational_assignments.tenant_id", "organizational_assignments.id", "organizational_assignments.membership_id"], name="fk_care_assignments_assignment_membership_same_tenant"),
        ForeignKeyConstraint(["tenant_id", "organizational_assignment_id", "facility_id"], ["organizational_assignments.tenant_id", "organizational_assignments.id", "organizational_assignments.facility_id"], name="fk_care_assignments_assignment_facility"),
        CheckConstraint("facility_id IS NOT NULL", name="ck_care_assignments_facility_required"),
    )


class AuditEvent(db.Model):
    __tablename__ = "audit_events"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = db.Column(UUID(as_uuid=True), nullable=True)
    actor_user_id = db.Column(UUID(as_uuid=True), nullable=True)
    membership_id = db.Column(UUID(as_uuid=True), nullable=True)
    organizational_assignment_id = db.Column(UUID(as_uuid=True), nullable=True)
    active_context_id = db.Column(UUID(as_uuid=True), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    target_type = db.Column(db.String(100), nullable=False)
    target_id = db.Column(UUID(as_uuid=True), nullable=True)
    outcome = db.Column(db.String(32), nullable=False)
    reason_code = db.Column(db.String(100), nullable=True)
    correlation_id = db.Column(UUID(as_uuid=True), nullable=False, default=uuid.uuid4)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, server_default=db.func.now())
    __table_args__ = (
        ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_audit_events_tenant"),
        ForeignKeyConstraint(["actor_user_id"], ["user_accounts.id"], name="fk_audit_events_actor"),
        ForeignKeyConstraint(["tenant_id", "membership_id"], ["memberships.tenant_id", "memberships.id"], name="fk_audit_events_membership_same_tenant"),
        ForeignKeyConstraint(["tenant_id", "organizational_assignment_id"], ["organizational_assignments.tenant_id", "organizational_assignments.id"], name="fk_audit_events_assignment_same_tenant"),
        Index("ix_audit_events_tenant_created", "tenant_id", "created_at"),
        Index("ix_audit_events_actor_created", "actor_user_id", "created_at"),
        Index("ix_audit_events_correlation", "correlation_id"),
    )

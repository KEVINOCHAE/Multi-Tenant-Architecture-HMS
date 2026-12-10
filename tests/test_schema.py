import os
import subprocess
import sys
import uuid
from datetime import datetime, timezone

import pytest
from sqlalchemy import inspect, select
from sqlalchemy.exc import IntegrityError

if not os.getenv("DATABASE_URL"):
    pytest.skip("DATABASE_URL is required for PostgreSQL integration tests", allow_module_level=True)

from app import create_app
from app.extensions import db
from app.models import (
    Facility,
    HealthcareRecord,
    Membership,
    MembershipRole,
    OrganizationalAssignment,
    Organization,
    Patient,
    PatientCareAssignment,
    Permission,
    Role,
    RolePermission,
    Tenant,
    UserAccount,
)


pytestmark = pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="DATABASE_URL is required for PostgreSQL integration tests",
)


@pytest.fixture()
def app():
    application = create_app()
    with application.app_context():
        yield application


@pytest.fixture()
def session(app):
    db.drop_all()
    db.create_all()
    try:
        yield db.session
    finally:
        db.session.rollback()
        db.drop_all()
        db.session.remove()


def make_tenant_graph(session):
    tenant = Tenant(tenant_type="public_authority", name=f"Tenant {uuid.uuid4()}")
    org = Organization(tenant_id=tenant.id, name="Authority")
    facility = Facility(tenant_id=tenant.id, organization_id=org.id, name="Facility A")
    user = UserAccount(email=f"{uuid.uuid4()}@example.test")
    membership = Membership(
        tenant_id=tenant.id,
        user_id=user.id,
        active_from=datetime.now(timezone.utc),
    )
    session.add_all([tenant, org, facility, user, membership])
    session.flush()
    return tenant, org, facility, user, membership


def test_connection_and_all_phase_one_tables(session):
    tables = set(inspect(session.bind).get_table_names())
    expected = {
        "tenants", "organizations", "facilities", "user_accounts", "memberships",
        "organizational_assignments", "roles", "permissions", "role_permissions",
        "membership_roles", "patient_care_assignments", "audit_events",
    }
    assert expected.issubset(tables)


def test_valid_tenant_structure_and_nullable_organization_scope(session):
    tenant, org, facility, _, membership = make_tenant_graph(session)
    assignment = OrganizationalAssignment(
        tenant_id=tenant.id,
        membership_id=membership.id,
        organization_id=org.id,
        facility_id=None,
        active_from=datetime.now(timezone.utc),
    )
    session.add(assignment)
    session.commit()
    assert assignment.facility_id is None


def test_cross_tenant_relationships_are_rejected(session):
    tenant_a, org_a, facility_a, _, membership_a = make_tenant_graph(session)
    tenant_b, org_b, facility_b, _, membership_b = make_tenant_graph(session)
    assignment = OrganizationalAssignment(
        tenant_id=tenant_a.id,
        membership_id=membership_a.id,
        organization_id=org_b.id,
        facility_id=facility_b.id,
        active_from=datetime.now(timezone.utc),
    )
    session.add(assignment)
    with pytest.raises(IntegrityError):
        session.commit()


def test_unrelated_facility_and_organization_are_rejected(session):
    tenant, org, facility, _, membership = make_tenant_graph(session)
    other_org = Organization(tenant_id=tenant.id, name="Other Authority")
    session.add(other_org)
    session.flush()
    assignment = OrganizationalAssignment(
        tenant_id=tenant.id,
        membership_id=membership.id,
        organization_id=other_org.id,
        facility_id=facility.id,
        active_from=datetime.now(timezone.utc),
    )
    session.add(assignment)
    with pytest.raises(IntegrityError):
        session.commit()


def test_patient_care_assignment_matches_membership_assignment_and_facility(session):
    tenant, org, facility, _, membership = make_tenant_graph(session)
    assignment = OrganizationalAssignment(
        tenant_id=tenant.id,
        membership_id=membership.id,
        organization_id=org.id,
        facility_id=facility.id,
        active_from=datetime.now(timezone.utc),
    )
    patient = Patient(tenant_id=tenant.id, facility_id=facility.id, synthetic_reference=str(uuid.uuid4()))
    session.add_all([assignment, patient])
    session.flush()
    care = PatientCareAssignment(
        tenant_id=tenant.id,
        patient_id=patient.id,
        membership_id=membership.id,
        organizational_assignment_id=assignment.id,
        facility_id=facility.id,
        active_from=datetime.now(timezone.utc),
    )
    session.add(care)
    session.commit()


def test_record_and_role_relationships_are_valid(session):
    tenant, org, facility, _, membership = make_tenant_graph(session)
    assignment = OrganizationalAssignment(
        tenant_id=tenant.id, membership_id=membership.id, organization_id=org.id,
        facility_id=facility.id, active_from=datetime.now(timezone.utc),
    )
    patient = Patient(tenant_id=tenant.id, facility_id=facility.id, synthetic_reference=str(uuid.uuid4()))
    role = Role(name=f"clinician-{uuid.uuid4()}")
    permission = Permission(identifier=f"record.read.{uuid.uuid4()}", description="test")
    session.add_all([assignment, patient, role, permission])
    session.flush()
    session.add_all([
        HealthcareRecord(tenant_id=tenant.id, patient_id=patient.id, facility_id=facility.id, synthetic_data={"synthetic": True}),
        MembershipRole(tenant_id=tenant.id, organizational_assignment_id=assignment.id, role_id=role.id),
        RolePermission(role_id=role.id, permission_id=permission.id),
    ])
    session.commit()


def test_migration_command_is_available(app):
    environment = os.environ.copy()
    result = subprocess.run(
        [sys.executable, "-m", "flask", "--app", "app:create_app", "db", "upgrade"],
        cwd=os.path.dirname(os.path.dirname(__file__)),
        env=environment,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr

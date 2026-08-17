from sqlalchemy import func, select
from app.models import IdentityChange, IdentityEntity
from app.services.performance import measure_large_demo


def test_large_demo_dataset_executes(db):
    result = measure_large_demo(db)
    assert db.scalar(select(func.count()).select_from(IdentityEntity)) == 596
    assert db.scalar(select(func.count()).select_from(IdentityChange)) == 1001
    assert result["status"] == "CLOSURE_FAILED"
    assert result["residual_authority_count"] == 1
    assert result["assessment_seconds"] < 10


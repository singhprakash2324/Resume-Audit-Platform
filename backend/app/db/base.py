from app.db.base_class import Base  # noqa: F401

# Central place to import all models so Base has them registered
# and Alembic / create_all can discover every table.
from app.models.audit import Audit, CategoryScore, SectionScore, JobMatch  # noqa: F401
from app.models.job_description import JobDescription  # noqa: F401
from app.models.recommendation import Recommendation  # noqa: F401
from app.models.resume import Resume  # noqa: F401
from app.models.user import User  # noqa: F401

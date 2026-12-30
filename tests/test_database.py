from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import database
import logic

engine = create_engine("sqlite:///:memory:")
database.Base.metadata.create_all(engine)
TestSession = sessionmaker(bind=engine)


def test_add_and_get_record():
    session = TestSession()
    database.add_record(session, "Картофель", 2025, 50.0, 300.0,
                        logic.get_waste_percent("Картофель"), 20930.0, 1000.0)
    records = database.get_records(session, culture="Картофель", year=2025)
    assert len(records) == 1
    assert records[0].cost_per_cent == 1000.0

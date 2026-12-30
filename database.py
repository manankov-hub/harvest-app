import os
from sqlalchemy import create_engine, Column, Integer, Float, String
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "harvest.db")
engine = create_engine("sqlite:///" + DB_PATH)
Base = declarative_base()
Session = sessionmaker(bind=engine)


class Record(Base):
    """Таблица records: исходные данные и расчётные показатели."""
    __tablename__ = "records"

    id = Column(Integer, primary_key=True)
    culture = Column(String, nullable=False)        # культура
    year = Column(Integer, nullable=False)          # год
    area = Column(Float, nullable=False)            # площадь посева, га
    yield_c = Column(Float, nullable=False)         # урожайность, ц/га
    waste = Column(Float, nullable=False)           # процент отходов, %
    costs = Column(Float, nullable=False)           # затраты, тыс. руб.
    cost_per_cent = Column(Float, nullable=False)   # себестоимость 1 ц, руб.


def init_db():
    """Создаёт таблицы, если их ещё нет."""
    Base.metadata.create_all(engine)


def add_record(session, culture, year, area, yield_c, waste, costs,
               cost_per_cent):
    """Сохраняет одну запись в таблицу records."""
    record = Record(culture=culture, year=year, area=area, yield_c=yield_c,
                    waste=waste, costs=costs, cost_per_cent=cost_per_cent)
    session.add(record)
    session.commit()
    return record


def get_records(session, culture=None, year=None):
    """Читает записи с фильтрами по культуре и/или году."""
    query = session.query(Record)
    if culture:
        query = query.filter(Record.culture == culture)
    if year:
        query = query.filter(Record.year == year)
    return query.order_by(Record.year).all()

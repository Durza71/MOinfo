from database.session import engine
from database.tables.bills import get_all_policy_areas
from sqlalchemy.orm import Session


with Session(engine) as session:
    print(get_all_policy_areas(session))
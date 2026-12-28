import csv
import sys

from flask import Flask
from flask import render_template
from flask_bootstrap import Bootstrap

from sqlalchemy import create_engine
from sqlalchemy import MetaData
from sqlalchemy import select
from sqlalchemy import Table
from sqlalchemy.orm import DeclarativeBase


DBFILE = sys.argv[1]

app = Flask(__name__)
bootstrap = Bootstrap(app)
engine = create_engine(f"sqlite+pysqlite:///{DBFILE}", echo=True, future=True)

class Base(DeclarativeBase):
    pass

metadata_obj = Base.metadata
registry = Base.registry

works_table = Table('works', metadata_obj, autoload_with=engine)
manuscripts_table = Table('manuscripts', metadata_obj, autoload_with=engine)
repositories_table = Table('repositories', metadata_obj, autoload_with=engine)
countries_table = Table('countries', metadata_obj, autoload_with=engine)
cities_table = Table('cities', metadata_obj, autoload_with=engine)
entries_table = Table('entries', metadata_obj, autoload_with=engine)

'''
registry.map_imperatively(
    Repository,
    repositories,
    properties={"city": relationship("City", back_populates="repositories")},
)

registry.map_imperatively(
    City,
    cities,
    properties={"country": relationship("Country", back_populates="cities")},
)
'''

@app.route("/")
@app.route("/works")
def works_list():
    with engine.connect() as conn:
        results = conn.execute(select(works_table)).fetchall()
    return render_template("home.html", works=results)


@app.route("/works/<abbreviation>")
def single_work(abbreviation):
    with engine.connect() as conn:
        work = conn.execute(
            select(works_table).where(works_table.c.abbreviation == abbreviation)
            ).fetchone()
        mss = conn.execute(
            select(entries_table).where(entries_table.c.work_id == work.id)
            ).fetchall()
    return render_template("work.html", work=work, mss=mss)


@app.route("/manuscripts")
def mss_list():
    with engine.connect() as conn:
        results = conn.execute(
                    select(cities_table.c.name.label('city'),
                           repositories_table.c.name.label('repository'),
                           manuscripts_table.c.sm_alpha_part.label('sma'),
                           manuscripts_table.c.sm_num_part.label('smb'),
                           manuscripts_table.c.sm_suffix.label('smc'))
                           .select_from(manuscripts_table)
                           .join(repositories_table)
                           .join(cities_table)
                           .order_by('city', 'repository', 'sma', 'smb', 'smc')
            ).fetchall()
    return render_template("manuscripts.html", manuscripts=results)


@app.route("/countries")
def country_list():
    with engine.connect() as conn:
        results = conn.execute(select(countries_table)).fetchall()
    return render_template("countries.html", countries=results)


@app.route("/countries/<country_id>")
def city_list(country_id):
    with engine.connect() as conn:
        results = conn.execute(
            select(cities_table).where(cities_table.c.country_id == country_id)
            ).fetchall()
    return render_template("cities.html", cities=results)


if __name__ == "__main__":
    app.run(port=5000, debug=True)

from urllib.parse import urlencode
from flask import Flask, render_template, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from weather_stats import helper
from Module1 import dataset

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///weather.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class SummaryInstance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    city = db.Column(db.String(50), nullable=False)
    filter = db.Column(db.String(50), nullable=False)
    month = db.Column(db.Integer)
    year = db.Column(db.Integer)
    starting_date = db.Column(db.Date)
    ending_date = db.Column(db.Date)
    season = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    @property
    def filter_parameters(self) -> str:
        params = {}
        if self.filter:
            params["filter"] = self.filter
        if self.month is not None:
            params["month"] = self.month
        if self.year is not None:
            params["year"] = self.year
        if self.starting_date:
            params["starting-date"] = self.starting_date.isoformat()
        if self.ending_date:
            params["ending-date"] = self.ending_date.isoformat()
        if self.season:
            params["season"] = self.season
        return urlencode(params)

# Only needs to run once to create the database--commented out to avoid resetting the database on every run.
# with app.app_context():
#     db.create_all()

@app.route('/')
def index():
    cities = dataset.get_cities()

    return render_template('index.html', cities=cities)


@app.route('/summary/<city>')
def summary(city):
    filter_choice = request.args.get('filter')
    month = request.args.get('month')
    year = request.args.get('year')
    starting_date = request.args.get('starting-date')
    ending_date = request.args.get('ending-date')
    season = request.args.get('season')

    city_map = helper.process_input(city, filter_choice, month, year, starting_date, ending_date, season)

    if city_map['graph'] is not None:
        try:
            new_entry = SummaryInstance(
                city=city,
                filter=filter_choice,
                month=city_map.get("month"),
                year=city_map.get("year"),
                starting_date=city_map.get("starting_date"),
                ending_date=city_map.get("ending_date"),
                season=city_map.get("season")
            )
            db.session.add(new_entry)
            db.session.commit()
        except Exception:
            db.session.rollback()

    return render_template('summary.html', city_map=city_map)

@app.route('/history')
def history():
    search_history = SummaryInstance.query.order_by(SummaryInstance.timestamp.desc()).all()
    return render_template('history.html', search_history=search_history)
from flask import Flask, render_template, request
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

LEAGUES = [
    {"id": 2021, "name": "Premier League"},
    {"id": 2014, "name": "La Liga"},
    {"id": 2019, "name": "Serie A"},
    {"id": 2002, "name": "Bundesliga"},
    {"id": 2015, "name": "Ligue 1"},
    {"id": 2001, "name": "UEFA Champions League"}
]

@app.context_processor
def inject_leagues():
    return dict(leagues=LEAGUES)

def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="football_db"
        )
        return conn
    except Error as e:
        print(f"Error connecting to MySQL Database: {e}")
        return None

@app.route('/')
def index():
    league_id = request.args.get('league', default=2021, type=int)
    current_league = next((l for l in LEAGUES if l['id'] == league_id), LEAGUES[0])
    
    conn = get_db_connection()
    if not conn:
        return "Database connection failed", 500
        
    cursor = conn.cursor(dictionary=True)
    
    # Fetch League Standings from the SQL View
    standings_query = """
        SELECT * FROM LeagueStandings 
        WHERE league_id = %s 
        ORDER BY points DESC, goal_difference DESC, goals_for DESC;
    """
    cursor.execute(standings_query, (league_id,))
    standings = cursor.fetchall()
    
    #Recent & Upcoming matches
    recent_matches_query = """
        SELECT 
            m.match_id, m.match_date, m.home_score, m.away_score, m.match_status,
            hc.club_id AS home_club_id, hc.club_name AS home_name, hc.club_crest AS home_crest,
            ac.club_id AS away_club_id, ac.club_name AS away_name, ac.club_crest AS away_crest
        FROM Matches m
        JOIN Clubs hc ON m.home_club_id = hc.club_id
        JOIN Clubs ac ON m.away_club_id = ac.club_id
        WHERE m.league_id = %s
        ORDER BY m.match_date DESC
        LIMIT 12;
    """
    cursor.execute(recent_matches_query, (league_id,))
    recent_matches = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('index.html', standings=standings, recent_matches=recent_matches, current_league=current_league)

@app.route('/matches')
def matches():
    league_id = request.args.get('league', default=2021, type=int)
    sort = request.args.get('sort', default='asc')
    current_league = next((l for l in LEAGUES if l['id'] == league_id), LEAGUES[0])

    conn = get_db_connection()
    if not conn:
        return "Database connection failed", 500
        
    cursor = conn.cursor(dictionary=True)
    
    order_clause = "ORDER BY m.match_date DESC" if sort == 'desc' else "ORDER BY m.match_date ASC"
    
    schedule_query = f"""
        SELECT 
            m.match_id, m.match_date, m.home_score, m.away_score, m.match_status,
            hc.club_id AS home_club_id, hc.club_name AS home_name, hc.club_crest AS home_crest,
            ac.club_id AS away_club_id, ac.club_name AS away_name, ac.club_crest AS away_crest
        FROM Matches m
        JOIN Clubs hc ON m.home_club_id = hc.club_id
        JOIN Clubs ac ON m.away_club_id = ac.club_id
        WHERE m.league_id = %s
        {order_clause};
    """
    cursor.execute(schedule_query, (league_id,))
    all_matches = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('schedule.html', matches=all_matches, current_league=current_league, sort=sort)

@app.route('/club/<int:club_id>')
def club(club_id):
    conn = get_db_connection()
    if not conn:
        return "Database connection failed", 500
        
    cursor = conn.cursor(dictionary=True)
    
    # Get club details
    cursor.execute("SELECT * FROM Clubs WHERE club_id = %s", (club_id,))
    club_info = cursor.fetchone()
    
    if not club_info:
        return "Club not found", 404
        
    # Get coach details
    cursor.execute("SELECT * FROM Coaches WHERE club_id = %s", (club_id,))
    coach_info = cursor.fetchone()
    
    # Get players
    cursor.execute("SELECT * FROM Players WHERE club_id = %s ORDER BY player_name", (club_id,))
    players = cursor.fetchall()
    
    # Initialize standard position 
    roster = {
        'Goalkeeper': [],
        'Defence': [],
        'Midfield': [],
        'Offence': []
    }
    
    # Parses the API's raw position strings into standardized squad groups
    for p in players:
        pos = p.get('player_position') or 'Unknown'
            
        if 'Goalkeeper' in pos:
            roster['Goalkeeper'].append(p)
        elif any(term in pos for term in ['Defen', 'Back']):
            roster['Defence'].append(p)
        elif 'Midfield' in pos:
            roster['Midfield'].append(p)
        elif any(term in pos for term in ['Offence', 'Attack', 'Forward', 'Winger']):
            roster['Offence'].append(p)
        else:
            roster.setdefault(pos, []).append(p)
            
    # Remove empty position groups
    roster = {k: v for k, v in roster.items() if v}
    
    # Get club matches
    club_matches_query = """
        SELECT 
            m.match_id, m.match_date, m.home_score, m.away_score, m.match_status,
            hc.club_id AS home_club_id, hc.club_name AS home_name, hc.club_crest AS home_crest,
            ac.club_id AS away_club_id, ac.club_name AS away_name, ac.club_crest AS away_crest
        FROM Matches m
        JOIN Clubs hc ON m.home_club_id = hc.club_id
        JOIN Clubs ac ON m.away_club_id = ac.club_id
        WHERE m.home_club_id = %s OR m.away_club_id = %s
        ORDER BY m.match_date ASC;
    """
    cursor.execute(club_matches_query, (club_id, club_id))
    club_matches = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('club.html', club=club_info, coach=coach_info, roster=roster, club_matches=club_matches)

if __name__ == '__main__':
    app.run(debug=True)

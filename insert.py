import json
import mysql.connector

def load_json(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return None

def run_pipeline():
    conn = mysql.connector.connect(host="localhost", user="root", password="", database="football_db")
    cursor = conn.cursor()

    # 1. Teams, Leagues, Coaches, and Players
    team_files = ['teams/PL_25.json', 'teams/PD_25.json', 'teams/SA_25.json', 
                  'teams/BL1_25.json', 'teams/FL1_25.json', 'teams/CL_25.json']
    
    for f in team_files:
        data = load_json(f)
        if not data: continue
        
        comp, season = data.get('competition', {}), data.get('season', {})
        cursor.callproc('InsertLeague', (comp.get('id'), comp.get('name'), comp.get('code'), 
                                         season.get('startDate'), season.get('endDate'), season.get('currentMatchday')))
        
        for team in data.get('teams', []):
            tid, area = team.get('id'), team.get('area', {})
            cursor.callproc('InsertClub', (tid, team.get('name'), team.get('shortName'), team.get('tla'), 
                                           team.get('crest'), team.get('address'), team.get('website'), 
                                           team.get('founded'), team.get('venue'), area.get('name'), area.get('flag')))
            
            coach = team.get('coach', {})
            if coach.get('id'):
                cursor.callproc('InsertCoach', (coach.get('id'), tid, coach.get('name'), coach.get('dateOfBirth'), coach.get('nationality')))
            
            for p in team.get('squad', []):
                cursor.callproc('InsertPlayer', (p.get('id'), tid, p.get('name'), p.get('dateOfBirth'), p.get('nationality'), p.get('position')))

    # 2. Process Matches
    match_files = ['matches/PL_25_matches.json', 'matches/PD_25_matches.json', 'matches/SA_25_matches.json', 
                   'matches/BL1_25_matches.json', 'matches/FL1_25_matches.json', 'matches/UCL_25_matches.json']
    
    for f in match_files:
        data = load_json(f)
        if not data: continue
        
        league_id = data.get('competition', {}).get('id')
        for m in data.get('matches', []):
            hid, aid = m.get('homeTeam', {}).get('id'), m.get('awayTeam', {}).get('id')
            if not hid or not aid: continue
            
            date = m.get('utcDate', '').replace('T', ' ').replace('Z', '') if m.get('utcDate') else None
            score = m.get('score', {}).get('fullTime', {}) or {}
            
            cursor.callproc('InsertMatch', (m.get('id'), league_id, hid, aid, date, 
                                            score.get('home'), score.get('away'), m.get('matchday'), m.get('status')))

    conn.commit()
    cursor.close()
    conn.close()
    print("Execution Complete.")

if __name__ == "__main__":
    run_pipeline()
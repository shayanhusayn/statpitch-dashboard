CREATE DATABASE football_db;
use football_db;
-- static schema

CREATE TABLE League (
    league_id INT PRIMARY KEY,
    league_name VARCHAR(100),
    league_code VARCHAR(10),
    startDate DATE,
    endDate DATE,
    currentMatchday INT,
    league_emblem VARCHAR(255)
);

CREATE TABLE Clubs (
    club_id INT PRIMARY KEY,
    club_name VARCHAR(255) NOT NULL,
    club_shortName VARCHAR(100),
    club_tla VARCHAR(3),
    club_crest VARCHAR(255),
    club_address VARCHAR(255),
    club_website VARCHAR(255),
    club_founded INT,
    club_venue VARCHAR(255),
    club_country VARCHAR(100),
    club_country_flag VARCHAR(255)
);

CREATE TABLE Coaches (
    coach_id INT PRIMARY KEY,
    club_id INT,
    coach_name VARCHAR(255),
    date_of_birth DATE,
    nationality VARCHAR(100),
    FOREIGN KEY (club_id) REFERENCES Clubs(club_id) 
);

CREATE TABLE Players (
    player_id INT PRIMARY KEY,
    club_id INT,
    player_name VARCHAR(255),
    date_of_birth DATE,
    nationality VARCHAR(100),
    player_position VARCHAR(100),
    FOREIGN KEY (club_id) REFERENCES Clubs(club_id)
);

CREATE TABLE Matches (
    match_id INT PRIMARY KEY,
    league_id INT,
    home_club_id INT,
    away_club_id INT,
    match_date DATETIME,
    home_score INT,
    away_score INT,
    match_day INT,
    match_status VARCHAR(50), 
    FOREIGN KEY (home_club_id) REFERENCES Clubs(club_id),  	
    FOREIGN KEY (away_club_id) REFERENCES Clubs(club_id),
    FOREIGN KEY (league_id) REFERENCES League(league_id)
);

-- Procedure
DELIMITER //
CREATE PROCEDURE InsertLeague(
    IN p_league_id INT, IN p_name VARCHAR(100), IN p_code VARCHAR(10),
    IN p_start DATE, IN p_end DATE, IN p_matchday INT
)
BEGIN
    INSERT IGNORE INTO League (league_id, league_name, league_code, startDate, endDate, currentMatchday) 
    VALUES (p_league_id, p_name, p_code, p_start, p_end, p_matchday);
END //

CREATE PROCEDURE InsertClub(
    IN p_id INT, IN p_name VARCHAR(255), IN p_shortName VARCHAR(100), IN p_tla VARCHAR(3),
    IN p_crest VARCHAR(255), IN p_address VARCHAR(255), IN p_website VARCHAR(255),
    IN p_founded INT, IN p_venue VARCHAR(255), IN p_country VARCHAR(100), IN p_flag VARCHAR(255)
)
BEGIN
    INSERT IGNORE INTO Clubs (club_id, club_name, club_shortName, club_tla, club_crest, club_address, club_website, club_founded, club_venue, club_country, club_country_flag) 
    VALUES (p_id, p_name, p_shortName, p_tla, p_crest, p_address, p_website, p_founded, p_venue, p_country, p_flag);
END //

CREATE PROCEDURE InsertCoach(
    IN p_coach_id INT, IN p_club_id INT, IN p_name VARCHAR(255), 
    IN p_dob DATE, IN p_nationality VARCHAR(100)
)
BEGIN
    INSERT IGNORE INTO Coaches (coach_id, club_id, coach_name, date_of_birth, nationality) 
    VALUES (p_coach_id, p_club_id, p_name, p_dob, p_nationality);
END //

CREATE PROCEDURE InsertPlayer(
    IN p_player_id INT, IN p_club_id INT, IN p_name VARCHAR(255), 
    IN p_dob DATE, IN p_nationality VARCHAR(100), IN p_position VARCHAR(100)
)
BEGIN
    INSERT IGNORE INTO Players (player_id, club_id, player_name, date_of_birth, nationality, player_position) 
    VALUES (p_playe/r_id, p_club_id, p_name, p_dob, p_nationality, p_position);
END //

DELIMITER ;

DELIMITER //

CREATE PROCEDURE InsertMatch(
    IN p_match_id INT,
    IN p_league_id INT,
    IN p_home_id INT,
    IN p_away_id INT,
    IN p_match_date DATETIME,
    IN p_home_score INT,
    IN p_away_score INT,
    IN p_matchday INT,
    IN p_status VARCHAR(50)
)
BEGIN
    INSERT IGNORE INTO Matches (
        match_id, league_id, home_club_id, away_club_id, 
        match_date, home_score, away_score, match_day, match_status
    ) VALUES (
        p_match_id, p_league_id, p_home_id, p_away_id, 
        p_match_date, p_home_score, p_away_score, p_matchday, p_status
    );
END //

DELIMITER ;


-- Standings View
CREATE VIEW LeagueStandings AS
SELECT 
    m.league_id,
    c.club_id,
    c.club_name,
    c.club_crest,
    COUNT(m.match_id) AS played,
    SUM(CASE WHEN m.home_club_id = c.club_id AND m.home_score > m.away_score THEN 1
             WHEN m.away_club_id = c.club_id AND m.away_score > m.home_score THEN 1 ELSE 0 END) AS wins,
    SUM(CASE WHEN m.home_score = m.away_score AND m.match_status IN ('FINISHED', 'AWARDED') THEN 1 ELSE 0 END) AS draws,
    SUM(CASE WHEN m.home_club_id = c.club_id AND m.home_score < m.away_score THEN 1
             WHEN m.away_club_id = c.club_id AND m.away_score < m.home_score THEN 1 ELSE 0 END) AS losses,
    SUM(CASE WHEN m.home_club_id = c.club_id THEN m.home_score ELSE m.away_score END) AS goals_for,
    SUM(CASE WHEN m.home_club_id = c.club_id THEN m.away_score ELSE m.home_score END) AS goals_against,
    SUM(CASE WHEN m.home_club_id = c.club_id THEN m.home_score ELSE m.away_score END) - 
    SUM(CASE WHEN m.home_club_id = c.club_id THEN m.away_score ELSE m.home_score END) AS goal_difference,
    SUM(CASE WHEN m.home_club_id = c.club_id AND m.home_score > m.away_score THEN 3
             WHEN m.away_club_id = c.club_id AND m.away_score > m.home_score THEN 3
             WHEN m.home_score = m.away_score AND m.match_status IN ('FINISHED', 'AWARDED') THEN 1 ELSE 0 END) AS points
FROM Clubs c
JOIN Matches m ON c.club_id = m.home_club_id OR c.club_id = m.away_club_id
WHERE m.match_status IN ('FINISHED', 'AWARDED') AND m.home_score IS NOT NULL AND m.away_score IS NOT NULL
GROUP BY m.league_id, c.club_id, c.club_name, c.club_crest;


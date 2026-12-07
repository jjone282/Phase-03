CREATE TABLE IF NOT EXISTS user  ( u_id  INTEGER PRIMARY KEY,
                        u_username       VARCHAR(25) NOT NULL,
                        u_password       VARCHAR(152) NOT NULL,
                        u_email          VARCHAR(152) NOT NULL UNIQUE,
                        u_stateid        INTEGER NOT NULL,
                        CONSTRAINT u_fk
                            FOREIGN KEY (u_stateid)
                            REFERENCES state(s_id));

CREATE TABLE IF NOT EXISTS state  ( s_id  INTEGER PRIMARY KEY,
                        s_name           CHAR(25) NOT NULL UNIQUE,
                        s_abbrev         CHAR(2) NOT NULL UNIQUE);

CREATE TABLE IF NOT EXISTS chronicdisease  ( c_id INTEGER PRIMARY KEY,
                        c_stateid        INTEGER NOT NULL,
                        c_startyear      INTEGER NOT NULL,
                        c_endyear        INTEGER NOT NULL,
                        c_topic          VARCHAR(152) NOT NULL,
                        c_question       VARCHAR(152) NOT NULL,
                        c_dataunit       VARCHAR(152) NOT NULL,
                        c_datatype       VARCHAR(152) NOT NULL,
                        c_datavalue      FLOAT NOT NULL,
                        CONSTRAINT cd_fk
                            FOREIGN KEY (c_stateid)
                            REFERENCES state(s_id),
                        CONSTRAINT cd_year_order
                            CHECK (c_startyear <= c_endyear AND c_endyear < 2027));

CREATE TABLE IF NOT EXISTS airquality ( a_id INTEGER PRIMARY KEY,
                        a_year           INTEGER NOT NULL,
                        a_stateid        INTEGER NOT NULL,
                        a_unit           VARCHAR(152) NOT NULL,
                        a_ozonelevel     FLOAT,
                        a_carbonmonoxide FLOAT,
                        CONSTRAINT aq_fk
                            FOREIGN KEY (a_stateid)
                            REFERENCES state(s_id),
                        CONSTRAINT aq_checks
                            CHECK (a_year < 2027 AND a_ozonelevel >= 0 AND a_carbonmonoxide >= 0));


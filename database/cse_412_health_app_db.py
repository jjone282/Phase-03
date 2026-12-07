import csv
import sqlite3

def drop_tables(cursor, conn):
    try:
        with open('./drop_tables.sql', 'r') as file:
            sql_script = file.read()

        cursor.executescript(sql_script)
        conn.commit()
    
        print('Success in deleating tables.')
    
    except sqlite3.Error as e:
        print(f"Error deleting tables: {e}")
        conn.rollback

def create_tables(cursor, conn):
    try:
        with open('./create_tables.sql', 'r') as file:
            sql_script = file.read()

        cursor.executescript(sql_script)
        conn.commit()

        print('Success in creating tables or keeping existing ones.')

    except sqlite3.Error as e:
        print(f"Error creating tables: {e}")
        conn.rollback


if __name__ == '__main__':
    conn = sqlite3.connect('health_app_database.db')
    cursor = conn.cursor()

    drop_tables(cursor, conn)
    create_tables(cursor, conn)

    with open('states_csv.csv', 'r') as file:
        csv_data = csv.reader(file, skipinitialspace=True)
        next(csv_data)

        query = "INSERT INTO state (s_name, s_abbrev) VALUES (?, ?)"

        cursor.executemany(query, csv_data)

    with open('chronic_disease_csv.csv', 'r') as file:
        target_columns = [0, 1, 2, 5, 6, 8, 9, 10]
        csv_data = csv.reader(file)
        next(csv_data)

        for row in csv_data:
            if row[16] != 'Overall' or row[10].strip() == '':
                continue

            filtered_row = [row[i] for i in target_columns if i < len(row)]

            state_abbrev = filtered_row[2].strip()
            cursor.execute("SELECT s_id FROM state WHERE s_abbrev = ?", (state_abbrev,))
            result = cursor.fetchone()

            if result is None:
                continue
            
            state_id = result[0]

            query = f"INSERT INTO chronicdisease (c_stateid, c_startyear, c_endyear, c_topic, c_question, c_dataunit, c_datatype, c_datavalue) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
            cursor.execute(query, (state_id, filtered_row[0], filtered_row[1], filtered_row[3], filtered_row[4], filtered_row[5], filtered_row[6], filtered_row[7].replace(',', '')))

    with open('air_quality_csv.csv', 'r') as file:
        target_columns = [50, 8, 13, 14, 27, 10]
        csv_data = csv.reader(file)
        next(csv_data)

        for row in csv_data:
            filtered_row = [row[i] for i in target_columns if i < len(row)]

            state_name = filtered_row[0].strip()
            cursor.execute("SELECT s_id FROM state WHERE LOWER(s_name) = LOWER(?)", (state_name,))
            result = cursor.fetchone()

            if result is None or filtered_row[4] == '':
                continue

            state_id = result[0]
            value = max(0.0, float(filtered_row[4]))

            if (filtered_row[1] == 'Ozone' and filtered_row[5] == 'Ozone 8-hour 2015'):
                query = f"INSERT INTO airquality (a_year, a_stateid, a_unit, a_ozonelevel) VALUES (?, ?, ?, ?)"
                cursor.execute(query, (filtered_row[2], state_id, filtered_row[3], value))

            elif (filtered_row[1] == 'Carbon monoxide' and filtered_row[5] == 'CO 8-hour 1971'):
                query = f"INSERT INTO airquality (a_year, a_stateid, a_unit, a_carbonmonoxide) VALUES (?, ?, ?, ?)"
                cursor.execute(query, (filtered_row[2], state_id, filtered_row[3], value))

    test_query = "SELECT * FROM airquality;"
    cursor.execute(test_query)
    print(cursor.fetchone())

    conn.commit()
    conn.close()
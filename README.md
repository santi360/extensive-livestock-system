# Extensive Livestock Information System

Flask + MySQL/MariaDB app that shows cattle tags on a map, records their movements and raises alerts for position, temperature and inactivity.

## Run locally

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

Start MariaDB. `app.py` connects as `root` on `localhost` with an empty password, so on a local development machine only:

```bash
sudo mariadb -e "ALTER USER 'root'@'localhost' IDENTIFIED VIA mysql_native_password USING PASSWORD('')"
mariadb -u root --default-character-set=utf8mb4 < database/schema.sql
mariadb -u root --default-character-set=utf8mb4 < database/seed.sql
python app.py
```

Open http://127.0.0.1:5000/admin/login and sign in with the made-up user `demo@example.com` / `Demo123!`.

To simulate moving cattle, run `python api2.py` in a second terminal.

## Notes

- All data is fictitious, including the farm boundary.
- `database/schema.sql` was reconstructed from the queries in the code.
- Front-end libraries are in `static/vendor`, with their licenses.
- Without internet, map tiles do not load (the boundary and markers do) and emails are not sent.

import sqlite3
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from weather.models import FavoriteLocation, UserProfile


class Command(BaseCommand):
    help = "Import users, profiles, and favorite locations from a SQLite database backup."

    def add_arguments(self, parser):
        parser.add_argument(
            "--sqlite-path",
            default="db.sqlite3.bak",
            help="Path to SQLite source DB (default: db.sqlite3.bak in project root)",
        )

    def handle(self, *args, **options):
        sqlite_path = Path(options["sqlite_path"]).resolve()
        if not sqlite_path.exists():
            raise CommandError(f"SQLite file not found: {sqlite_path}")

        conn = sqlite3.connect(str(sqlite_path))
        conn.row_factory = sqlite3.Row

        try:
            table_names = self._get_tables(conn)
            self.stdout.write(self.style.NOTICE(f"Reading from: {sqlite_path}"))

            users_map = self._import_users(conn)

            if "weather_userprofile" in table_names:
                self._import_profiles(conn, users_map)
            else:
                self.stdout.write(self.style.WARNING("Skipping profiles: weather_userprofile table not found."))

            if "weather_favoritelocation" in table_names:
                self._import_favorites(conn, users_map)
            else:
                self.stdout.write(self.style.WARNING("Skipping favorites: weather_favoritelocation table not found."))

            self.stdout.write(self.style.SUCCESS("SQLite -> Mongo import completed."))
        finally:
            conn.close()

    def _get_tables(self, conn):
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        return {row["name"] for row in rows}

    def _import_users(self, conn):
        User = get_user_model()
        users_map = {}
        created_count = 0
        updated_count = 0

        rows = conn.execute(
            """
            SELECT id, username, email, password, first_name, last_name,
                   is_staff, is_active, is_superuser, date_joined, last_login
            FROM auth_user
            """
        ).fetchall()

        for row in rows:
            defaults = {
                "email": row["email"] or "",
                "password": row["password"] or "",
                "first_name": row["first_name"] or "",
                "last_name": row["last_name"] or "",
                "is_staff": bool(row["is_staff"]),
                "is_active": bool(row["is_active"]),
                "is_superuser": bool(row["is_superuser"]),
                "date_joined": self._parse_dt(row["date_joined"], fallback=timezone.now()),
                "last_login": self._parse_dt(row["last_login"], fallback=None),
            }
            user, created = User.objects.get_or_create(username=row["username"], defaults=defaults)
            if created:
                created_count += 1
            else:
                updated_count += 1
                for field, value in defaults.items():
                    setattr(user, field, value)
                user.save(update_fields=list(defaults.keys()))

            users_map[row["id"]] = user

        self.stdout.write(
            self.style.SUCCESS(f"Users imported: created={created_count}, updated={updated_count}")
        )
        return users_map

    def _import_profiles(self, conn, users_map):
        created_count = 0
        updated_count = 0

        rows = conn.execute(
            """
            SELECT user_id, default_city, units, show_mood_suggestions
            FROM weather_userprofile
            """
        ).fetchall()

        for row in rows:
            user = users_map.get(row["user_id"])
            if not user:
                continue

            defaults = {
                "default_city": row["default_city"] or "London",
                "units": row["units"] or "metric",
                "show_mood_suggestions": bool(row["show_mood_suggestions"]),
            }
            profile, created = UserProfile.objects.get_or_create(user=user, defaults=defaults)
            if created:
                created_count += 1
            else:
                updated_count += 1
                for field, value in defaults.items():
                    setattr(profile, field, value)
                profile.save(update_fields=list(defaults.keys()))

        self.stdout.write(
            self.style.SUCCESS(f"Profiles imported: created={created_count}, updated={updated_count}")
        )

    def _import_favorites(self, conn, users_map):
        created_count = 0

        rows = conn.execute(
            """
            SELECT user_id, city_name, lat, lon
            FROM weather_favoritelocation
            """
        ).fetchall()

        for row in rows:
            user = users_map.get(row["user_id"])
            if not user:
                continue

            _, created = FavoriteLocation.objects.get_or_create(
                user=user,
                city_name=row["city_name"],
                defaults={
                    "lat": row["lat"],
                    "lon": row["lon"],
                },
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Favorites imported: created={created_count}"))

    def _parse_dt(self, value, fallback=None):
        if not value:
            return fallback
        parsed = parse_datetime(value)
        if parsed is None:
            return fallback
        if settings.USE_TZ and timezone.is_naive(parsed):
            return timezone.make_aware(parsed, timezone.get_current_timezone())
        return parsed

from datetime import datetime
import io
import unittest
from contextlib import redirect_stdout

from pydantic import ValidationError

from ex0 import space_station
from ex1 import alien_contact
from ex2 import space_crew


class TestSpaceStation(unittest.TestCase):
    """Tests for ex0.space_station."""

    def _valid_data(self, **overrides):
        data = {
            "station_id": "ISS001",
            "name": "International Space Station",
            "crew_size": 6,
            "power_level": 85.5,
            "oxygen_level": 92.3,
            "last_maintenance": "2024-06-01T12:00:00",
        }
        data.update(overrides)
        return data

    def test_valid_station_and_defaults(self):
        station = space_station.SpaceStation(**self._valid_data())
        self.assertEqual(station.station_id, "ISS001")
        self.assertIsInstance(station.last_maintenance, datetime)
        self.assertTrue(station.is_operational)
        self.assertIsNone(station.notes)

    def test_station_with_notes_and_offline(self):
        station = space_station.SpaceStation(
            **self._valid_data(is_operational=False, notes="Scheduled repair")
        )
        self.assertFalse(station.is_operational)
        self.assertEqual(station.notes, "Scheduled repair")

    def test_station_id_length_constraints(self):
        with self.assertRaises(ValidationError):
            space_station.SpaceStation(**self._valid_data(station_id="AB"))
        with self.assertRaises(ValidationError):
            space_station.SpaceStation(
                **self._valid_data(station_id="A" * 11)
            )

    def test_name_length_constraints(self):
        with self.assertRaises(ValidationError):
            space_station.SpaceStation(**self._valid_data(name=""))
        with self.assertRaises(ValidationError):
            space_station.SpaceStation(**self._valid_data(name="N" * 51))

    def test_crew_size_constraints(self):
        with self.assertRaises(ValidationError):
            space_station.SpaceStation(**self._valid_data(crew_size=0))
        with self.assertRaises(ValidationError):
            space_station.SpaceStation(**self._valid_data(crew_size=21))

    def test_power_and_oxygen_constraints(self):
        for field in ("power_level", "oxygen_level"):
            with self.assertRaises(ValidationError):
                space_station.SpaceStation(**self._valid_data(**{field: -0.1}))
            with self.assertRaises(ValidationError):
                space_station.SpaceStation(
                    **self._valid_data(**{field: 100.1})
                )

    def test_notes_max_length(self):
        with self.assertRaises(ValidationError):
            space_station.SpaceStation(**self._valid_data(notes="x" * 201))

    def test_main_runs(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            space_station.main()
        self.assertIn("ISS001", buf.getvalue())


class TestAlienContact(unittest.TestCase):
    """Tests for ex1.alien_contact."""

    def _valid_data(self, **overrides):
        data = {
            "contact_id": "AC_2024_001",
            "timestamp": "2024-07-04T22:15:00",
            "location": "Area 51, Nevada",
            "contact_type": alien_contact.ContactType.RADIO,
            "signal_strength": 8.5,
            "duration_minutes": 45,
            "witness_count": 5,
            "message_received": "Greetings from Zeta Reticuli",
        }
        data.update(overrides)
        return data

    def test_contact_type_enum_values(self):
        values = {member.value for member in alien_contact.ContactType}
        self.assertEqual(values, {"radio", "visual", "physical", "telepathic"})

    def test_valid_contact_and_defaults(self):
        contact = alien_contact.AlienContact(**self._valid_data())
        self.assertEqual(contact.contact_type, alien_contact.ContactType.RADIO)
        self.assertIsInstance(contact.timestamp, datetime)
        self.assertFalse(contact.is_verified)

    def test_contact_id_prefix_rule(self):
        with self.assertRaises(ValidationError):
            alien_contact.AlienContact(
                **self._valid_data(contact_id="XX_2024_001")
            )

    def test_physical_contact_must_be_verified(self):
        with self.assertRaises(ValidationError):
            alien_contact.AlienContact(
                **self._valid_data(
                    contact_type=alien_contact.ContactType.PHYSICAL,
                    is_verified=False,
                )
            )
        verified = alien_contact.AlienContact(
            **self._valid_data(
                contact_type=alien_contact.ContactType.PHYSICAL,
                is_verified=True,
            )
        )
        self.assertTrue(verified.is_verified)

    def test_telepathic_contact_requires_three_witnesses(self):
        with self.assertRaises(ValidationError):
            alien_contact.AlienContact(
                **self._valid_data(
                    contact_type=alien_contact.ContactType.TELEPATHIC,
                    witness_count=2,
                )
            )
        valid = alien_contact.AlienContact(
            **self._valid_data(
                contact_type=alien_contact.ContactType.TELEPATHIC,
                witness_count=3,
            )
        )
        self.assertEqual(valid.witness_count, 3)

    def test_strong_signal_requires_message(self):
        with self.assertRaises(ValidationError):
            alien_contact.AlienContact(
                **self._valid_data(signal_strength=7.1, message_received=None)
            )
        borderline = alien_contact.AlienContact(
            **self._valid_data(signal_strength=7.0, message_received=None)
        )
        self.assertIsNone(borderline.message_received)

    def test_field_constraints(self):
        invalid_cases = [
            {"contact_id": "AC12"},
            {"contact_id": "AC" + "1" * 14},
            {"location": "AB"},
            {"location": "L" * 101},
            {"signal_strength": -0.1},
            {"signal_strength": 10.1},
            {"duration_minutes": 0},
            {"duration_minutes": 1441},
            {"witness_count": 0},
            {"witness_count": 101},
            {"message_received": "M" * 501},
        ]
        for case in invalid_cases:
            with self.subTest(case=case):
                with self.assertRaises(ValidationError):
                    alien_contact.AlienContact(**self._valid_data(**case))

    def test_main_runs(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            alien_contact.main()
        self.assertIn("AC_2024_001", buf.getvalue())


class TestSpaceCrew(unittest.TestCase):
    """Tests for ex2.space_crew."""

    def _member(self, **overrides):
        data = {
            "member_id": "CM001",
            "name": "Sarah Connor",
            "rank": space_crew.Rank.COMMANDER,
            "age": 42,
            "specialization": "Mission Command",
            "years_experience": 15,
            "is_active": True,
        }
        data.update(overrides)
        return space_crew.CrewMember(**data)

    def _mission_data(self, **overrides):
        data = {
            "mission_id": "M2024_MARS",
            "mission_name": "Mars Colony Establishment",
            "destination": "Mars",
            "launch_date": "2024-10-15T08:00:00",
            "duration_days": 900,
            "crew": [
                self._member(),
                self._member(
                    member_id="CM002",
                    name="John Smith",
                    rank=space_crew.Rank.LIEUTENANT,
                    age=35,
                    specialization="Navigation",
                    years_experience=8,
                ),
                self._member(
                    member_id="CM003",
                    name="Alice Johnson",
                    rank=space_crew.Rank.OFFICER,
                    age=29,
                    specialization="Engineering",
                    years_experience=4,
                ),
            ],
            "budget_millions": 2500.0,
        }
        data.update(overrides)
        return data

    def test_rank_enum_values(self):
        values = {member.value for member in space_crew.Rank}
        self.assertEqual(
            values, {"cadet", "officer", "lieutenant", "captain", "commander"}
        )

    def test_valid_mission_and_defaults(self):
        mission = space_crew.SpaceMission(**self._mission_data())
        self.assertEqual(mission.mission_status, "planned")
        self.assertEqual(len(mission.crew), 3)
        self.assertIsInstance(mission.launch_date, datetime)

    def test_mission_id_must_start_with_m(self):
        with self.assertRaises(ValidationError):
            space_crew.SpaceMission(
                **self._mission_data(mission_id="X2024_MARS")
            )

    def test_mission_requires_commander_or_captain(self):
        crew_no_leader = [
            self._member(
                member_id="CM010",
                name="Bob Rookie",
                rank=space_crew.Rank.LIEUTENANT,
                years_experience=6,
            )
        ]
        with self.assertRaises(ValidationError):
            space_crew.SpaceMission(
                **self._mission_data(crew=crew_no_leader, duration_days=100)
            )
        crew_with_captain = [
            self._member(
                member_id="CM011",
                name="Jane Doe",
                rank=space_crew.Rank.CAPTAIN,
                years_experience=6,
            )
        ]
        mission = space_crew.SpaceMission(
            **self._mission_data(crew=crew_with_captain, duration_days=100)
        )
        self.assertEqual(len(mission.crew), 1)

    def test_long_mission_requires_experienced_crew(self):
        junior_crew = [
            self._member(
                member_id="CM001",
                rank=space_crew.Rank.COMMANDER,
                years_experience=6,
            ),
            self._member(
                member_id="CM002",
                rank=space_crew.Rank.OFFICER,
                years_experience=2,
            ),
            self._member(
                member_id="CM003",
                rank=space_crew.Rank.CADET,
                years_experience=1,
            ),
        ]
        with self.assertRaises(ValidationError):
            space_crew.SpaceMission(
                **self._mission_data(crew=junior_crew, duration_days=366)
            )
        short = space_crew.SpaceMission(
            **self._mission_data(crew=junior_crew, duration_days=365)
        )
        self.assertEqual(short.duration_days, 365)

    def test_all_crew_must_be_active(self):
        crew_inactive = [
            self._member(member_id="CM001", is_active=True),
            self._member(
                member_id="CM002",
                rank=space_crew.Rank.OFFICER,
                is_active=False,
            ),
        ]
        with self.assertRaises(ValidationError):
            space_crew.SpaceMission(
                **self._mission_data(crew=crew_inactive, duration_days=100)
            )

    def test_crew_size_and_budget_constraints(self):
        with self.assertRaises(ValidationError):
            space_crew.SpaceMission(**self._mission_data(crew=[]))
        with self.assertRaises(ValidationError):
            space_crew.SpaceMission(
                **self._mission_data(budget_millions=0.5)
            )
        with self.assertRaises(ValidationError):
            space_crew.SpaceMission(
                **self._mission_data(budget_millions=10000.1)
            )
        with self.assertRaises(ValidationError):
            space_crew.SpaceMission(**self._mission_data(duration_days=0))
        with self.assertRaises(ValidationError):
            space_crew.SpaceMission(**self._mission_data(duration_days=3651))

    def test_nested_crew_member_validation(self):
        with self.assertRaises(ValidationError):
            self._member(age=17)
        with self.assertRaises(ValidationError):
            self._member(age=81)
        with self.assertRaises(ValidationError):
            self._member(years_experience=51)
        with self.assertRaises(ValidationError):
            self._member(member_id="CM")

    def test_main_runs(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            space_crew.main()
        self.assertIn("M2024_MARS", buf.getvalue())


if __name__ == "__main__":
    unittest.main()

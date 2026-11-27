"""Install hooks for Easington Youth Club."""

from easington_youth_club import setup


def after_install() -> None:
	"""Create the club's roles and settings on a fresh install.

	Demo members and sessions are not created here - run
	`bench --site <site> execute easington_youth_club.setup.seed_demo`
	on a development site instead.
	"""
	setup.create_roles()
	setup.seed_settings()

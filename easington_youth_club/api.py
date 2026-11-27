"""Public API for the club app.

The endpoints are split by the module they serve, then re-exported here so the
front end keeps one stable prefix: `easington_youth_club.api.<method>`.
"""

from easington_youth_club.api_access import get_my_access  # noqa: F401
from easington_youth_club.api_compliance import (  # noqa: F401
	add_dbs_check,
	add_training,
	get_compliance_summary,
	get_volunteer,
	get_volunteers,
	update_volunteer,
)
from easington_youth_club.api_governance import (  # noqa: F401
	add_decision,
	get_board_meetings,
	get_governance_summary,
	get_governance_options,
	get_meeting,
	get_next_meeting,
	get_policies,
	get_policy,
	get_trustees,
	policy_action,
	save_meeting,
	save_policy,
	set_decision_status,
)
from easington_youth_club.api_home import get_summary  # noqa: F401
from easington_youth_club.api_members import (  # noqa: F401
	add_consent,
	add_member_guardian,
	create_member,
	get_member,
	get_members,
	import_members,
	remove_member_guardian,
	save_medical,
	set_member_guardian_flags,
	update_guardian,
	update_member,
	withdraw_consent,
)
from easington_youth_club.api_money import (  # noqa: F401
	add_cashbook_entry,
	create_deposit,
	export_cashbook,
	get_cashbook,
	get_deposits,
	get_month_end,
	save_month_end,
	set_opening_balance,
)
from easington_youth_club.api_sessions import (  # noqa: F401
	create_session,
	delete_session,
	get_register,
	get_session_form_options,
	get_sessions,
	save_register,
	update_session,
)
from easington_youth_club.api_web import (  # noqa: F401
	convert_enquiry,
	get_enquiries,
	get_event,
	get_events,
	get_news,
	get_news_post,
	get_web_summary,
	save_event,
	save_news_post,
	set_event_published,
	set_news_published,
	update_enquiry,
)

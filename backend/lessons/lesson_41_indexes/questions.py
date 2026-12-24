"""The questions of this lesson."""

ONE_MEMBER = "SELECT * FROM old_loans WHERE member_id = 4711"
NEWEST = ONE_MEMBER + " ORDER BY lent_on DESC LIMIT 5"
ONE_DAY = "SELECT * FROM old_loans WHERE lent_on = '2020-01-01'"

# An index on member_id exists, or the primary key. It does not help here.
CALCULATED = "SELECT * FROM old_loans WHERE member_id + 0 = 4711"
IN_THE_MIDDLE = "SELECT * FROM old_loans WHERE note LIKE '%4711%'"
NEARLY_ALL = "SELECT count(note) FROM old_loans WHERE member_id > 5000"

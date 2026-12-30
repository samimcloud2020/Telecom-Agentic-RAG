from getpass import getpass

from security.users import create_user


username = input("Username: ").strip().lower()

password = getpass("Password: ")

confirm = getpass("Confirm password: ")

group = input(
    "Access group [subscriber/internal]: "
).strip()


if not username or len(username) > 100:
    raise SystemExit("Invalid username")

if len(password) < 12:
    raise SystemExit("Minimum 12 characters required")

if password != confirm:
    raise SystemExit("Passwords do not match")

if group not in {"subscriber", "internal"}:
    raise SystemExit("Invalid access group")


user_id = create_user(
    username,
    password,
    group
)

print("User created. ID:", user_id)

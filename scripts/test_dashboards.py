from django.test import Client
from django.contrib.auth import get_user_model

User = get_user_model()
c = Client()

staff = User.objects.filter(is_staff=True).first()
if staff:
    c.force_login(staff)
    print("ADMIN_PAGE_STATUS", c.get("/articles/admin-dashboard/").status_code)
    print("ADMIN_DATA_STATUS", c.get("/articles/admin-dashboard/data/").status_code)
else:
    print("NO_STAFF_USER")

user = User.objects.filter(is_staff=False).first()
if user:
    c.force_login(user)
    print("USER_PAGE_STATUS", c.get("/articles/user-dashboard/").status_code)
    print("USER_DATA_STATUS", c.get("/articles/user-dashboard/data/").status_code)
else:
    print("NO_NORMAL_USER")

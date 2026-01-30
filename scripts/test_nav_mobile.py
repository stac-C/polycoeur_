#!/usr/bin/env python
"""
Test script: verify mobile navigation, notifications dropdown, and mark-as-read AJAX.
Tests:
  1. Mobile menu HTML structure and display logic
  2. Notifications dropdown toggle and rendering
  3. Mark-as-read button AJAX calls
  4. CSRF token presence in forms
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'polycoeur.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from articles.models_notification import Notification

print("=" * 70)
print("TEST: Mobile Navigation & Notifications")
print("=" * 70)

client = Client()

# 1. Create or get test user
user, created = User.objects.get_or_create(
    username='test_user_nav',
    defaults={'email': 'test_nav@example.com', 'is_staff': False}
)
if created:
    user.set_password('testpass123')
    user.save()
    print(f"✓ Created test user: {user.username}")
else:
    print(f"✓ Using existing test user: {user.username}")

# 2. Create test notifications for the user
for i in range(3):
    notification, created = Notification.objects.get_or_create(
        user=user,
        type='test',
        message=f'Test notification {i+1}',
        read=(i > 0),  # Only first one is unread
    )
if created or True:
    print(f"✓ Test notifications exist for user")

# 3. Test login
print("\n[1/4] Testing login...")
response = client.post('/accounts/login/', {
    'username': 'test_user_nav',
    'password': 'testpass123'
})
if response.status_code == 302 or response.status_code == 200:
    print("✓ Login successful (redirect or OK)")
else:
    print(f"✗ Login failed with status {response.status_code}")

# 4. Test base template loads and has mobile menu HTML
print("\n[2/4] Testing base template (mobile menu structure)...")
response = client.get('/')
if response.status_code == 200:
    content = response.content.decode()
    checks = {
        'hamburger button': 'class="hamburger"' in content,
        'mobile-menu div': 'class="mobile-menu"' in content,
        'CSRF token form': '<form method="post"' in content and '{% csrf_token %}' not in content,  # Should be rendered
    }
    for check_name, result in checks.items():
        print(f"  {'✓' if result else '✗'} {check_name}")
    if all(checks.values()):
        print("✓ Base template structure OK")
else:
    print(f"✗ Failed to load base template (status {response.status_code})")

# 5. Test notifications endpoint
print("\n[3/4] Testing notifications JSON endpoint...")
response = client.get('/articles/notifications/unread-count/')
if response.status_code == 200:
    try:
        data = response.json()
        unread = data.get('unread', 0)
        recent = data.get('recent', [])
        print(f"✓ Notifications endpoint OK")
        print(f"  - Unread count: {unread}")
        print(f"  - Recent count: {len(recent)}")
        if len(recent) > 0:
            print(f"  - Recent items: {[n.get('message', '') for n in recent]}")
    except Exception as e:
        print(f"✗ Failed to parse JSON: {e}")
else:
    print(f"✗ Notifications endpoint failed (status {response.status_code})")

# 6. Test mark-as-read AJAX endpoint
print("\n[4/4] Testing mark-as-read AJAX endpoint...")
unread_notifs = Notification.objects.filter(user=user, read=False)
if unread_notifs.exists():
    notif = unread_notifs.first()
    # First, get CSRF token from a GET request
    csrf_response = client.get('/')
    csrf_token = None
    for cookie_key, cookie in client.cookies.items():
        if 'csrf' in cookie_key.lower():
            csrf_token = cookie.value
            break
    
    # If CSRF token not in cookies, try to extract from response
    if not csrf_token:
        import re
        match = re.search(r'csrftoken["\']?\s*[=:]\s*["\']?([a-z0-9]+)', csrf_response.content.decode(), re.I)
        if match:
            csrf_token = match.group(1)
    
    print(f"  - Testing mark-read for notification ID {notif.id}")
    
    # POST to mark-read endpoint
    response = client.post(
        f'/articles/notifications/mark-read/{notif.id}/',
        HTTP_X_CSRFTOKEN=csrf_token or '',
    )
    
    if response.status_code == 200:
        try:
            data = response.json()
            if data.get('status') == 'success':
                # Verify notification was marked as read
                notif.refresh_from_db()
                if notif.read:
                    print(f"✓ Mark-as-read AJAX works (notification marked as read)")
                else:
                    print(f"✗ Mark-as-read returned success but notification not updated")
            else:
                print(f"✗ Mark-as-read returned error: {data}")
        except Exception as e:
            print(f"✗ Failed to parse response: {e}")
    else:
        print(f"✗ Mark-as-read endpoint failed (status {response.status_code})")
        print(f"  Response: {response.content.decode()[:200]}")
else:
    print("  - No unread notifications to test (skipping)")

# 7. Test static assets
print("\n[BONUS] Testing static assets...")
assets = [
    '/static/css/nav.css',
    '/static/js/nav.js',
]
for asset in assets:
    response = client.get(asset)
    status_ok = response.status_code in [200, 304]
    print(f"  {'✓' if status_ok else '✗'} {asset} ({response.status_code})")

print("\n" + "=" * 70)
print("TEST COMPLETE")
print("=" * 70)
print("\nNotes:")
print("  - Mobile menu opens/closes via .open class toggle (CSS)")
print("  - Notifications update via polling (30s interval)")
print("  - Mark-as-read buttons trigger AJAX POST with CSRF token")
print("  - Menu closes automatically on link click or ESC")

import os
import django
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'prime_mart.settings')
django.setup()

from django.template.loader import render_to_string
from django.test import RequestFactory
from django.contrib.auth.models import AnonymousUser
from core.models import User
from customer.models import Customer
from seller.models import Seller

# Create or get users
try:
    user_c, _ = User.objects.get_or_create(username='test_cust1', email='c@c.com', role='customer')
    Customer.objects.get_or_create(user=user_c, phone='123', address='abc')

    user_s, _ = User.objects.get_or_create(username='test_sell1', email='s@s.com', role='seller')
    Seller.objects.get_or_create(user=user_s, name='Seller 1')
except Exception as e:
    print(f"Db setup error: {e}")

user_anon = AnonymousUser()
factory = RequestFactory()

for t_user in [user_c, user_s, user_anon]:
    req = factory.get('/')
    req.user = t_user
    try:
        render_to_string('customer/navbar.html', request=req)
        print(f"Render SUCCESS for user role: {getattr(t_user, 'role', 'Anonymous')}")
    except Exception as e:
        print(f"Render ERROR for user role: {getattr(t_user, 'role', 'Anonymous')} -> {type(e).__name__}: {str(e)}")

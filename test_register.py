import requests
import re

session = requests.Session()

# 1. Get CSRF token for Seller Register
resp = session.get('http://127.0.0.1:8000/seller/register/')
csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', resp.text)
csrf = csrf_match.group(1) if csrf_match else ''

# 2. Register Seller
data = {
    'csrfmiddlewaretoken': csrf,
    'username': 'newseller123',
    'password': 'password123',
    'name': 'New Seller Co',
    'address': '123 Test St',
    # depending on what SellerUserForm needs
}
# But forms might need password1 and password2 etc. Let's send everything possible.
data['email'] = 'test@test.com'
data['password1'] = 'password123'
data['password2'] = 'password123'

reg_resp = session.post('http://127.0.0.1:8000/seller/register/', data=data, allow_redirects=False)
print("Seller Register Response:", reg_resp.status_code)
if reg_resp.status_code in [200, 500]:
    if "error" in reg_resp.text.lower() or "exception" in reg_resp.text.lower():
        print("Possible error in seller register:", reg_resp.text[:500])


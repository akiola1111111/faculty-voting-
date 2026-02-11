# voting/management/commands/upload_voters.py
import csv
import random
import string
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from voting.models import Voter

class Command(BaseCommand):
    help = 'Upload voters from CSV and generate credentials'
    
    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to CSV file')
    
    def handle(self, *args, **kwargs):
        csv_file = kwargs['csv_file']
        
        print("=" * 60)
        print("📱 VOTER UPLOAD SYSTEM")
        print("=" * 60)
        
        credentials = []
        
        with open(csv_file, 'r', encoding='utf-8') as file:
            reader = csv.reader(file)
            
            for row_num, row in enumerate(reader, 1):
                if len(row) < 2:
                    continue
                
                # Get data from CSV
                phone = row[0].strip()
                full_name = row[1].strip()
                student_id = row[2].strip() if len(row) > 2 else ""
                
                # Check if already exists
                if Voter.objects.filter(phone=phone).exists():
                    print(f"⚠️  SKIP: {phone} already exists")
                    continue
                
                # Generate UNIQUE username (VOTER + random 5 digits)
                username = f"VOTER{random.randint(10000, 99999)}"
                while User.objects.filter(username=username).exists():
                    username = f"VOTER{random.randint(10000, 99999)}"
                
                # Generate STRONG password (8 characters)
                password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
                
                # Create User account
                try:
                    user = User.objects.create_user(
                        username=username,
                        password=password
                    )
                    
                    # Create Voter profile
                    Voter.objects.create(
                        user=user,
                        phone=phone,
                        full_name=full_name,
                        student_id=student_id
                    )
                    
                    # Save credentials
                    credentials.append({
                        'phone': phone,
                        'name': full_name,
                        'username': username,
                        'password': password,
                        'sms_message': f"""Hello {full_name}!

Your UNIQUE voting credentials:
Username: {username}
Password: {password}

Vote at: YOUR-WEBSITE-URL

Do not share these credentials."""
                    })
                    
                    print(f"✅ {row_num}. Created: {full_name}")
                    print(f"   📱 Phone: {phone}")
                    print(f"   👤 Username: {username}")
                    print(f"   🔑 Password: {password}")
                    
                except Exception as e:
                    print(f"❌ ERROR for {phone}: {str(e)}")
        
        # Save all credentials to file
        credentials_file = 'voter_credentials.csv'
        with open(credentials_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Phone', 'Name', 'Username', 'Password', 'SMS_Message'])
            
            for cred in credentials:
                writer.writerow([
                    cred['phone'],
                    cred['name'],
                    cred['username'],
                    cred['password'],
                    cred['sms_message']
                ])
        
        print("\n" + "=" * 60)
        print(f"✅ COMPLETED: Created {len(credentials)} voters")
        print(f"📁 Credentials saved to: {credentials_file}")
        print("\n📱 TO SEND SMS:")
        print("1. Go to https://termii.com")
        print("2. Upload the CSV file above")
        print("3. Send SMS with template:")
        print("   Hello ${name}!")
        print("   Username: ${username}")
        print("   Password: ${password}")
        print("   Vote at: YOUR-WEBSITE-URL")
        print("=" * 60)
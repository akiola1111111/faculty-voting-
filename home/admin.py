from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib import messages
from .models import VotingSystem, Candidate, Vote, Voter
import requests
import secrets
import string

@admin.register(VotingSystem)
class VotingSystemAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'start_date', 'end_date']

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ['name', 'election', 'vote_count']

@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ['user', 'election', 'candidate', 'timestamp']

@admin.register(Voter)
class VoterAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'student_id', 'phone', 'sms_sent', 'user']
    search_fields = ['full_name', 'student_id', 'phone']
    actions = ['generate_and_send_credentials']

    def generate_and_send_credentials(self, request, queryset):
        success_count = 0
        error_count = 0

        # --- ARKESEL CONFIGURATION ---
        # Get this from your Arkesel Dashboard
        arkesel_api_key = "enVNR0dyUm92cW54bldQaWpxd08" 
        # Your approved Sender ID (Arkesel allows 'Arkesel' or 'PSSA-VOTE' if approved)
        sender_id = "PSSA" 
        # ----------------------------

        for voter in queryset:
            try:
                # 1. Secure password generation
                alphabet = string.ascii_letters + string.digits
                password = ''.join(secrets.choice(alphabet) for i in range(8))
                username = voter.student_id

                # 2. Get or Create User
                user, created = User.objects.get_or_create(username=username)
                user.set_password(password)
                user.save()

                if not voter.user:
                    voter.user = user
                    voter.save()

                # 3. Format Phone Number (Arkesel accepts 055... or 23355...)
                # We will ensure it is in the standard 10-digit format or 233
                phone_number = voter.phone.strip()
                
                # 4. Prepare Arkesel API Call
                # Arkesel uses a URL-based GET request or a POST request. 
                # This is the standard POST version for Arkesel:
                url = "https://sms.arkesel.com/sms/api?action=send-sms"
                
                message = f"PSSA VOTING\nUsername: {username}\nPassword: {password}\nLink: http://your-site.com"
                
                params = {
                    "api_key": arkesel_api_key,
                    "to": phone_number,
                    "from": sender_id,
                    "sms": message
                }
                
                # Making the request to Arkesel
                response = requests.get(url, params=params, timeout=10)
                response_data = response.json()

                # Arkesel returns code 101 for success
                if response.status_code == 200 or response_data.get('code') == '101':
                    voter.sms_sent = True
                    voter.save()
                    success_count += 1
                else:
                    print(f"Arkesel Error for {voter.full_name}: {response_data}")
                    error_count += 1

            except Exception as e:
                print(f"System Error: {e}")
                error_count += 1

        self.message_user(
            request, 
            f"Done! {success_count} SMS sent successfully. {error_count} failed."
        )

    generate_and_send_credentials.short_description = "Generate and send credentials"
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class VotingSystem(models.Model):
    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='voting_images/', blank=True, null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    status = models.CharField(max_length=20, choices=(('open', 'Open'), ('closed', 'Closed')))
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name
    
    # ADD THIS METHOD
    def is_open(self):
        now = timezone.now()
        return self.status == 'open' and self.start_date <= now <= self.end_date
    
    def user_can_vote(self, user):
        return not Vote.objects.filter(user=user, election=self).exists() and self.is_open()

class Candidate(models.Model):
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=50)
    image = models.ImageField(upload_to='candidate_images/')
    election = models.ForeignKey(VotingSystem, on_delete=models.CASCADE, related_name='candidates')
    vote_count = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.name} - {self.election.name}"
    
    def percentage(self, total_votes):
        if total_votes > 0:
            return round((self.vote_count / total_votes) * 100, 1)
        return 0

class Vote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    election = models.ForeignKey(VotingSystem, on_delete=models.CASCADE)
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'election')

    def __str__(self):
        return f"{self.user.username} voted for {self.candidate.name} in {self.election.name}"

class Voter(models.Model):
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True)
    phone = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=200)
    student_id = models.CharField(max_length=50, unique=True)
    sms_sent = models.BooleanField(default=False)
    
    def __str__(self):
        return self.full_name
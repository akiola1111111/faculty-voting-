from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.db import transaction
from django.utils import timezone
from .models import VotingSystem, Candidate, Vote

def simple_login(request):
    if request.user.is_authenticated:
        return redirect('voting')
    
    if request.method == 'POST':
        user = authenticate(request, 
                            username=request.POST.get('username'), 
                            password=request.POST.get('password'))
        if user is not None:
            login(request, user)
            return redirect('voting')
        else:
            messages.error(request, "Invalid Student ID or Password")
    
    return render(request, 'login.html')

@login_required
def voting(request):
    voting_systems = VotingSystem.objects.all()
    now = timezone.now()
    
    # Check which elections the user has already voted in
    user_votes = Vote.objects.filter(user=request.user)
    voted_elections = {vote.election_id for vote in user_votes}
    
    for system in voting_systems:
        system.user_has_voted = system.id in voted_elections
        # Check if election is active
        system.is_active = (system.status == 'open' and 
                           system.start_date <= now <= system.end_date)
    
    return render(request, 'voting.html', {'voting_systems': voting_systems})

@login_required
def candidate(request, voting_id):
    voting_system = get_object_or_404(VotingSystem, pk=voting_id)
    now = timezone.now()
    
    # Check if user has already voted in this election
    if Vote.objects.filter(user=request.user, election=voting_system).exists():
        messages.warning(request, f"You have already voted in the {voting_system.name} election!")
        return redirect('voting')
    
    # Check if election is open
    is_election_open = (voting_system.status == 'open' and 
                       voting_system.start_date <= now <= voting_system.end_date)
    
    if not is_election_open:
        messages.error(request, f"The {voting_system.name} election is currently closed.")
        return redirect('voting')
    
    candidates = voting_system.candidates.all()
    return render(request, 'candidate.html', {
        'candidates': candidates,
        'voting_system': voting_system,
        'is_election_open': is_election_open  # Pass this to template
    })

@login_required
def vote(request, voting_id, candidate_id):
    if request.method != 'POST':
        return redirect('candidate', voting_id=voting_id)
    
    voting_system = get_object_or_404(VotingSystem, pk=voting_id)
    candidate = get_object_or_404(Candidate, pk=candidate_id)
    now = timezone.now()
    
    # Check if already voted
    if Vote.objects.filter(user=request.user, election=voting_system).exists():
        messages.error(request, f"You have already voted in the {voting_system.name} election!")
        return redirect('voting')
    
    # Check if election is open
    is_election_open = (voting_system.status == 'open' and 
                       voting_system.start_date <= now <= voting_system.end_date)
    
    if not is_election_open:
        messages.error(request, f"The {voting_system.name} election is currently closed.")
        return redirect('voting')
    
    # Use atomic transaction to ensure data integrity
    try:
        with transaction.atomic():
            Vote.objects.create(
                user=request.user,
                election=voting_system,
                candidate=candidate
            )
            candidate.vote_count += 1
            candidate.save()
            
            messages.success(request, f"Thank you for voting for {candidate.name} in the {voting_system.name} election!")
            return redirect('results', voting_id=voting_id)
            
    except Exception as e:
        messages.error(request, "An error occurred while processing your vote.")
        return redirect('voting')

@login_required
def results(request, voting_id):
    voting_system = get_object_or_404(VotingSystem, pk=voting_id)
    candidates = voting_system.candidates.all().order_by('-vote_count')
    now = timezone.now()
    
    # Check if user has voted in this election
    user_has_voted = Vote.objects.filter(user=request.user, election=voting_system).exists()
    
    # Calculate total votes and percentages
    total_votes = sum(candidate.vote_count for candidate in candidates)
    
    # Calculate percentage for each candidate
    for candidate in candidates:
        if total_votes > 0:
            candidate.percentage = round((candidate.vote_count / total_votes) * 100, 1)
        else:
            candidate.percentage = 0
    
    # Check if election is open
    is_election_open = (voting_system.status == 'open' and 
                       voting_system.start_date <= now <= voting_system.end_date)
    
    return render(request, 'results.html', {
        'voting_system': voting_system,
        'candidates': candidates,
        'user_has_voted': user_has_voted,
        'total_votes': total_votes,
        'is_election_open': is_election_open
    })
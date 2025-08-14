from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from extensions import db
from models import Candidate, Vote
from forms import VoteForm

main = Blueprint("main", __name__)


@main.route("/")
def index():
    candidates = Candidate.query.all()
    return render_template("index.html", candidates=candidates)

@main.route("/vote", methods=["GET", "POST"])
def vote():
    form = VoteForm()
    form.candidate_id.choices = [(c.id, f"{c.name} ({c.party})") for c in Candidate.query.all()]

    if form.validate_on_submit():
        existing_vote = Vote.query.filter_by(voter_name=form.voter_name.data).first()
        if existing_vote:
            flash("You have already voted!", "danger")
            return redirect(url_for("main.index"))

        vote = Vote(voter_name=form.voter_name.data, candidate_id=form.candidate_id.data)
        db.session.add(vote)
        db.session.commit()
        flash("Your vote has been cast successfully!", "success")
        return redirect(url_for("main.index"))

    return render_template("vote_form.html", form=form)

@main.route("/admin")
def admin():
    candidates = Candidate.query.all()
    vote_counts = {c.id: len(c.votes) for c in candidates}
    return render_template("admin.html", candidates=candidates, vote_counts=vote_counts)


@main.route("/api/candidates", methods=["GET"])
def api_get_candidates():
    candidates = Candidate.query.all()
    return jsonify([{
        "id": c.id,
        "name": c.name,
        "party": c.party,
        "votes": len(c.votes)
    } for c in candidates])

@main.route("/api/candidate", methods=["POST"])
def api_add_candidate():
    data = request.get_json()
    name = data.get("name")
    party = data.get("party")

    if not name or not party:
        return jsonify({"error": "name and party are required"}), 400

    candidate = Candidate(name=name, party=party)
    db.session.add(candidate)
    db.session.commit()
    return jsonify({"message": f"Candidate {name} added successfully", "id": candidate.id}), 201

@main.route("/api/vote", methods=["POST"])
def api_vote():
    data = request.get_json()
    voter_name = data.get("voter_name")
    candidate_id = data.get("candidate_id")

    if not voter_name or not candidate_id:
        return jsonify({"error": "voter_name and candidate_id are required"}), 400

    if Vote.query.filter_by(voter_name=voter_name).first():
        return jsonify({"error": "You have already voted"}), 400

    candidate = Candidate.query.get(candidate_id)
    if not candidate:
        return jsonify({"error": "Candidate not found"}), 404

    vote = Vote(voter_name=voter_name, candidate_id=candidate_id)
    db.session.add(vote)
    db.session.commit()
    return jsonify({"message": f"Vote cast successfully for {candidate.name}"}), 201

@main.route("/api/results", methods=["GET"])
def api_results():
    candidates = Candidate.query.all()
    results = [{"id": c.id, "name": c.name, "party": c.party, "votes": len(c.votes)} for c in candidates]
    return jsonify(results)

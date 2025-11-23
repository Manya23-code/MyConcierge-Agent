class Evaluator:
    """Simple evaluator for scoring itineraries."""

    def evaluate_itinerary(self, itinerary):
        score = 0
        feedback = []

        # Check flight
        if "flight" in itinerary and itinerary["flight"]:
            score += 1
        else:
            feedback.append("Flight missing")

        # Check hotel
        if "hotel" in itinerary and itinerary["hotel"]:
            score += 1
        else:
            feedback.append("Hotel missing")

        # Check activities
        if "activities" in itinerary and len(itinerary["activities"]) > 0:
            score += 1
        else:
            feedback.append("Activities missing")

        # Check dates
        if "dates" in itinerary:
            score += 1

        return {
            "score": score,
            "feedback": feedback,
            "status": "Good" if score >= 3 else "Needs Improvement"
        }

import requests
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import TrackedEvent
from datetime import datetime

API_KEY = settings.TICKETMASTER_API_KEY
def home(request):
    try:
        # Initialize events array and searched
        events = []
        searched = False

        # Store event ids for what user is already tracking
        tracked_event_ids = set()
        if request.user.is_authenticated:
            tracked_event_ids = set(
                TrackedEvent.objects.filter(user=request.user)
                .values_list("event_id", flat=True)
            )

        # keyword and city from user
        if request.GET:
            searched = True
            keyword = request.GET.get("keyword")
            city = request.GET.get("city")

            # Throws error if no keyword
            if not keyword:
                error = "Search term cannot be empty. Please enter a search term."
                return render(request, "events/index.html", {
                    "error": error,
                    "events": []
                })

            # Throws error if no city
            if not city:
                error = "City cannot be empty. Please enter a city."
                return render(request, "events/index.html", {
                    "error": error,
                    "events": []
                })

            # Send a GET request to the specified URL with parameters
            response = requests.get(
                "https://app.ticketmaster.com/discovery/v2/events.json",
                params={
                    "apikey": API_KEY,
                    "keyword": keyword,
                    "city": city,
                    "sort": "date,asc"
                }
            )

            # Raise an exception for 4xx and 5xx status codes
            response.raise_for_status()

            # Parse the JSON data from the response
            data = response.json()

            # Only try to grab events if the _embedded section exists
            if "_embedded" in data:

                raw_events = data["_embedded"]["events"]

                for event in raw_events:
                    raw_date = event["dates"]["start"]["localDate"]

                    # WEEKDAY MONTH DAY YEAR format
                    formatted_date = datetime.strptime(
                        event["dates"]["start"]["localDate"],
                        "%Y-%m-%d"
                    ).strftime("%a %b %d %Y")

                    raw_time = event["dates"]["start"].get("localTime")

                    # HOUR:MINUTE format
                    if "localTime" in event["dates"]["start"]:
                        formatted_time = datetime.strptime(
                            event["dates"]["start"]["localTime"],
                            "%H:%M:%S"
                        ).strftime("%I:%M %p").lstrip("0")
                    else: # Catch events not storing time
                        formatted_time = "--"

                    # Find the image with the largest width for rendering
                    largest_image = max(
                        event["images"],
                        key=lambda img: img["width"]
                    )

                    # Convert raw JSON to easily referenced fields
                    events.append({
                        "event_id": event["id"],
                        "name": event["name"],
                        "venue": event["_embedded"]["venues"][0]["name"],
                        "city": event["_embedded"]["venues"][0]["city"]["name"],
                        "state": event["_embedded"]["venues"][0]["state"]["name"],
                        "address": event["_embedded"]["venues"][0]["address"]["line1"],
                        "date": formatted_date,
                        "raw_date": raw_date,
                        "time": formatted_time,
                        "raw_time": raw_time,
                        "image": largest_image["url"],
                        "ticket_url": event["url"],
                    })

        # Render the events if check is met
        return render(request,"events/index.html",{
            "events": events,
            "event_count": len(events),
            "searched":searched,
            "tracked_event_ids": tracked_event_ids
        })

    # Error handling
    except requests.exceptions.RequestException as e:
        # Handle request exceptions (e.g., network issues, timeouts)
        print(f"Request failed: {e}")
        # Return None to indicate failure
        return render(request,"events/index.html",{
            "error": f"Request failed: {e}",
            "events": [],
            "searched": searched,
            "tracked_event_ids": tracked_event_ids
        })


### CRUD TrackedEvent Implementation ###

# Track an event (Create)
@login_required(login_url='/accounts/login/')
def track_event(request):

    if request.method == "POST":

        TrackedEvent.objects.get_or_create(
            user=request.user,
            event_id=request.POST["event_id"],
            defaults={
                "name": request.POST["name"],
                "venue": request.POST["venue"],
                "city": request.POST["city"],
                "state": request.POST["state"],
                "address": request.POST["address"],
                "date": request.POST["date"],
                "time": request.POST["time"],
                "image_url": request.POST["image_url"],
                "ticket_url": request.POST["ticket_url"]
            }
        )

    return redirect(request.META.get("HTTP_REFERER", "home"))

# View tracked events (Read)
@login_required(login_url='/accounts/login/')
def tracked_events(request):

    events = TrackedEvent.objects.filter(
        user=request.user
    ).order_by("date")

    return render(request,"events/tracked_events.html",
        {
            "events": events,
            "event_count": events.count()
        }
    )

# Edit the custom note text for a tracked event (Update)
@login_required(login_url='/accounts/login/')
def edit_event(request, event_id):

    event = get_object_or_404(
        TrackedEvent,
        id=event_id,
        user=request.user
    )

    if request.method == "POST":
        event.notes = request.POST["notes"]
        event.save()

    return redirect("tracked_events")

# Remove a tracked event (Remove)
@login_required(login_url='/accounts/login/')
def delete_event(request, event_id):

    event = get_object_or_404(
        TrackedEvent,
        id=event_id,
        user=request.user
    )

    if request.method == "POST":
        event.delete()

    return redirect("tracked_events")

# Untrack an event while in search (Remove)
@login_required(login_url='/accounts/login/')
def untrack_event(request, event_id):

    event = get_object_or_404(
        TrackedEvent,
        event_id=event_id,
        user=request.user
    )

    if request.method == "POST":
        event.delete()

    return redirect(request.META.get("HTTP_REFERER", "home"))
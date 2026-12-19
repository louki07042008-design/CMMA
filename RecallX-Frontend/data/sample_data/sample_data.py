CUSTOMERS = {
    "RX-1042": {
        "name": "Maya Chen",
        "initials": "MC",
        "avatar_color": "avatar-lilac",
        "email": "maya.chen@example.demo",
        "company": "Northstar Studio",
        "role": "Operations Director",
        "status": "Active customer",
        "plan": "Growth · Annual",
        "since": "April 2024",
        "tags": ["Early access", "Design partner", "High engagement"],
        "conversations": [
            {"channel": "Email", "date": "Today · 10:42 AM", "title": "Project handoff timeline",
             "summary": "Asked for a clearer breakdown of onboarding milestones before the team kickoff.",
             "topic": "Onboarding", "sentiment": "Positive"},
            {"channel": "Chat", "date": "Yesterday · 3:18 PM", "title": "Team seats & permissions",
             "summary": "Explored adding two teammates and asked about role-based access.",
             "topic": "Account setup", "sentiment": "Neutral"},
            {"channel": "Call", "date": "May 16 · 11:05 AM", "title": "Quarterly check-in",
             "summary": "Shared positive feedback about the new workspace and requested more templates.",
             "topic": "Product feedback", "sentiment": "Positive"},
        ],
    },
    "RX-2087": {
        "name": "Jordan Rivera",
        "initials": "JR",
        "avatar_color": "avatar-peach",
        "email": "jordan.rivera@example.demo",
        "company": "Fieldwork Coffee",
        "role": "Founder",
        "status": "Needs follow-up",
        "plan": "Starter · Monthly",
        "since": "September 2024",
        "tags": ["Growing account", "Billing question", "At-risk follow-up"],
        "conversations": [
            {"channel": "Chat", "date": "Today · 9:15 AM", "title": "Invoice for this month",
             "summary": "Could not find a receipt after updating the billing email address.",
             "topic": "Billing", "sentiment": "Needs attention"},
            {"channel": "Email", "date": "May 18 · 2:32 PM", "title": "Getting started with reports",
             "summary": "Asked for a simple guide to the monthly performance report.",
             "topic": "Getting started", "sentiment": "Neutral"},
            {"channel": "Chat", "date": "May 11 · 4:48 PM", "title": "Importing contacts",
             "summary": "Successfully imported contacts after a quick CSV formatting walkthrough.",
             "topic": "Account setup", "sentiment": "Positive"},
        ],
    },
    "RX-3195": {
        "name": "Priya Okafor",
        "initials": "PO",
        "avatar_color": "avatar-blue",
        "email": "priya.okafor@example.demo",
        "company": "Goodwell Health",
        "role": "Customer Experience Lead",
        "status": "Active customer",
        "plan": "Scale · Annual",
        "since": "January 2025",
        "tags": ["Power user", "Accessibility", "Product feedback"],
        "conversations": [
            {"channel": "Email", "date": "Yesterday · 1:04 PM", "title": "Accessibility settings",
             "summary": "Shared a request for higher-contrast chart colors across the dashboard.",
             "topic": "Accessibility", "sentiment": "Positive"},
            {"channel": "Call", "date": "May 15 · 10:30 AM", "title": "Team workflow review",
             "summary": "Discussed making weekly handoffs easier for a distributed support team.",
             "topic": "Workflow", "sentiment": "Positive"},
            {"channel": "Chat", "date": "May 09 · 3:22 PM", "title": "Exporting a report",
             "summary": "Needed help exporting a filtered report for a quarterly review.",
             "topic": "Reporting", "sentiment": "Neutral"},
        ],
    },
}

DASHBOARD_METRICS = {"conversations": "1,284", "customers": "248", "memories": "3,692"}

ACTIVITIES = [
    {"customer_id": "RX-1042", "initials": "MC", "color": "avatar-lilac",
     "action": "shared new feedback", "detail": "Project handoff · Email", "time": "12 min ago"},
    {"customer_id": "RX-2087", "initials": "JR", "color": "avatar-peach",
     "action": "needs a billing follow-up", "detail": "Invoice question · Chat", "time": "48 min ago"},
    {"customer_id": "RX-3195", "initials": "PO", "color": "avatar-blue",
     "action": "reached a milestone", "detail": "6 months as a customer", "time": "2 hrs ago"},
]

INITIAL_CHAT_MESSAGES = [
    {
        "role": "assistant",
        "content": "Hi Alex! I’m your **RecallX demo assistant**. I can help you explore sample customer context and suggest thoughtful next steps. What would you like to know?",
        "timestamp": "09:41 AM",
    }
]

MEMORIES = [
    {"customer": "Maya Chen", "category": "Preference", "title": "Prefers clear project milestones",
     "description": "Maya likes onboarding plans with a simple timeline and named owners for each step.",
     "confidence": "96", "date": "Updated today"},
    {"customer": "Jordan Rivera", "category": "Interaction", "title": "Billing email was recently changed",
     "description": "A receipt may have gone to the previous billing contact. Confirm the new address before resending.",
     "confidence": "91", "date": "Updated today"},
    {"customer": "Priya Okafor", "category": "Topic", "title": "Accessibility is a recurring priority",
     "description": "Priya has shared feedback about chart contrast and inclusive design in multiple check-ins.",
     "confidence": "94", "date": "Updated May 18"},
    {"customer": "Maya Chen", "category": "Summary", "title": "Positive response to the new workspace",
     "description": "At the quarterly check-in, Maya praised the refreshed workspace and asked for more templates.",
     "confidence": "88", "date": "Updated May 16"},
    {"customer": "Jordan Rivera", "category": "Preference", "title": "Values short, practical guides",
     "description": "For product guidance, Jordan prefers concise walkthroughs over long documentation.",
     "confidence": "89", "date": "Updated May 18"},
    {"customer": "Priya Okafor", "category": "Interaction", "title": "Quarterly team workflow review",
     "description": "Priya is coordinating smoother handoffs for a distributed customer support team.",
     "confidence": "86", "date": "Updated May 15"},
]

INSIGHT_TOPICS = [
    {"icon": "◈", "name": "Getting started", "mentions": 42, "share": 82},
    {"icon": "⌁", "name": "Account & billing", "mentions": 36, "share": 68},
    {"icon": "▤", "name": "Product guidance", "mentions": 29, "share": 54},
    {"icon": "♡", "name": "Feature feedback", "mentions": 21, "share": 39},
]

SATISFACTION = [
    {"label": "Positive", "count": 118, "share": 72, "class_name": "sentiment-positive"},
    {"label": "Neutral", "count": 36, "share": 22, "class_name": "sentiment-neutral"},
    {"label": "Needs attention", "count": 10, "share": 6, "class_name": "sentiment-attention"},
]

INSIGHT_ISSUES = [
    {"icon": "!", "title": "Billing receipt not received", "customer": "Jordan Rivera",
     "detail": "Open for 1 day", "action": "Suggested: confirm billing email and resend receipt"},
    {"icon": "◷", "title": "Accessibility feedback to review", "customer": "Priya Okafor",
     "detail": "Product suggestion", "action": "Suggested: share feedback with the product team"},
]


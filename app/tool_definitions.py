RECEPTIONIST_TOOLS = [
    {
        "type": "function",
        "name": "lookup_order",
        "description": "Retrieves recent status and shipping details for an order using a dynamic order number or the caller's phone number.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_number": {"type": "string", "description": "The specific alphanumeric order identifier if known (e.g., ORD1001)."},
                "phone_number": {"type": "string", "description": "The customer phone number format E.164 if order number not specified."}
            }
        }
    },
    {
        "type": "function",
        "name": "book_appointment",
        "description": "Schedules a new customer service or technical appointment window into the calendar system.",
        "parameters": {
            "type": "object",
            "properties": {
                "phone_number": {"type": "string", "description": "The caller's explicit E.164 phone number reference."},
                "date_time": {"type": "string", "description": "ISO-8601 formatted datetime target string (e.g. 2026-06-30T14:00:00)."},
                "service_type": {"type": "string", "description": "Nature of service requested (e.g., Consultation, Repair)."}
            },
            "required": ["phone_number", "date_time", "service_type"]
        }
    },
    {
        "type": "function",
        "name": "search_faq",
        "description": "Queries the internal business context database matching common answers regarding pricing, hours, or generic policies.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Keywords or specific terms matching customer request context."}
            },
            "required": ["query"]
        }
    },
    {
        "type": "function",
        "name": "transfer_to_human",
        "description": "Executes mid-call carrier redirection sending the live customer conversation over to a physical human operator agent.",
        "parameters": {"type": "object", "properties": {}}
    }
]